#!/usr/bin/env node
// ERP Tablo Rehberi MCP sunucusu (stdio). Bağımlılığı yoktur; rehberlerin yayımdaki verisini okur, veritabanına bağlanmaz.
'use strict';
const S = require('../docs/sorgu.js'), K = require('../docs/kodlar.js'), { version } = require('../package.json');
const KOKEN = (process.env.ERP_REHBER_ADRES || 'https://denizcankelle.github.io').replace(/\/$/, '') + '/', PORTAL = KOKEN + 'erp.tablo.rehberi/';
const sade = s => String(s).toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i');

const bellek = new Map();
function al(u) {
  const x = bellek.get(u);
  if (x && Date.now() - x.z < 6 * 3600e3) return x.v;
  const v = fetch(u).then(r => { if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); });
  v.catch(() => bellek.delete(u));
  bellek.set(u, { v, z: Date.now() });
  return v;
}
const en = d => d === 'en' ? 'en/' : '';
const portal = d => al(PORTAL + en(d) + 'veri.json');
const ES = { 's/4hana': 'sap', s4hana: 'sap', s4: 'sap', ecc: 'r3', akinsoft: 'wolvox', 'akinsoft erp': 'wolvox', 'eta sql': 'eta', 'eta v.8': 'eta', 'apache ofbiz': 'ofbiz', 'sap ecc': 'r3', 'sap r3': 'r3', sapb1: 'b1', 'sap b1': 'b1', 'business one': 'b1', nav: 'bc', 'dynamics nav': 'bc', d365: 'fo', 'd365 f&o': 'fo', ax: 'fo', axapta: 'fo', oracle: 'ebs', logo: 'tiger', 'logo tiger': 'tiger', 'logo go': 'go', 'logo netsis': 'netsis' };
async function program(id, d) {
  const P = (await portal(d)).p, a = sade(id || '').trim(), p = P.find(x => x.id === (ES[a] || a) || sade(x.ad) === a);
  if (!p) throw new Error(`Program bulunamadı: ${id}. Geçerli kimlikler: ${P.map(x => x.id).join(', ')}`);
  return p;
}
const modeller = new Map();
async function model(p, d) {
  const [v, i] = await Promise.all([al(`${KOKEN}${p.depo}/${en(d)}veri.json`), al(`${PORTAL}iliski/${p.id}.json`)]);
  if (!modeller.has(v)) modeller.set(v, Object.assign(S.model(p.id, v, i), { v }));
  return modeller.get(v);
}
// LG_001_01_STLINE → LG_XXX_XX_STLINE; [CRONUS$Item$437d…] → Item; dbo.STOKLAR → STOKLAR
function tablo(m, ad) {
  let a = String(ad).trim().replace(/^\[?(?:.*?\$)?([^$\]]+?)(?:\$[0-9a-f-]{36})?\]?$/i, '$1').replace(/^["`]|["`]$/g, '').replace(/^(L[GV])_\d{3}_\d{2}_/i, '$1_XXX_XX_').replace(/^(L[GV])_\d{3}_/i, '$1_XXX_');
  if (m.K.sema || /^(dbo|sema|schema)\./i.test(a)) a = a.replace(/^\w+\./, '');
  const bir = [...m.T.keys()].find(t => t.toLowerCase() === a.toLowerCase()) || [...m.T.keys()].find(t => K.kisa(t).toLowerCase() === a.toLowerCase() || t.replace(/[."\\/'%\][]/g, '_').toLowerCase() === a.toLowerCase());
  if (bir) return bir;
  const y = [...m.T.keys()].filter(t => t.toLowerCase().includes(a.toLowerCase())).slice(0, 8);
  throw new Error(`${ad} tablosu ${m.id} rehberinde yok.${y.length ? ' Benzerleri: ' + y.join(', ') : ''}`);
}
const sayfa = (p, d, t) => `${KOKEN}${p.depo}/${en(d)}tablo/${t.replace(/^\/|\/$/g, '').replace(/\W+/g, '_')}.html`;

const PROGRAM = { type: 'string', description: 'Program kimliği: tiger, go, netsis, mikro, nebim, sap (S/4HANA), r3 (SAP ECC), b1 (SAP Business One), bc (Business Central, NAV), odoo, erpnext, fo (Dynamics 365 F&O, AX), ebs (Oracle EBS), wolvox (Akınsoft Wolvox), eta (ETA), dolibarr, idempiere, ofbiz (Apache OFBiz)' };
const DIL = { type: 'string', enum: ['tr', 'en'], description: 'Açıklama dili / description language. Varsayılan: tr' };
const ARAC = {
  tablo_ara: {
    d: 'ERP veritabanında bir bilginin hangi tabloda olduğunu bulur (search ERP database tables and fields by keyword). SQL yazmadan önce doğru tablo adını bulmak için kullanın; tablo adını tahmin etmeyin.',
    g: { soru: { type: 'string', description: 'Tablo adı, alan adı veya konu: "cari bakiye", "fatura satırı", "STLINE"' }, program: PROGRAM, dil: DIL }, z: ['soru', 'program'],
    async f({ soru, program: id, dil }) {
      const p = await program(id, dil), m = await model(p, dil), v = await portal(dil), k = sade(soru).split(/\s+/).filter(Boolean), r = [];
      const kav = v.k.filter(([a, es, x]) => x[p.id] && k.every(w => (' ' + sade(a + ' ' + es)).includes(' ' + w))).flatMap(x => x[2][p.id]);
      for (const t of m.T.values()) {
        const ad = sade(t.ad), s = ad + ' ' + sade(t.ac), a = t.alan.filter(x => k.every(w => sade(x[0] + ' ' + x[1]).includes(w))).slice(0, 5);
        let n = K.kisa(t.ad).toLowerCase() === k.join('') ? 0 : k.every(w => ad.includes(w)) ? 1 : kav.includes(t.ad) ? 0.8 : k.every(w => s.includes(w)) ? 2 : a.length ? 3 : k.every(w => s.includes(w) || t.alan.some(x => sade(x[0] + ' ' + x[1]).includes(w))) ? 4 : -1;
        if (n < 0) continue;
        r.push([n + (m.one[t.ad] ? 0 : 0.6) + (t.alan.length ? 0 : 2), t, a]);
      }
      r.sort((x, y) => x[0] - y[0]);
      if (!r.length) return `${p.ad} rehberinde "${soru}" için sonuç yok. Daha kısa bir kelime deneyin.`;
      return `${p.ad}: ${r.length} tablo${r.length > 12 ? ', ilk 12' : ''}\n` + r.slice(0, 12).map(([, t, a]) => `- ${t.ad}: ${t.ac}${t.alan.length ? '' : ' (alan listesi yok)'}${a.length ? '\n    ' + a.map(x => `${x[0]}: ${x[1]}`).join('; ') : ''}`).join('\n');
    },
  },
  tablo_getir: {
    d: 'Bir ERP tablosunun alanlarını, açıklamalarını, anahtarını ve bağlandığı tabloları verir (table fields, key and relations). Alan adlarını tahmin etmek yerine buradan alın.',
    g: { program: PROGRAM, tablo: { type: 'string', description: 'Tablo adı; LG_001_01_STLINE gibi gerçek ad da olur' }, alan: { type: 'string', description: 'Yalnızca bu kelimeyi içeren alanlar (isteğe bağlı)' }, dil: DIL }, z: ['program', 'tablo'],
    async f({ program: id, tablo: ad, alan, dil }) {
      const p = await program(id, dil), m = await model(p, dil), t = m.T.get(tablo(m, ad)), k = sade(alan || '').split(/\s+/).filter(Boolean);
      const a = t.alan.filter(x => k.every(w => sade(x[0] + ' ' + x[1]).includes(w))), l = k.length || t.alan.length <= 150 ? a : [...a.filter(x => (m.one[t.ad] || []).includes(x[0])), ...a.filter(x => !(m.one[t.ad] || []).includes(x[0]))].slice(0, 150);
      const b = (m.B.get(t.ad) || []).filter(e => e.ileri).slice(0, 40).map(e => `- ${e.x.es.map(([x, y]) => `${x} = ${e.k}.${y}`).join(' AND ')}${e.x.sabit.length ? ' (' + e.x.sabit.map(s => `${s[1]} ${s[2]} ${[].concat(s[3]).join(',')}`).join(', ') + ')' : ''}`);
      const n = p.id === 'netsis' ? [] : (m.v.t.find(x => x[0] === t.ad)[6] || []);
      return `${t.ad}: ${t.ac}\nProgram: ${p.ad}. Anahtar: ${t.anahtar.join(', ') || '-'}. Sayfa: ${sayfa(p, dil, t.ad)}\n` + (Array.isArray(n) && n.length ? 'Notlar: ' + n.join(' ') + '\n' : '')
        + (t.alan.length ? `\nAlanlar (${l.length}/${t.alan.length}):\n` + l.map(x => `- ${x[0]} (${x[2]}): ${x[1]}`).join('\n') : '\nBu tablonun alan listesi rehberde yok; alan adı uydurmayın.') + (l.length < a.length ? '\n… kalanı için "alan" ile süzün.' : '') + (b.length ? '\n\nBağlandığı tablolar:\n' + b.join('\n') : '') + '\n\n* işaretli açıklama tek kaynakta görülmüş veya doğrulanamamıştır.';
    },
  },
  kod_ara: {
    d: 'ERP kod alanlarının anlamını bulur (meaning of ERP type/status codes): "TRCODE 8", "STHAR_HTUR L", "VBTYP C".',
    g: { soru: { type: 'string', description: 'Alan adı ve/veya kod, ya da anlam: "TRCODE 8", "iade faturası"' }, program: { ...PROGRAM, description: PROGRAM.description + '. Boş bırakılırsa hepsinde aranır.' }, dil: DIL }, z: ['soru'],
    async f({ soru, program: id, dil }) {
      const v = await al(PORTAL + en(dil) + 'kodlar.json'), P = (await portal(dil)).p; v.h ||= K.hazir(v);
      const r = K.ara(v.h, soru, id ? (await program(id, dil)).id : '', 'nedir ne demek kodu kod hangi anlami what is does mean the code meaning of');
      if (!r.length) return `"${soru}" için kod bulunamadı.`;
      return `${r.length} kod listesi${r.length > 10 ? ', ilk 10' : ''}\n` + r.slice(0, 10).map(({ x, i }) => `- ${P.find(p => p.id === x.p)?.ad || x.p}, ${x.f} (${x.ac}); tablolar: ${x.t.slice(0, 4).join(', ')}${x.t.length > 4 ? ` ve ${x.t.length - 4} tablo daha` : ''}\n    ${(i ? i.map(n => x.k[n]) : x.k.slice(0, 40)).map(([a, b]) => `${a} = ${b}`).join('; ')}`).join('\n');
    },
  },
  sorgu_yaz: {
    d: 'Seçilen ERP tablolarını doğru anahtarlarla bağlayan SELECT sorgusu yazar (build a SELECT with the right JOIN conditions). Sorguyu çalıştırmaz. İlk tablo ana tablodur; satır tablosunu başa koymak toplamların katlanmasını önler.',
    g: { program: PROGRAM, tablolar: { type: 'array', items: { type: 'string' }, minItems: 1, maxItems: 10, description: 'Tablo adları, ana tablo başta' }, alanlar: { type: 'array', items: { type: 'string' }, description: 'İsteğe bağlı: "TABLO.ALAN" listesi. Boşsa önemli alanlar seçilir.' },
      firma: { type: 'string', description: 'Logo firma numarası, örneğin 001' }, donem: { type: 'string', description: 'Logo dönem numarası, örneğin 01' }, sirket: { type: 'string', description: 'Business Central şirket adı veya D365 şirket kodu' }, sema: { type: 'string', description: 'Veritabanı şeması (SAP, HANA)' }, hana: { type: 'boolean', description: 'SAP Business One HANA üzerinde ise true' }, sinir: { type: 'integer', description: 'Satır sınırı; 0 sınırsız. Varsayılan 100' }, dil: DIL }, z: ['program', 'tablolar'],
    async f({ program: id, tablolar, alanlar = [], dil, ...ayar }) {
      const p = await program(id, dil), m = await model(p, dil), sec = [];
      for (const x of tablolar) { const t = tablo(m, x); if (!m.T.get(t).alan.length) throw new Error(`${t} tablosunun alan listesi rehberde yok.`); if (!sec.some(s => s.t === t)) sec.push({ t, alan: alanlar.length ? [] : S.onerilen(m, t) }); }
      const yok = [];
      for (const a of alanlar) {
        const s = sec.find(s => tablolar.concat(s.t, K.kisa(s.t)).some(x => { try { return a.startsWith(x + '.') && tablo(m, x) === s.t && m.T.get(s.t).var.has(a.slice(x.length + 1)); } catch { return false; } }));
        if (s) s.alan.push(a.slice(a.indexOf('.', [...tablolar, s.t, K.kisa(s.t)].filter(x => a.startsWith(x + '.')).sort((x, y) => y.length - x.length)[0].length) + 1)); else yok.push(a);
      }
      const r = S.yaz(m, sec, { ...ayar, dil });
      return '```sql\n' + r.sql + '\n```' + (r.uyari.length || yok.length ? '\nDikkat:\n' + [...yok.map(a => `${a} rehberde bulunamadı, sorguya eklenmedi.`), ...r.uyari].map(x => '- ' + x).join('\n') : '');
    },
  },
  karsilik_bul: {
    d: 'Aynı bilginin diğer ERP programlarında hangi tabloda olduğunu verir (equivalent tables across ERP programs): cari kart, stok hareketi, fatura başlığı gibi.',
    g: { kavram: { type: 'string', description: 'Kavram veya bir programdaki tablo adı: "cari kart", "CLCARD"' }, dil: DIL }, z: ['kavram'],
    async f({ kavram, dil }) {
      const v = await portal(dil), k = sade(kavram).split(/\s+/).filter(Boolean);
      const r = v.k.filter(([a, es, x]) => k.every(w => (' ' + sade(a + ' ' + es)).includes(' ' + w)) || Object.values(x).flat().some(t => sade(t) === k.join(' ') || sade(K.kisa(t)) === k.join(' ')));
      if (!r.length) return `Kavram bulunamadı. Kavramlar: ${v.k.map(x => x[0]).join(', ')}`;
      return r.slice(0, 5).map(([a, , x]) => `${a}\n` + v.p.filter(p => x[p.id]).map(p => `- ${p.ad} (${p.id}): ${x[p.id].join(', ')}`).join('\n')).join('\n\n');
    },
  },
};

const yolla = x => process.stdout.write(JSON.stringify(x) + '\n');
async function isle({ id, method, params = {} }) {
  if (id === undefined) return;   // bildirim
  const cevap = result => yolla({ jsonrpc: '2.0', id, result }), hata = (code, message) => yolla({ jsonrpc: '2.0', id, error: { code, message } });
  if (method === 'initialize') return cevap({ protocolVersion: params.protocolVersion || '2025-06-18', capabilities: { tools: {} }, serverInfo: { name: 'erp-tablo-rehberi', version },
    instructions: 'ERP veritabanı tablolarının açıklamaları. Bu programlar için SQL yazarken tablo ve alan adlarını tahmin etmeyin: önce tablo_ara, sonra tablo_getir veya sorgu_yaz. Kod değerleri için kod_ara. Bilgiler resmî doküman değildir; kullanıcıya kendi veritabanında denemesini söyleyin.' });
  if (method === 'ping') return cevap({});
  if (method === 'tools/list') return cevap({ tools: Object.entries(ARAC).map(([name, a]) => ({ name, description: a.d, inputSchema: { type: 'object', properties: a.g, required: a.z }, annotations: { readOnlyHint: true, openWorldHint: false } })) });
  if (method === 'tools/call') {
    const a = Object.hasOwn(ARAC, params.name) && ARAC[params.name], g = params.arguments || {};
    if (!a) return hata(-32602, 'Bilinmeyen araç: ' + params.name);
    const eksik = a.z.filter(k => g[k] === undefined || g[k] === '');
    try {
      if (eksik.length) throw new Error('Eksik bilgi: ' + eksik.join(', '));
      return cevap({ content: [{ type: 'text', text: await a.f(g) }] });
    } catch (e) { return cevap({ content: [{ type: 'text', text: e.message }], isError: true }); }
  }
  hata(-32601, 'Desteklenmeyen istek: ' + method);
}
let artan = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', d => {
  const s = (artan + d).split('\n'); artan = s.pop();
  for (const x of s) if (x.trim()) { let j; try { j = JSON.parse(x); } catch { yolla({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'JSON okunamadı' } }); continue; } isle(j); }
});
