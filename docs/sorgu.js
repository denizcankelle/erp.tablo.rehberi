// Tablolar arasındaki bağlantıyı bulur ve SELECT yazar. Site (sorgu.html) ve MCP sunucusu (mcp/) aynı dosyayı kullanır.
(function (kok) {
'use strict';
const KURAL = {
  tiger: { lehce: 'tsql', logo: 1, sil: 'CANCELLED' }, go: { lehce: 'tsql', logo: 1, sil: 'CANCELLED' },
  netsis: { lehce: 'tsql' }, mikro: { lehce: 'tsql', sema: 'dbo', sil: /^[a-z]+_iptal$/ }, nebim: { lehce: 'tsql', sema: 'dbo', dil: ['LangCode', 'TR'] },
  sap: { lehce: 'hana', sema: 'SAPHANADB', ust: 'MANDT', dil: ['SPRAS', 'T'] }, r3: { lehce: 'ansi', ust: 'MANDT', dil: ['SPRAS', 'T'] },
  b1: { lehce: 'tsql', iptal: ['CANCELED', 'N'] }, bc: { lehce: 'tsql', bc: 1 }, odoo: { lehce: 'pg' }, erpnext: { lehce: 'mysql', onay: 'docstatus' },
  fo: { lehce: 'tsql', sirket: 'DataAreaId' }, ebs: { lehce: 'oracle', dil: ['LANGUAGE', 'TR'] },
  wolvox: { lehce: 'fb' }, eta: { lehce: 'tsql' }, dolibarr: { lehce: 'mysql' }, idempiere: { lehce: 'pg' }, ofbiz: { lehce: 'pg' },
};
const AYRILMIS = new Set('ADD ALL ALTER AND ANY AS ASC BETWEEN BY CASE CHECK COLUMN CREATE CURRENT CURRENT_DATE DATE DEFAULT DELETE DESC DISTINCT DROP ELSE END EXISTS FILE FOR FROM FULL FUNCTION GRANT GROUP HAVING IN INDEX INNER INSERT INTO IS JOIN KEY KEYS LEFT LEVEL LIKE LIMIT MODE NOT NULL NUMBER OF OFFSET ON OPEN OPTION OR ORDER OUTER PERCENT PLAN PRIMARY PROC PUBLIC READ REFERENCES RIGHT ROW ROWS RULE SELECT SESSION SET SIZE TABLE THEN TO TOP TRIGGER UNION UNIQUE UPDATE USER USING VALUE VALUES VIEW WHEN WHERE WITH'.split(' '));

// veri: rehberin veri.json dosyası, iliski: docs/iliski/<program>.json
function model(id, veri, iliski) {
  const n = id === 'netsis', T = new Map();
  for (const t of veri.t) {
    const a = (n ? t[4] : t[3]).filter(x => id !== 'bc' || !/FlowField|FlowFilter|eklentisi$|extension$|add-on$/.test(x[3])).flatMap(x => {
      const r = [x[0], x[n ? 5 : 3], x[1]], g = /^(.*?)(\d+) … .*?(\d+)$/.exec(x[0]);   // "KOD1 … KOD5" tek satırda yazılmış alanlar
      return g ? Array.from({ length: g[3] - g[2] + 1 }, (_, i) => [g[1] + (+g[2] + i), r[1], r[2]]) : [r];
    });
    T.set(t[0], { ad: t[0], ac: t[2], alan: a, var: new Set(a.map(x => x[0])), anahtar: n ? t[4].filter(x => /PK/.test(x[4])).map(x => x[0]) : /^logo$/.test(KURAL[id].logo ? 'logo' : '') ? ['LOGICALREF'] : String(t[5] || '').split(', ').filter(Boolean), ek: t[8] });
  }
  const B = new Map(), koy = (a, k) => { B.has(a) || B.set(a, []); B.get(a).push(k); };
  iliski.i.forEach(([s, h, es, sabit], no) => {
    const x = { no, s: iliski.t[s], h: iliski.t[h], es, sabit: sabit || [] };
    if (!T.has(x.s) || !T.has(x.h)) return;
    koy(x.s, { x, ileri: true, k: x.h });
    if (x.s !== x.h) koy(x.h, { x, ileri: false, k: x.s });
  });
  return { id, K: KURAL[id], T, B, one: iliski.o || {} };
}

// Aynı iki tablo arasındaki bağlantılar, listedeki sıraya göre
const arasi = (m, a, b) => (m.B.get(a) || []).filter(e => e.k === b).sort((p, q) => q.ileri - p.ileri || p.x.no - q.x.no);

// Aynı kaydın dildeki adını tutan tablo (MAKT, cdItemDesc): dil koşuluyla tek satır verir
const dilTablo = (m, t) => { const d = m.K.dil, x = m.T.get(t); return !!d && x.var.has(d[0]) && x.alan.length < 60 && (x.anahtar.includes(d[0]) || d[0] === 'LangCode'); };

// Ağaca en ucuz yolu ekler. Karta gidip (çoktan teke) oradan harekete dönmek (tekten çoğa) satırları çarpar; bu yol pahalıdır.
function bagla(m, secilen, tercih = {}) {
  const dugum = [{ t: secilen[0], ust: null, yukari: false }], yok = [];
  for (const hedef of secilen.slice(1)) {
    if (dugum.some(d => d.t === hedef)) continue;
    const kuyruk = dugum.map((d, i) => ({ t: d.t, y: d.yukari, m: i * 0.04, yol: [], kok: i })), iyi = new Map(), en = new Map();
    let bulunan = null;
    while (kuyruk.length) {
      kuyruk.sort((a, b) => a.m - b.m);
      const c = kuyruk.shift(), ad = c.t + '|' + c.y;
      if (iyi.has(ad)) continue;
      iyi.set(ad, 1);
      if (c.t === hedef) { bulunan = c; break; }
      if (c.yol.length > 4) continue;
      const say = {};
      for (const e of m.B.get(c.t) || []) {
        if (dugum.some(d => d.t === e.k) || iyi.has(e.k + '|true') && iyi.has(e.k + '|false')) continue;
        const s = say[e.k + e.ileri] = (say[e.k + e.ileri] || 0) + 1;
        const tek = e.ileri || dilTablo(m, e.k), ayni = e.ileri && e.x.es.length === 1 && e.x.es[0][0].toLowerCase() === e.x.es[0][1].toLowerCase();
        const maliyet = (tek ? 1 : c.y ? 8 : 1.6) + 0.02 * s + (e.x.sabit.length ? 0.01 : 0) - (ayni ? 0.2 : 0) + (e.k === hedef ? 0 : 0.5);
        const y = c.y || tek, an = e.k + '|' + y, mm = c.m + maliyet;
        if (iyi.has(an) || en.get(an) <= mm) continue;
        en.set(an, mm);
        kuyruk.push({ t: e.k, y, m: c.m + maliyet, yol: [...c.yol, e], kok: c.kok });
      }
    }
    if (!bulunan) { yok.push(hedef); continue; }
    let ust = bulunan.kok;
    for (const e of bulunan.yol) {
      const secenek = arasi(m, dugum[ust].t, e.k), sec = secenek.find(o => o.x.no === tercih[dugum[ust].t + '>' + e.k]) || e;
      const tek = sec.ileri || dilTablo(m, e.k);
      dugum.push({ t: e.k, ust, bag: sec, secenek, yukari: dugum[ust].yukari || tek, ara: !secilen.includes(e.k), carpan: !tek, tuzak: !tek && dugum[ust].yukari });
      ust = dugum.length - 1;
    }
  }
  return { dugum, yok };
}

const duz = x => /^[A-Za-z_][A-Za-z0-9_]*$/.test(x);
function ad(x, l) {
  if (l === 'hanaq') return '"' + x + '"';
  if (duz(x) && !AYRILMIS.has(x.toUpperCase())) return x;
  return l === 'mysql' ? '`' + x + '`' : l === 'tsql' ? '[' + x + ']' : '"' + (l === 'pg' ? x.toLowerCase() : x) + '"';
}
const deger = v => typeof v === 'number' ? String(v) : "'" + String(v).replace(/'/g, "''") + "'";
const bcad = x => x.replace(/[."\\/'%\][]/g, '_');

function tabloAdi(m, t, a, l) {
  if (m.K.logo) return t.replace(/^(L[GV])_XXX_XX_/, `$1_${a.firma || '001'}_${a.donem || '01'}_`).replace(/^(L[GV])_XXX_/, `$1_${a.firma || '001'}_`);
  if (m.K.bc) { const e = m.T.get(t).ek; if (!e || !e[1]) return '[' + bcad(t) + ']'; return '[' + (e[2] ? bcad(a.sirket || 'CRONUS') + '$' : '') + bcad(t) + '$' + e[1] + ']'; }
  const s = m.id === 'b1' ? (l === 'hanaq' ? a.sema || 'SEMA' : '') : a.sema || m.K.sema || '';
  return (s ? ad(s, l) + '.' : '') + ad(t, l);
}

function kisaltma(m, dugum) {
  const g = {};
  return dugum.map(d => {
    const y = d.t.replace(/^(L[GV]_XXX_XX_|L[GV]_XXX_|llx_|LG_|L_|TBL|tab|tr(?=[A-Z])|cd(?=[A-Z])|tb(?=[A-Z])|pr(?=[A-Z]))/, '').replace(/[^A-Za-z]/g, '')[0]?.toLowerCase() || 't';
    g[y] = (g[y] || 0) + 1;
    return g[y] > 1 ? y + g[y] : y;
  });
}

// Tablo için ilk gösterilecek alanlar: önce rehberde öne çıkanlar, sonra kod, ad, tarih, miktar, tutar
const ONCE = [/^(?!.*(grup|özel|group|special|vergi|barkod)).*(kod[uı]?\b|\bcode\b|numaras[ıi]\b|\bnumber\b|\bno\b)/i, /\bad[ıi]\b|unvan|ünvan|\bisim\b|\bname\b|tanım|description/i, /tarih|\bdate\b/i, /miktar|quantity|\bqty\b/i, /tutar|amount|\btoplam\b|\btotal\b/i];
function onerilen(m, t) {
  const x = m.T.get(t), s = (m.one[t] || []).filter(a => x.var.has(a)).slice(0, 5);
  if (s.length > 2) return s;
  const uygun = x.alan.filter(a => !/^(LOGICALREF|MANDT|CLIENT|RCLNT|RecId|Partition|id|.*_Guid|create_uid|write_uid)$/.test(a[0]) && !/[*†‡]$/.test(a[1] || '') && a[1]);
  const kisa = a => a[1].replace(/\(.*/, '').trim();
  for (const r of ONCE) {
    if (s.length > 3) break;
    const a = uygun.map((a, i) => [a, kisa(a).length + i * 0.4]).filter(([a]) => r.test(kisa(a)) && !s.includes(a[0])).sort((p, q) => p[1] - q[1])[0];
    if (a) s.push(a[0][0]);
  }
  for (const a of x.anahtar) if (s.length < 2 && x.var.has(a) && !s.includes(a)) s.unshift(a);
  for (const a of x.alan) if (s.length < 2 && !s.includes(a[0])) s.push(a[0]);
  return s.slice(0, 5);
}

// secim: [{ t: tablo, alan: [alan, ...] }], ayar: { firma, donem, sirket, sema, hana, sinir, tercih, dil }
function yaz(m, secim, ayar = {}) {
  const tr = ayar.dil !== 'en', l = m.id === 'b1' && ayar.hana ? 'hanaq' : m.K.lehce, K = m.K;
  const { dugum, yok } = bagla(m, secim.map(x => x.t), ayar.tercih), kis = kisaltma(m, dugum), uyari = [], kosul = [];
  const say = {}, alanlar = dugum.map(d => (secim.find(x => x.t === d.t) || { alan: [] }).alan);
  alanlar.flat().forEach(a => { say[a.toUpperCase()] = (say[a.toUpperCase()] || 0) + 1; });
  const f = (i, a) => kis[i] + '.' + ad(K.bc ? bcad(a) : a, K.bc ? 'tsql' : l), var_ = (i, a) => m.T.get(dugum[i].t).var.has(a);
  const sut = dugum.flatMap((d, i) => alanlar[i].map(a => f(i, a) + (say[a.toUpperCase()] > 1 ? ' AS ' + ad((kis[i] + '_' + a).replace(/\W/g, '_'), l === 'hanaq' ? 'hana' : l) : '')));
  if (!sut.length) sut.push(kis[0] + '.*');
  const satir = [];
  let b = '';
  sut.forEach((s, i) => { if (b && (b + ', ' + s).length > 92) { satir.push(b + ','); b = s; } else b = b ? b + ', ' + s : s; });
  satir.push(b);
  const n = ayar.sinir === 0 ? 0 : ayar.sinir || 100;
  let q = 'SELECT ' + (n && l === 'tsql' ? `TOP (${n}) ` : n && l === 'fb' ? `FIRST ${n} ` : '') + satir.join('\n       ') + '\nFROM ' + tabloAdi(m, dugum[0].t, ayar, l) + ' ' + kis[0];
  const tekil = (i, on) => {   // tabloya özel koşullar
    if (K.ust && var_(i, K.ust) && i === 0) on.push(`${f(i, K.ust)} = '${ayar.ust || '100'}'`);
    if (K.sirket && var_(i, K.sirket) && i === 0) on.push(`${f(i, K.sirket)} = '${ayar.sirket || 'usmf'}'`);
    if (dilTablo(m, dugum[i].t)) on.push(`${f(i, K.dil[0])} = '${K.dil[1]}'`);
  };
  tekil(0, kosul);
  dugum.forEach((d, i) => {
    if (!i) return;
    const e = d.bag, [s, h] = e.ileri ? [d.ust, i] : [i, d.ust];
    const on = e.x.es.map(([a, c]) => e.ileri ? `${f(h, c)} = ${f(s, a)}` : `${f(s, a)} = ${f(h, c)}`);
    for (const k of [K.ust, K.sirket]) if (k && var_(s, k) && var_(h, k) && !e.x.es.some(y => y[0] === k)) on.unshift(`${f(i, k)} = ${f(d.ust, k)}`);
    if (['sap', 'r3', 'ebs'].includes(m.id) && e.ileri)   // birleşik anahtarın iki tabloda da aynı adla bulunan parçası
      for (const k of m.T.get(d.t).anahtar) if (k !== K.ust && !e.x.es.some(y => y[1] === k) && !e.x.sabit.some(y => y[1] === k) && var_(s, k)) on.push(`${f(h, k)} = ${f(s, k)}`);
    if (m.id === 'ebs' && e.ileri && m.T.get(d.t).anahtar.includes('ORGANIZATION_ID') && !var_(s, 'ORGANIZATION_ID') && var_(s, 'SHIP_FROM_ORG_ID') && !e.x.es.some(y => y[1] === 'ORGANIZATION_ID')) on.push(`${f(h, 'ORGANIZATION_ID')} = ${f(s, 'SHIP_FROM_ORG_ID')}`);
    for (const [taraf, a, op, v] of e.x.sabit) {
      const hd = taraf ? h : s;
      if (!var_(hd, a)) continue;
      on.push(op === 'IN' ? `${f(hd, a)} IN (${v.map(deger).join(', ')})` : `${f(hd, a)} ${op} ${deger(v)}`);
      if (K.bc && typeof v === 'string' && v && isNaN(v)) uyari.push(tr ? `${a} = '${v}' koşulunda veritabanındaki sayıyı yazın; Business Central seçenekleri sayı olarak tutar.` : `Replace '${v}' in the ${a} condition with its number; Business Central stores options as numbers.`);
    }
    tekil(i, on);
    if (e.ileri && !['netsis', 'odoo', 'erpnext', 'mikro'].includes(m.id)) {
      const eksik = m.T.get(d.t).anahtar.filter(k => var_(i, k) && !on.some(o => o.includes(f(i, k) + ' ')));
      if (eksik.length && eksik.length < m.T.get(d.t).anahtar.length && !e.x.es.every(y => m.T.get(d.t).anahtar.indexOf(y[1]) < 0)) uyari.push(tr ? `${d.t} anahtarının ${eksik.join(', ')} parçası koşulda yok; birden çok satır eşleşebilir.` : `${eksik.join(', ')} of the ${d.t} key is not in the condition; more than one row can match.`);
    }
    q += `\nLEFT JOIN ${tabloAdi(m, d.t, ayar, l)} ${kis[i]} ON ${on.join('\n      AND ')}`;
    if (d.tuzak) uyari.push(tr ? `${d.t} satırları ${dugum[0].t} satırlarıyla çarpılabilir; ikisi yalnızca ortak bir karta bağlanıyor. Toplam almadan önce her birini ayrı toplayın.` : `Rows of ${d.t} can multiply with ${dugum[0].t}; they only share a master record. Aggregate each one separately before you sum.`);
    else if (d.carpan) uyari.push(tr ? `Bir ${dugum[d.ust].t} kaydına birden çok ${d.t} satırı gelebilir; ${dugum[d.ust].t} tutarlarını bu sonuçta toplamayın.` : `One ${dugum[d.ust].t} record can have several ${d.t} rows; do not sum ${dugum[d.ust].t} amounts in this result.`);
  });
  const T0 = m.T.get(dugum[0].t);
  if (K.sil) { const a = typeof K.sil === 'string' ? (T0.var.has(K.sil) ? K.sil : '') : T0.alan.map(x => x[0]).find(x => K.sil.test(x)); if (a) kosul.push(`${f(0, a)} = 0`); }
  if (K.iptal && T0.var.has(K.iptal[0])) kosul.push(`${f(0, K.iptal[0])} = '${K.iptal[1]}'`);
  if (K.onay && T0.var.has(K.onay)) kosul.push(`${f(0, K.onay)} = 1`);
  if (n && l === 'oracle') kosul.push(`ROWNUM <= ${n}`);
  if (kosul.length) q += '\nWHERE ' + kosul.join('\n  AND ');
  if (n && ['pg', 'mysql', 'hana', 'hanaq'].includes(l)) q += `\nLIMIT ${n}`;
  if (n && l === 'fb') uyari.push(tr ? `Firebird yazımıdır. SQL Server kurulumunda FIRST ${n} yerine TOP (${n}) yazın.` : `This is Firebird syntax. On SQL Server write TOP (${n}) instead of FIRST ${n}.`);
  if (n && l === 'ansi') uyari.push(tr ? 'Satır sınırı veritabanına göre değişir: SQL Server TOP (100), Oracle ROWNUM <= 100, DB2 FETCH FIRST 100 ROWS ONLY.' : 'The row limit depends on the database: SQL Server TOP (100), Oracle ROWNUM <= 100, DB2 FETCH FIRST 100 ROWS ONLY.');
  yok.forEach(t => uyari.push(tr ? `${t} için rehberde bağlantı bulunamadı, sorguya eklenmedi.` : `No link to ${t} was found in the guide; it was left out of the query.`));
  dugum.filter(d => d.ara).forEach(d => uyari.push(tr ? `${d.t} bağlantıyı kurmak için eklendi.` : `${d.t} was added to make the connection.`));
  return { sql: q + ';', uyari: [...new Set(uyari)], dugum, kis };
}
const api = { KURAL, model, bagla, arasi, yaz, onerilen };
if (typeof module !== 'undefined') module.exports = api; else kok.Sorgu = api;
})(this);
