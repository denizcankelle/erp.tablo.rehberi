// Sorgu oluşturucu sayfası. Bağlantı ve SQL işi sorgu.js dosyasındadır.
(() => {
const { P, m: L, kok, dil } = AYAR, $ = i => document.getElementById(i);
const kac = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const sade = s => String(s).toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i');
const doldur = (s, ...x) => x.reduce((a, y) => a.replace('{}', y), s), duz = s => s.replace(/`/g, '');
const bellek = {}, sakla = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem('erp-' + k)); localStorage.setItem('erp-' + k, JSON.stringify(v)); } catch { return null; } };
let p, M, secim = [], tercih = {}, ayar = sakla('ayar') || {};

const adres = p => `${kok}${p.depo}/${dil === 'en' ? 'en/' : ''}`;
async function yukle(id) {
  if (bellek[id]) return bellek[id];
  const x = P.find(y => y.id === id), al = u => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw 0; return r.json(); });
  const [v, i] = await Promise.all([al(adres(x) + 'veri.json'), al((dil === 'en' ? '../' : '') + `iliski/${id}.json`)]);
  const M = Sorgu.model(id, v, i);
  M.liste = [...M.T.values()].map(t => ({ t, s: sade(t.ad + ' ' + t.ac), ad: sade(t.ad), one: M.one[t.ad] ? 0 : 1 }));
  return bellek[id] = M;
}
const alan = (k, ad, deger) => `<label class="e">${kac(ad)}<input type="text" data-ayar="${k}" value="${kac(ayar[p.id + k] ?? deger)}" autocomplete="off" autocapitalize="off" spellcheck="false"></label>`;
function ust() {
  const K = Sorgu.KURAL[p.id];
  $('ust').innerHTML = `<div class="sira"><label class="e">${L.sec}<select id="p">${P.map(x => `<option value="${x.id}"${x === p ? ' selected' : ''}>${kac(x.ad)}</option>`).join('')}</select></label>`
    + (K.logo ? alan('firma', L.firma, '001') + alan('donem', L.donem, '01') : '') + (K.bc ? alan('sirket', L.sirket, 'CRONUS') : '') + (K.sirket ? alan('sirket', L.sirketkod, 'usmf') : '')
    + (p.id === 'b1' ? `<label class="e">${L.hana}<select data-ayar="hana"><option value="">SQL Server</option><option value="1"${ayar.b1hana ? ' selected' : ''}>SAP HANA</option></select></label>` + (ayar.b1hana ? alan('sema', L.sema, 'SEMA') : '') : '')
    + (K.ust ? alan('ust', L.ust, '100') : '') + (p.id === 'sap' ? alan('sema', L.sema, 'SAPHANADB') : '')
    + `<label class="e">${L.sinir}<select data-ayar="sinir">${[100, 1000, 0].map(n => `<option value="${n}"${String(ayar[p.id + 'sinir'] ?? 100) === String(n) ? ' selected' : ''}>${n || L.sinirsiz}</option>`).join('')}</select></label></div>`;
}
function bulunan(q) {
  const k = sade(q).split(/\s+/).filter(Boolean);
  if (!k.length) return [];
  return M.liste.filter(x => k.every(w => x.s.includes(w)) && !secim.some(y => y.t === x.t.ad))
    .map(x => [(k.every(w => x.ad.includes(w)) ? 0 : 1) + x.one * 0.5 + (x.t.alan.length ? 0 : 3) + x.ad.length / 200, x.t]).sort((a, b) => a[0] - b[0]).slice(0, 8).map(x => x[1]);
}
function oneriler() {
  if (!secim.length) return [];
  const g = new Map();
  secim.forEach(({ t }) => (M.B.get(t) || []).forEach((e, i) => { const x = M.T.get(e.k); if (x.alan.length && !secim.some(y => y.t === e.k)) g.set(e.k, Math.min(g.get(e.k) ?? 9e9, i + (M.one[e.k] ? 0 : 1000) + (e.ileri ? 0 : 300))); }));
  return [...g].sort((a, b) => a[1] - b[1]).slice(0, 8).map(x => M.T.get(x[0]));
}
const dugme = (t, ek = '') => `<button type="button" data-ekle="${kac(t.ad)}"${t.alan.length ? '' : ' disabled'}${ek}><code>${kac(t.ad)}</code><span>${kac(duz(t.ac))}</span></button>`;
function tablolar(odak) {
  const acik = new Set([...document.querySelectorAll('#tablo details[open]')].map(d => d.dataset.t));
  $('tablo').innerHTML = (secim.length ? `<h2>${L.secilen}</h2>` : '') + secim.map((s, i) => {
    const t = M.T.get(s.t);
    return `<div class="kart"><div><div><a href="${adres(p)}tablo/${s.t.replace(/^\/|\/$/g, '').replace(/\W+/g, '_')}.html"><code><b>${kac(s.t)}</b></code></a> <span class="mut">${i ? '' : L.ana + '. '}${kac(duz(t.ac))}</span></div><button type="button" data-cikar="${i}" aria-label="${kac(L.cikar + ' ' + s.t)}">${L.cikar}</button></div>
<details data-t="${kac(s.t)}"${acik.has(s.t) ? ' open' : ''}><summary>${doldur(L.alan, s.alan.length)}</summary>${i ? `<button type="button" data-basa="${i}">${L.basa}</button> ` : ''}<input type="search" data-alanara="${i}" placeholder="${L.alanara}" aria-label="${L.alanara}" autocomplete="off" autocapitalize="off" spellcheck="false" style="margin-top:8px"><div class="alan" id="alan${i}"></div></details></div>`;
  }).join('') + `<h2><label for="ara">${L.ara}</label></h2><input id="ara" type="search" autocomplete="off" autocapitalize="off" spellcheck="false"><div class="liste" id="bul"></div>`
    + (secim.length ? '' : `<p><button type="button" class="b" id="ornek">${L.ornek}</button></p>`)
    + (oneriler().length ? `<p class="mut">${L.oneri}</p><div class="oneri">${oneriler().map(t => dugme(t)).join('')}</div>` : '');
  secim.forEach((_, i) => alanlar(i, ''));
  if (odak) $('ara').focus({ preventScroll: true });
}
function alanlar(i, q) {
  const s = secim[i], t = M.T.get(s.t), k = sade(q).split(/\s+/).filter(Boolean), sec = new Set(s.alan);
  const l = t.alan.filter(a => k.every(w => sade(a[0] + ' ' + a[1]).includes(w))).sort((a, b) => sec.has(b[0]) - sec.has(a[0])), n = 60;
  $('alan' + i).innerHTML = l.slice(0, n).map(a => `<label><input type="checkbox" data-alan="${i}" value="${kac(a[0])}"${sec.has(a[0]) ? ' checked' : ''}><span style="color:var(--fg)"><code>${kac(a[0])}</code><span>${kac(duz(a[1] || ''))}</span></span></label>`).join('') + (l.length > n ? `<p class="mut">${doldur(L.daha, l.length - n)}</p>` : '');
}
function sonuc() {
  const u = new URLSearchParams({ p: p.id });
  if (secim.length) u.set('t', secim.map(s => s.t + ':' + s.alan.join(',')).join(';'));
  history.replaceState(null, '', '?' + u);
  if (!secim.length) { $('sonuc').innerHTML = ''; return; }
  const a = { dil, tercih, hana: p.id === 'b1' && ayar.b1hana, sinir: +(ayar[p.id + 'sinir'] ?? 100) };
  for (const k of ['firma', 'donem', 'sirket', 'sema', 'ust']) if (ayar[p.id + k]) a[k] = ayar[p.id + k];
  const r = Sorgu.yaz(M, secim, a);
  const coklu = r.dugum.map((d, i) => ({ d, i })).filter(({ d }) => d.secenek && d.secenek.length > 1);
  const es = o => o.x.es.map(([x, y]) => `${x} = ${y}`).join(', ') + (o.x.sabit.length ? ` (${o.x.sabit.map(s => `${s[1]} ${s[2]} ${Array.isArray(s[3]) ? s[3].join(', ') : s[3] === '' ? "''" : s[3]}`).join(', ')})` : '');
  $('sonuc').innerHTML = (coklu.length ? `<h2>${L.bag}</h2>` + coklu.map(({ d }) => `<label class="e">${kac(doldur(L.bagsec, d.t))}<select data-bag="${kac(r.dugum[d.ust].t + '>' + d.t)}">${d.secenek.slice(0, 40).map(o => `<option value="${o.x.no}"${o.x.no === d.bag.x.no ? ' selected' : ''}>${kac(es(o))}</option>`).join('')}</select></label>`).join('') : '')
    + `<h2>${L.sonuc}</h2><div class="s"><button type="button" class="b" id="kopya">${L.kopya}</button><pre tabindex="0"><code id="q">${kac(r.sql)}</code></pre></div>`
    + (r.uyari.length ? `<h2>${L.dikkat}</h2><ul>${r.uyari.map(x => `<li>${kac(x)}</li>`).join('')}</ul>` : '') + `<p class="mut">${L.paylas}</p>`;
}
const ekle = t => { if (M.T.get(t)?.alan.length && !secim.some(s => s.t === t)) secim.push({ t, alan: Sorgu.onerilen(M, t) }); };
async function sec(id, t) {
  p = P.find(x => x.id === id) || P[0]; secim = []; tercih = {};
  ust(); $('tablo').innerHTML = `<p class="mut">${L.yukle}</p>`; $('sonuc').innerHTML = '';
  const bu = p;
  try { const y = await yukle(p.id); if (bu !== p) return; M = y; } catch { $('tablo').innerHTML = `<p>${L.bozuk}</p>`; return; }
  (t || '').split(';').filter(Boolean).forEach(x => { const i = x.lastIndexOf(':'), ad = i < 0 ? x : x.slice(0, i), a = i < 0 ? [] : x.slice(i + 1).split(',').filter(Boolean); if (!M.T.has(ad)) return; ekle(ad); const s = secim.find(y => y.t === ad); if (s && i >= 0) s.alan = a.filter(z => M.T.get(ad).var.has(z)); });
  tablolar(); sonuc();
}
const ana = document.querySelector('main');
ana.addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.ekle) { ekle(b.dataset.ekle); tablolar(b.closest('#bul')); sonuc(); }
  else if (b.dataset.cikar) { secim.splice(+b.dataset.cikar, 1); tablolar(); sonuc(); }
  else if (b.dataset.basa) { secim.unshift(...secim.splice(+b.dataset.basa, 1)); tablolar(); sonuc(); }
  else if (b.id === 'ornek') { p.ornek.forEach(ekle); tablolar(); sonuc(); }
  else if (b.id === 'kopya') {
    const q = $('q');
    try { await navigator.clipboard.writeText(q.textContent); } catch { const r = document.createRange(); r.selectNodeContents(q); getSelection().removeAllRanges(); getSelection().addRange(r); document.execCommand('copy'); }
    b.textContent = L.oldu; setTimeout(() => { b.textContent = L.kopya; }, 1500);
  }
});
ana.addEventListener('input', e => {
  const x = e.target;
  if (x.id === 'ara') { const l = bulunan(x.value); $('bul').innerHTML = l.map(t => dugme(t)).join('') + (x.value.trim() && !l.length ? `<p class="mut">${L.yok}</p>` : '') + (l.some(t => !t.alan.length) ? `<p class="mut">${L.bos}</p>` : ''); }
  else if (x.dataset.alanara) alanlar(+x.dataset.alanara, x.value);
  else if (x.dataset.ayar && x.type === 'text') { ayar[p.id + x.dataset.ayar] = x.value.trim(); sakla('ayar', ayar); sonuc(); }
});
ana.addEventListener('change', e => {
  const x = e.target;
  if (x.id === 'p') sec(x.value);
  else if (x.dataset.alan) { const s = secim[+x.dataset.alan]; x.checked ? s.alan.push(x.value) : s.alan = s.alan.filter(a => a !== x.value); x.closest('details').querySelector('summary').textContent = doldur(L.alan, s.alan.length); sonuc(); }
  else if (x.dataset.bag) { tercih[x.dataset.bag] = +x.value; sonuc(); }
  else if (x.dataset.ayar === 'hana') { ayar.b1hana = x.value; sakla('ayar', ayar); ust(); sonuc(); }
  else if (x.dataset.ayar && x.tagName === 'SELECT') { ayar[p.id + x.dataset.ayar] = x.value; sakla('ayar', ayar); sonuc(); }
});
const u = new URLSearchParams(location.search);
sec(u.get('p') || 'tiger', u.get('t'));
})();
