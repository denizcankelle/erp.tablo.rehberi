"""Geçiş sayfaları: bir programın alanlarının diğerinde nereye yazılacağı.

Kaynak: arac/gecis/<ad>.txt
  @kaynak, @hedef          program kimlikleri (karsilastirma.py)
  @giris, @uyari, @sira, @kontrol   metin; Türkçe | İngilizce
  # Bölüm adı | English
  KAYNAK TABLO, ... => HEDEF TABLO, ...      bölümün ilk satırı
  > bölüm açıklaması | English
  ALAN, ... => ALAN, ... :: not | English     bölümde birden çok tablo varsa TABLO.ALAN, karşılığı yoksa -
Adlar her üretimde rehberlerin verisiyle denetlenir.
"""
import html
import re
from pathlib import Path

e = html.escape
KLASOR = Path(__file__).resolve().parent / "gecis"
SABLON = Path(__file__).resolve().parent / "gecis-sablon.html"

M = {
    "tr": dict(ad="{} → {} geçişi: alan eşleştirme", tanim="{0} verisini {1} programına aktarırken hangi tablo ve alan nereye yazılır? {2} alan eşleşmesi, kod dönüşümleri ve aktarım sırası.",
               sira="Aktarım sırası", kontrol="Aktarımdan sonra kontrol", bolum="Bölümler", yok="karşılığı yok", ara="Ortak arama", kars="Tablo karşılıkları", gecis="Geçiş sayfaları",
               basliklar=("Kaynak alan", "Hedef alan", "Dönüşüm"), liste="Geçiş sayfaları", liste_giris="Bir ERP programından diğerine geçerken hangi alan nereye yazılır? Her sayfada tablo ve alan karşılıkları, kod dönüşümleri ve aktarım sırası var.",
               not_="Üretici firmaların resmî dokümanı değildir. Alanlar rehberlerdeki adlarla denetlenmiştir; aktarımdan önce kendi kurulumunuzda deneyin. Marka adları ilgili sahiplerine aittir.",
               hata="Yanlış veya eksik eşleşme bildir", form="karsilik-duzeltme.yml", say="{} bölüm, {} alan eşleşmesi", diger="English", site="ERP Tablo Rehberi"),
    "en": dict(ad="{} to {} migration: field mapping", tanim="Which table and field goes where when you move {0} data to {1}? {2} field mappings, code conversions and the loading order.",
               sira="Loading order", kontrol="Check after loading", bolum="Sections", yok="no counterpart", ara="Search all programs", kars="Table equivalents", gecis="Migration pages",
               basliklar=("Source field", "Target field", "Conversion"), liste="Migration pages", liste_giris="Which field goes where when you move from one ERP program to another? Each page has table and field mappings, code conversions and the loading order.",
               not_="This is not official vendor documentation. Field names are checked against the guides; try the load on your own system first. Product names belong to their owners.",
               hata="Report a wrong or missing mapping", form="fix-match.yml", say="{} sections, {} field mappings", diger="Türkçe", site="ERP Table Guide"),
}


def ikili(s):
    a, _, b = s.partition(" | ")
    return {"tr": a.strip(), "en": b.strip()}


def oku(yol):
    s = dict(ad=yol.stem, bolum=[])
    for no, l in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        l = l.strip()
        if not l:
            continue
        if l[0] == "@":
            k, _, v = l[1:].partition(" ")
            s[k] = v if k in ("kaynak", "hedef") else ikili(v)
        elif l[0] == "#":
            s["bolum"].append(dict(ad=ikili(l[1:]), not_=None, satir=[], tablo=None))
        elif l[0] == ">":
            s["bolum"][-1]["not_"] = ikili(l[1:])
        else:
            b = s["bolum"][-1]
            sol, _, kalan = l.partition(" => ")
            sag, _, n = kalan.partition(" :: ")
            bol = lambda x: [] if x.strip() == "-" else [y.strip() for y in x.split(", ")]
            if b["tablo"] is None:
                b["tablo"] = (bol(sol), bol(sag))
            else:
                b["satir"].append((bol(sol), bol(sag), ikili(n) if n else None, no))
    return s


def coz(ad, tablolar, alan):
    """'TABLO.ALAN' veya 'ALAN' → (tablo, alan). BC tablo adlarında nokta olabildiği için en uzun ad denenir."""
    for t in sorted(alan, key=len, reverse=True):
        if ad.startswith(t + ".") and ad[len(t) + 1:] in alan[t]:
            return t, ad[len(t) + 1:]
    for t in tablolar:
        if t in alan and ad in alan[t]:
            return t, ad
    return None


def hazirla(alan):
    sayfalar, hatalar = [], []
    for yol in sorted(KLASOR.glob("*.txt")):
        s = oku(yol)
        K, H = alan[s["kaynak"]], alan[s["hedef"]]
        metin = [(k, s[k]) for k in ("giris", "uyari", "sira", "kontrol")]
        for b in s["bolum"]:
            metin += [("bölüm", b["ad"])] + ([("açıklama", b["not_"])] if b["not_"] else [])
            for tl, A in zip(b["tablo"], (K, H)):
                hatalar += [f"{yol.name}: {t} tablosu yok" for t in tl if t not in A]
            yeni = []
            for sol, sag, n, no in b["satir"]:
                if n:
                    metin.append((f"satır {no}", n))
                cift = []
                for liste, tl, A in ((sol, b["tablo"][0], K), (sag, b["tablo"][1], H)):
                    c = [coz(x, tl, A) for x in liste]
                    hatalar += [f"{yol.name}:{no}: {x} bulunamadı ({', '.join(tl)})" for x, y in zip(liste, c) if y is None]
                    cift.append([y for y in c if y])
                yeni.append((*cift, n))
            b["satir"] = yeni
        hatalar += [f"{yol.name}: {k} İngilizcesi eksik: {v['tr'][:40]}" for k, v in metin if not v["tr"] or not v["en"]]
        s["say"] = sum(len(b["satir"]) for b in s["bolum"])
        sayfalar.append(s)
    return sayfalar, hatalar


def uret(docs, dil, sayfalar, programlar, bilgi, site, koken, dosya_adi, capa):
    """docs[/en]/gecis/*.html sayfalarını yazar."""
    m, P = M[dil], {p["id"]: p for p in programlar}
    ek = "en/" if dil == "en" else ""
    hedef = docs / ek / "gecis"
    hedef.mkdir(parents=True, exist_ok=True)
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'

    def yaz(dosya, baslik, tanim, govde, renk, ust):
        yol = "" if dosya == "index.html" else dosya
        oteki = f"../en/gecis/{yol}" if dil == "tr" else f"../../gecis/{yol}"
        d = {"DIL": dil, "BASLIK": e(baslik), "TANIM": e(tanim), "ADRES": f"{site}{ek}gecis/{yol}", "ADRES_TR": f"{site}gecis/{yol}", "ADRES_EN": f"{site}en/gecis/{yol}",
             "RENK": renk, "UST": ust, "GOVDE": govde, "DIGER": f'<a href="{oteki}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger"]}</a>', "NOT": m["not_"], "HATA": forma}
        (hedef / dosya).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")

    liste = []
    for s in sayfalar:
        a, b = P[s["kaynak"]], P[s["hedef"]]
        baslik = m["ad"].format(a["ad"], b["ad"])
        bag = lambda p, t: f'<a href="{koken}{p["depo"]}/{ek}tablo/{dosya_adi(t)}"><code>{e(t)}</code></a>'

        def hucre(cift, tl, p):
            if not cift:
                return m["yok"]
            cok = len(tl) > 1
            return ", ".join(f"<code>{e(f)}</code>" for _, f in cift) + (f'<small>{e(", ".join(dict.fromkeys(t for t, _ in cift)))}</small>' if cok or any(t not in tl for t, _ in cift) else "")

        g = [f"<h1>{e(baslik)}</h1>", f"<p>{e(s['giris'][dil])}</p>", f'<p class="u">{e(s["uyari"][dil])}</p>',
             f"<p><b>{m['sira']}:</b> {e(s['sira'][dil])}.</p>", f"<p><b>{m['kontrol']}:</b> {e(s['kontrol'][dil])}</p>",
             f'<nav aria-label="{m["bolum"]}"><ul>' + "".join(f'<li><a href="#{capa(x["ad"][dil])}">{e(x["ad"][dil])}</a></li>' for x in s["bolum"]) + "</ul></nav>"]
        for x in s["bolum"]:
            g.append(f'<h2 id="{capa(x["ad"][dil])}">{e(x["ad"][dil])}</h2>')
            g.append('<p class="t"><span class="a">' + ", ".join(bag(a, t) for t in x["tablo"][0]) + '</span> → <span class="b">' + ", ".join(bag(b, t) for t in x["tablo"][1]) + "</span></p>")
            if x["not_"]:
                g.append(f"<p>{e(x['not_'][dil])}</p>")
            if x["satir"]:
                g.append("<table><thead><tr>" + "".join(f'<th scope="col">{t}</th>' for t in (a["ad"], b["ad"], m["basliklar"][2])) + "</tr></thead><tbody>")
                g += [f"<tr><td>{hucre(k, x['tablo'][0], a)}</td><td>{hucre(h, x['tablo'][1], b)}</td><td>{e(n[dil]) if n else ''}</td></tr>" for k, h, n in x["satir"]]
                g.append("</tbody></table>")
        renk = ":root{--a:%s;--b:%s}@media(prefers-color-scheme:dark){:root{--a:%s;--b:%s}}" % (a["renk"][0], b["renk"][0], a["renk"][1], b["renk"][1])
        ust = f'<a href="../">{m["site"]}</a>, <a href="./">{m["gecis"]}</a>'
        yaz(s["ad"] + ".html", baslik, m["tanim"].format(a["ad"], b["ad"], s["say"]), "\n".join(g), renk, ust)
        liste.append(f'<li><a href="{s["ad"]}.html">{e(a["ad"])} → {e(b["ad"])}</a><br><small>{m["say"].format(len(s["bolum"]), s["say"])}</small></li>')
    yaz("index.html", m["liste"], m["liste_giris"], f"<h1>{m['liste']}</h1><p>{m['liste_giris']}</p><ul>" + "".join(liste) + "</ul>", "", f'<a href="../">{m["site"]}</a>, <a href="../karsilastirma.html">{m["kars"]}</a>')
