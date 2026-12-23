// Kod arama. Eşleştirme MCP sunucusunda da kullanılır (mcp/).
(function (kok) {
'use strict';
const sade = s => String(s).toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i');
const kisa = t => t.replace(/^(LG_XXX_XX_|LG_XXX_|LV_XXX_XX_|LV_XXX_|LG_|L_|TBL|tab)/, '');
function hazir(v) {
  return v.k.map(([p, f, ac, k, t]) => ({ p: v.p[p], f, ac, k, t, sf: sade(f), sac: ' ' + sade(ac), st: t.map(x => [sade(x), sade(kisa(x))]), sk: k.map(([a, b]) => [sade(a), ' ' + sade(b)]) }));
}
// Sonuç: [{ x: kayıt, i: eşleşen kod sıraları }]; önce alan adı tam eşleşenler
function ara(liste, q, program, durak = '') {
  const at = new Set(sade(durak).split(' ')), w = sade(q).split(/[\s=:.,'"?]+/).filter(x => x && !at.has(x));
  if (!w.length) return [];
  const r = [];
  for (const x of liste) {
    if (program && x.p !== program) continue;
    let puan = 0, kodlar = null, olmadi = false, alan = false;
    for (const k of w) {
      const tam = x.sf === k, icinde = k.length > 2 && x.sf.includes(k), tablo = k.length > 2 && x.st.some(([a, b]) => a === k || b === k), acik = k.length > 2 && x.sac.includes(' ' + k);
      const kod = x.sk.map((s, i) => s[0] === k ? i : -1).filter(i => i >= 0), anlam = k.length > 2 ? x.sk.map((s, i) => s[1].includes(' ' + k) || s[1].includes('(' + k) ? i : -1).filter(i => i >= 0) : [];
      if (tam || tablo || icinde || acik) { puan += tam ? 10 : tablo ? 6 : icinde ? 5 : 2; alan = alan || tam || icinde || tablo || acik; }
      else if (kod.length || anlam.length) { const y = kod.length ? kod : anlam; kodlar = kodlar ? kodlar.filter(i => y.includes(i)) : y; puan += kod.length ? 3 : 2; if (!kodlar.length) olmadi = true; }
      else olmadi = true;
      if (olmadi) break;
    }
    if (olmadi || (!alan && w.length === 1 && w[0].length < 3)) continue;
    if (!alan && kodlar && w.every(k => k.length < 3)) continue;
    r.push({ x, i: kodlar, n: puan + Math.min(x.k.length, 30) / 40 + Math.min(x.t.length, 5) / 20 });
  }
  return r.sort((a, b) => b.n - a.n);
}
const api = { hazir, ara, kisa };
if (typeof module !== 'undefined') { module.exports = api; return; }

const { P, m: L, dil, kok: K } = AYAR, $ = i => document.getElementById(i), SINIR = 30;
const kac = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), doldur = (s, x) => s.replace('{}', x);
const adres = (p, t) => `${K}${p.depo}/${dil === 'en' ? 'en/' : ''}tablo/${t.replace(/^\/|\/$/g, '').replace(/\W+/g, '_')}.html`;
let liste;
const tablo = (k, bas) => `<table class="kod"><thead><tr><th scope="col">${L.kod}</th><th scope="col">${L.anlam}</th></tr></thead><tbody>${k.map(([a, b]) => `<tr><td><code>${kac(a)}</code></td><td>${kac(b.replace(/`/g, ''))}</td></tr>`).join('')}</tbody></table>`;
function goster() {
  const q = $('q').value.trim(), p = $('p').value, u = new URLSearchParams({ ...(q && { q }), ...(p && { p }) }).toString();
  history.replaceState(null, '', u ? '?' + u : location.pathname);
  if (!liste) return;
  const r = ara(liste, q, p, L.durak);
  $('d').textContent = !q ? '' : r.length ? doldur(L.bulundu, r.length) + (r.length > SINIR ? doldur(L.ilk, SINIR) : '') : L.sonucyok;
  $('s').innerHTML = r.slice(0, SINIR).map(({ x, i }) => {
    const pr = P.find(y => y.id === x.p), k = i ? i.map(n => x.k[n]) : x.k;
    return `<div class="kart"><p style="margin:0"><code><b>${kac(x.f)}</b></code> ${kac(x.ac.replace(/`/g, ''))}</p><p class="mut" style="margin:2px 0">${kac(pr.ad)}: ${x.t.slice(0, 3).map(t => `<a href="${adres(pr, t)}"><code>${kac(t)}</code></a>`).join(', ')}${x.t.length > 3 ? ', ' + doldur(L.tablolar, x.t.length - 3) : ''}</p>${tablo(k)}${i && k.length < x.k.length ? `<details><summary>${doldur(L.butun, x.k.length)}</summary>${tablo(x.k)}</details>` : ''}</div>`;
  }).join('');
}
$('p').innerHTML = `<option value="">${L.hepsi}</option>` + P.map(p => `<option value="${p.id}">${kac(p.ad)}</option>`).join('');
const u = new URLSearchParams(location.search);
$('q').value = u.get('q') || ''; $('p').value = u.get('p') || '';
let z; $('q').addEventListener('input', () => { clearTimeout(z); z = setTimeout(goster, 120); }); $('p').addEventListener('change', goster);
$('d').textContent = L.yukle;
fetch('kodlar.json', { cache: 'no-cache' }).then(r => { if (!r.ok) throw 0; return r.json(); }).then(v => { liste = hazir(v); goster(); }).catch(() => { $('d').textContent = L.bozuk; });
})(this);
