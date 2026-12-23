// Veri sözlüğünü tarayıcıda Excel (xlsx) veya CSV olarak hazırlar; rehberin yayımdaki verisini kullanır.
(function (kok) {
'use strict';
const xml = s => String(s ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const sutun = n => { let s = ''; for (n++; n; n = (n - 1) / 26 | 0) s = String.fromCharCode(65 + (n - 1) % 26) + s; return s; };
function sayfaXml({ satir, en, link }) {
  const son = sutun(en.length - 1) + satir.length;
  const h = [`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0">${satir.length > 1 ? '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>' : ''}</sheetView></sheetViews><cols>${en.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>`];
  satir.forEach((r, i) => h.push(`<row r="${i + 1}">${r.map((v, j) => typeof v === 'number' ? `<c r="${sutun(j)}${i + 1}"><v>${v}</v></c>` : v === '' || v == null ? '' : `<c r="${sutun(j)}${i + 1}" t="inlineStr"${i || satir.length < 2 ? ' s="2"' : ' s="1"'}><is><t xml:space="preserve">${xml(v)}</t></is></c>`).join('')}</row>`));
  h.push(`</sheetData>${satir.length > 1 ? `<autoFilter ref="A1:${son}"/>` : ''}</worksheet>`);
  return h.join('');
}
const CRC = (() => { const t = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[i] = c >>> 0; } return t; })();
const crc = b => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
async function sik(b) {
  if (typeof CompressionStream === 'undefined') return null;
  try { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer()); } catch { return null; }
}
async function zip(dosyalar) {
  const parca = [], merkez = []; let yer = 0;
  for (const [ad, metin] of dosyalar) {
    const ham = new TextEncoder().encode(metin), a = new TextEncoder().encode(ad), s = await sik(ham), v = s || ham, bas = new DataView(new ArrayBuffer(30)), m = new DataView(new ArrayBuffer(46)), c = crc(ham);
    const ortak = (d, o) => { d.setUint16(o, 20, true); d.setUint16(o + 2, 0x800, true); d.setUint16(o + 4, s ? 8 : 0, true); d.setUint16(o + 6, 0, true); d.setUint16(o + 8, 0x5821, true); d.setUint32(o + 10, c, true); d.setUint32(o + 14, v.length, true); d.setUint32(o + 18, ham.length, true); d.setUint16(o + 22, a.length, true); };
    bas.setUint32(0, 0x04034b50, true); ortak(bas, 4);
    m.setUint32(0, 0x02014b50, true); m.setUint16(4, 20, true); ortak(m, 6); m.setUint32(42, yer, true);
    parca.push(bas, a, v); merkez.push(m, a); yer += 30 + a.length + v.length;
  }
  const boy = merkez.reduce((n, x) => n + x.byteLength, 0), son = new DataView(new ArrayBuffer(22));
  son.setUint32(0, 0x06054b50, true); son.setUint16(8, dosyalar.length, true); son.setUint16(10, dosyalar.length, true); son.setUint32(12, boy, true); son.setUint32(16, yer, true);
  return new Blob([...parca, ...merkez, son], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
}
async function excel(sayfalar) {
  const N = 'http://schemas.openxmlformats.org/', B = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
  return zip([
    ['[Content_Types].xml', B + `<Types xmlns="${N}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${sayfalar.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>`],
    ['_rels/.rels', B + `<Relationships xmlns="${N}package/2006/relationships"><Relationship Id="rId1" Type="${N}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`],
    ['xl/workbook.xml', B + `<workbook xmlns="${N}spreadsheetml/2006/main" xmlns:r="${N}officeDocument/2006/relationships"><sheets>${sayfalar.map((s, i) => `<sheet name="${xml(s.ad)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets><definedNames>${sayfalar.map((s, i) => s.satir.length > 1 ? `<definedName name="_xlnm._FilterDatabase" localSheetId="${i}" hidden="1">'${xml(s.ad)}'!$A$1:$${sutun(s.en.length - 1)}$${s.satir.length}</definedName>` : '').join('')}</definedNames></workbook>`],
    ['xl/_rels/workbook.xml.rels', B + `<Relationships xmlns="${N}package/2006/relationships">${sayfalar.map((_, i) => `<Relationship Id="rId${i + 1}" Type="${N}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${sayfalar.length + 1}" Type="${N}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`],
    ['xl/styles.xml', B + `<styleSheet xmlns="${N}spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFE3E9F2"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="3"><xf/><xf fontId="1" fillId="2" applyFont="1" applyFill="1"/><xf applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>`],
    ...sayfalar.map((s, i) => [`xl/worksheets/sheet${i + 1}.xml`, sayfaXml(s)]),
  ]);
}
const duz = s => String(s ?? '').replace(/`/g, '');
// veri: veri.json, iliski: iliski/<id>.json, kod: kodlar.json
function tablolar(p, veri, iliski, kod, L, adres, tarih) {
  const n = p.tur === 'netsis', fi = n ? 4 : 3, ai = n ? 5 : 3, dosya = t => t.replace(/^\/|\/$/g, '').replace(/\W+/g, '_') + '.html';
  const tb = veri.t.map(t => [t[0], veri.m[t[1]] ?? '', duz(t[2]), t[fi].length, t[fi].length ? adres + 'tablo/' + dosya(t[0]) : '']);
  const al = veri.t.flatMap(t => t[fi].map(a => [t[0], duz(t[2]), a[0], a[1], a[2] ?? '', duz(a[ai])]));
  const il = iliski.i.map(([s, h, es, sb]) => [iliski.t[s], es.map(x => x[0]).join(' + '), iliski.t[h], es.map(x => x[1]).join(' + '), (sb || []).map(([y, a, o, v]) => `${y ? iliski.t[h] : iliski.t[s]}.${a} ${o} ${Array.isArray(v) ? '(' + v.join(', ') + ')' : v === '' ? "''" : v}`).join(' AND ')]);
  const pn = kod.p.indexOf(p.id), kd = kod.k.filter(x => x[0] === pn).flatMap(([, f, ac, k, t]) => t.flatMap(tt => k.map(([a, b]) => [tt, f, duz(ac), a, duz(b)])));
  const f = (s, ...x) => x.reduce((a, y) => a.replace('{}', y), s);
  return [
    { ad: L.x_tablo, satir: [L.b_tablo, ...tb], en: [34, 26, 60, 12, 60] }, { ad: L.x_alan, satir: [L.b_alan, ...al], en: [34, 40, 30, 16, 10, 70] },
    { ad: L.x_iliski, satir: [L.b_iliski, ...il], en: [34, 34, 34, 34, 50] }, { ad: L.x_kod, satir: [L.b_kod, ...kd], en: [34, 26, 40, 12, 50] },
    { ad: L.b_kunye, satir: [[f(L.kunye, p.ad, adres, tarih)]], en: [100] },
  ];
}
const csv = (satir, ayrac) => '\ufeff' + satir.map(r => r.map(v => { v = String(v ?? ''); return /["\n\r;,]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }).join(ayrac)).join('\r\n') + '\r\n';
if (typeof module !== 'undefined') { module.exports = { excel, tablolar, csv }; return; }

const { P, m: L, dil, kok: K, koken } = AYAR, $ = i => document.getElementById(i), kac = xml, ek = dil === 'en' ? 'en/' : '';
$('s').innerHTML = P.map(p => `<div class="dosya"><div><b>${kac(p.ad)}</b><br><span class="mut">${L.tabloalan.replace('{}', p.n.toLocaleString(dil))}</span></div><button type="button" class="b" data-p="${p.id}" data-t="xlsx" aria-label="${kac(p.ad)} Excel">Excel</button><button type="button" data-p="${p.id}" data-t="csv" aria-label="${kac(p.ad)} CSV">CSV</button></div>`).join('');
$('s').addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b || b.disabled) return;
  const p = P.find(x => x.id === b.dataset.p), y = b.textContent, al = u => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw 0; return r.json(); });
  b.disabled = true; $('d').textContent = `${p.ad}: ${L.hazirla}`;
  try {
    const [v, i, k] = await Promise.all([al(`${K}${p.depo}/${ek}veri.json`), al(`${dil === 'en' ? '../' : ''}iliski/${p.id}.json`), al('kodlar.json')]);
    const s = tablolar(p, v, i, k, L, `${koken}${p.depo}/${ek}`, new Date().toISOString().slice(0, 10));
    const blob = b.dataset.t === 'csv' ? new Blob([csv(s[1].satir, dil === 'tr' ? ';' : ',')], { type: 'text/csv;charset=utf-8' }) : await excel(s);
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${p.depo.replace('.tablo.rehberi', '').replace(/\./g, '-')}-${L.dosya}.${b.dataset.t}`; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    $('d').textContent = '';
  } catch { $('d').textContent = L.bozuk; }
  b.disabled = false; b.textContent = y;
});
})(this);
