"""Nasıl yapılır sayfaları: sık sorulan sorulara kısa cevap ve hazır SQL.

Kaynak: arac/nasil/<ad>.txt
  @program                 program kimliği (karsilastirma.py)
  @soru, @cevap            metin; Türkçe | İngilizce
  @alan TABLO: ALAN, ...   sayfada açıklamasıyla gösterilecek alanlar (açıklama rehberden gelir)
  @kod başlık | title      ardından gelen "KOD ; anlamı | meaning" satırları tablo olur
  @not metin | text        birden çok olabilir
  @sql                     dosyanın sonuna kadar SQL; {{türkçe|english}} parçaları dile göre seçilir
Tablo ve alan adları her üretimde rehberlerin verisiyle denetlenir.
"""
import html
import json
import re
from urllib.parse import quote
from pathlib import Path

from gecis import ikili

e = html.escape
KLASOR = Path(__file__).resolve().parent / "nasil"
SABLON = Path(__file__).resolve().parent / "nasil-sablon.html"
SIRA = "tiger go netsis mikro nebim b1 sap r3 bc fo odoo erpnext ebs wolvox eta dolibarr idempiere ofbiz".split()

M = {
    "tr": dict(liste="Nasıl yapılır?", giris="ERP veritabanında sık sorulan sorular: kısa cevap, hazır SQL sorgusu ve kullanılan alanların açıklaması. Sorgular yalnızca okuma yapar.",
               sorgu="Hazır sorgu", kopya="Sorguyu kopyala", oldu="Kopyalandı", alan="Kullanılan tablo ve alanlar", dikkat="Dikkat edilecekler", ilgili="İlgili sayfalar",
               kur="Bu tablolarla yeni sorgu oluştur", rapor="{} için diğer hazır sorgular", ara="{} tablolarında ara", kars="Aynı bilgi diğer programlarda nerede?", basliklar=("Alan", "Açıklama"), kodlar=("Kod", "Anlamı"),
               not_="Üretici firmaların resmî dokümanı değildir. Sorgular uydurma veriyle denendi; kendi veritabanınızda sonucu programın raporuyla karşılaştırın. Marka adları ilgili sahiplerine aittir.",
               hata="Hata bildir", form="karsilik-duzeltme.yml", diger="English", site="ERP Tablo Rehberi"),
    "en": dict(liste="How to", giris="Common questions about ERP databases: a short answer, a ready SQL query and a description of the fields it uses. The queries only read data.",
               sorgu="Ready query", kopya="Copy the query", oldu="Copied", alan="Tables and fields used", dikkat="Things to watch", ilgili="Related pages",
               kur="Build a new query with these tables", rapor="Other ready queries for {}", ara="Search {} tables", kars="Where is this in other programs?", basliklar=("Field", "Description"), kodlar=("Code", "Meaning"),
               not_="This is not official vendor documentation. The queries were tested with made-up data; compare the result with the program's own report on your database. Product names belong to their owners.",
               hata="Report an error", form="fix-match.yml", diger="Türkçe", site="ERP Table Guide"),
}


def kisalt(s, sinir=158):
    """Arama sonucunda kesilmeyecek özet: tam cümlede biter, sığmazsa son sözcükte kesilir."""
    if len(s) <= sinir:
        return s
    son = max((m.end() for m in re.finditer(r"[.;](?= )", s) if m.end() <= sinir), default=0)
    if son >= 70:
        return s[:son].rstrip(";.") + "."
    return s[:sinir - 3].rsplit(" ", 1)[0].rstrip(",;:(") + "..."


def dilde(s, dil):
    return re.sub(r"\{\{(.*?)\|(.*?)\}\}", lambda x: x[1 if dil == "tr" else 2], s)


def oku(yol):
    s = dict(ad=yol.stem, alan=[], kod=[], not_=[], kars=None)
    ust, _, sql = yol.read_text(encoding="utf-8").partition("@sql\n")
    s["sql"] = sql.strip() + "\n"
    for no, l in enumerate(ust.splitlines(), 1):
        l = l.strip()
        if not l:
            continue
        if l[0] != "@":
            k, _, a = l.partition(" ; ")
            s["kod"][-1][1].append((k.strip(), ikili(a)))
            continue
        k, _, v = l[1:].partition(" ")
        if k == "alan":
            t, _, f = v.rpartition(": ")
            s["alan"].append((t, f.split(", ")))
        elif k == "kod":
            s["kod"].append((ikili(v), []))
        elif k == "not":
            s["not_"].append(ikili(v))
        else:
            s[k] = v if k in ("program", "kars") else ikili(v)
    return s


def genel(t):
    """Sorgudaki LG_001_01_CLFLINE → rehberdeki LG_XXX_XX_CLFLINE."""
    return re.sub(r"^(L[GV])_001_01_", r"\1_XXX_XX_", re.sub(r"^(L[GV])_001_(?!01_)", r"\1_XXX_", t))


def hazirla(alan):
    sayfalar, hatalar = [], []
    for yol in sorted(KLASOR.glob("*.txt")):
        s = oku(yol)
        A = alan[s["program"]]
        for t, fs in s["alan"]:
            hatalar += [f"{yol.name}: {t} tablosu yok"] if t not in A else [f"{yol.name}: {t}.{f} yok" for f in fs if f not in A[t]]
        sql = re.sub(r"--.*", "", dilde(s["sql"], "tr"))
        cte = set(re.findall(r"(\w+) AS \(", sql))
        bcad = {re.sub(r"[.\"\\/'%\]\[]", "_", t): t for t in A} if s["program"] == "bc" else {}
        ham = [next(filter(None, x)) for x in re.findall(r"\b(?:FROM|JOIN)\s+(?:dbo\.|SAPHANADB\.)?(?:\[CRONUS\$([^$]+)\$[^\]]+\]|`([^`]+)`|(\w+))", sql)]
        gorulen = {bcad.get(x) or genel(x) for x in ham} - cte - {"DUMMY"}
        if s["program"] == "ebs":  # Oracle büyük küçük harf ayırmaz
            gorulen = {t.upper() for t in gorulen} - {"DUAL"}
        listede = {t for t, _ in s["alan"]}
        hatalar += [f"{yol.name}: sorgudaki {t} tablosu rehberde yok" for t in gorulen if t not in A]
        hatalar += [f"{yol.name}: {t} sorguda var, @alan listesinde yok" for t in gorulen - listede]
        metin = [s["soru"], s["cevap"], *s["not_"]] + [k[0] for k in s["kod"]] + [a for k in s["kod"] for _, a in k[1]]
        hatalar += [f"{yol.name}: İngilizcesi eksik: {m['tr'][:40]}" for m in metin if not m["tr"] or not m["en"]]
        sayfalar.append(s)
    sayfalar.sort(key=lambda s: SIRA.index(s["program"]))
    return sayfalar, hatalar


def uret(docs, dil, sayfalar, programlar, aciklama, site, koken, dosya_adi, kavramlar):
    """docs[/en]/nasil/*.html. aciklama: {program: {tablo: (başlık, {alan: açıklama})}}"""
    m, P = M[dil], {p["id"]: p for p in programlar}
    ek = "en/" if dil == "en" else ""
    hedef = docs / ek / "nasil"
    hedef.mkdir(parents=True, exist_ok=True)
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'

    def yaz(dosya, baslik, tanim, govde, renk, ust, veri=""):
        yol = "" if dosya == "index.html" else dosya
        oteki = f"../en/nasil/{yol}" if dil == "tr" else f"../../nasil/{yol}"
        d = {"DIL": dil, "BASLIK": e(baslik), "TANIM": e(tanim), "ADRES": f"{site}{ek}nasil/{yol}", "ADRES_TR": f"{site}nasil/{yol}", "ADRES_EN": f"{site}en/nasil/{yol}", "VERI": veri, "OLDU": m["oldu"],
             "RENK": renk, "UST": ust, "GOVDE": govde, "DIGER": f'<a href="{oteki}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger"]}</a>', "NOT": m["not_"], "HATA": forma}
        (hedef / dosya).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")

    # Metindeki tablo ve alan adları `...` içinde yazılır
    kodlu = lambda x: re.sub(r"`([^`]+)`", r"<code>\1</code>", e(x))
    duz = lambda x: x.replace("`", "")
    tablo = lambda bas, satir: "<table><thead><tr>" + "".join(f'<th scope="col">{b}</th>' for b in bas) + "</tr></thead><tbody>" + "".join(f"<tr><td><code>{e(a)}</code></td><td>{b}</td></tr>" for a, b in satir) + "</tbody></table>"
    for s in sayfalar:
        p = P[s["program"]]
        kok = f'{koken}{p["depo"]}/{ek}'
        g = [f"<h1>{e(s['soru'][dil])}</h1>", f'<p class="c">{kodlu(s["cevap"][dil])}</p>']
        for bas, satir in s["kod"]:
            g += [f"<h2>{kodlu(bas[dil])}</h2>", tablo(m["kodlar"], [(k, e(a[dil])) for k, a in satir])]
        g += [f"<h2>{m['sorgu']}</h2>", f'<div class="s"><button type="button">{m["kopya"]}</button><pre tabindex="0"><code>{e(dilde(s["sql"], dil))}</code></pre></div>']
        g.append(f"<h2>{m['dikkat']}</h2><ul>" + "".join(f"<li>{kodlu(n[dil])}</li>" for n in s["not_"]) + "</ul>")
        g.append(f"<h2>{m['alan']}</h2>")
        for t, fs in s["alan"]:
            baslik, ac = aciklama[s["program"]][t]
            g.append(f'<h3><a href="{kok}tablo/{dosya_adi(t)}"><code>{e(t)}</code></a> <span>{kodlu(baslik)}</span></h3>')
            g.append(tablo(m["basliklar"], [(f, kodlu(ac.get(f) or "")) for f in fs]))
        ayni = [x for x in sayfalar if x["program"] == s["program"] and x is not s]
        ilgili = [f'<li><a href="{x["ad"]}.html">{e(x["soru"][dil])}</a></li>' for x in ayni]
        ilgili.append(f'<li><a href="../sorgu.html?p={p["id"]}&amp;t={e(quote(";".join(t for t, _ in s["alan"])))}">{m["kur"]}</a></li>')
        ilgili.append(f'<li><a href="{kok}?g=sorgular">{e(m["rapor"].format(p["ad"]))}</a></li><li><a href="{kok}">{e(m["ara"].format(p["ad"]))}</a></li>')
        if s["kars"]:
            ilgili.append(f'<li><a href="../karsilastirma.html#{kavramlar[dil][s["kars"]]}">{m["kars"]}</a></li>')
        g.append(f"<h2>{m['ilgili']}</h2><ul>" + "".join(ilgili) + "</ul>")
        renk = ":root{--a:%s}@media(prefers-color-scheme:dark){:root{--a:%s}}" % tuple(p["renk"])
        veri = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": s["soru"][dil], "description": duz(s["cevap"][dil]), "inLanguage": dil, "about": p["ad"], "url": f"{site}{ek}nasil/{s['ad']}.html"}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        yaz(s["ad"] + ".html", s["soru"][dil], kisalt(duz(s["cevap"][dil])), "\n".join(g), renk, f'<a href="../">{m["site"]}</a>, <a href="./">{m["liste"]}</a>', veri)
    g = [f"<h1>{m['liste']}</h1><p>{m['giris']}</p>"]
    for pid in SIRA:
        l = [x for x in sayfalar if x["program"] == pid]
        if l:
            g.append(f'<h2>{e(P[pid]["ad"])}</h2><ul>' + "".join(f'<li><a href="{x["ad"]}.html">{e(x["soru"][dil])}</a></li>' for x in l) + "</ul>")
    yaz("index.html", m["liste"] if dil == "en" else "Nasıl yapılır? ERP veritabanı soruları ve hazır SQL", m["giris"], "\n".join(g), "", f'<a href="../">{m["site"]}</a>')
