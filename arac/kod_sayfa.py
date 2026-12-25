"""En çok kullanılan kodlar sayfaları: her programda sorgu yazarken en çok gereken 20 kod listesi. docs[/en]/kod/*.html

Kodların kendisi docs/kodlar.json verisinden gelir (rehberlerin alan açıklamaları ve kod sayfaları).
Sıra elle yazılmaz: hazır raporlarda ve "Nasıl yapılır?" sorgularında geçen, karşılaştırma sayfasındaki ana tablolarda duran kodlar öne çıkar.
"""
import html
import json
import re

from nasil import SABLON, SIRA, dilde, kisalt
from sema import DOSYA

e = html.escape
SINIR, SATIR = 20, 30
M = {
    "tr": dict(liste="En çok kullanılan kodlar", giris="Fatura türü, sipariş durumu, borç ve alacak yönü gibi kodlar 18 ERP programında ne anlama geliyor? Her program için sorgu yazarken en çok gereken kodlar.",
               baslik="{} kodları: belge türü, durum ve yön", tanim="{} veritabanında en çok kullanılan {} kod alanı ve anlamları: {}.", giris2="Hazır sorgularda en çok geçen {} kod alanı, anlamlarıyla.",
               kod="Kod", anlam="Anlamı", tablo="Tablo", fazla="{} kod daha var, tablonun sayfasına bakın.", hepsi="Bütün kodlarda ara", soru="Nasıl yapılır? sorularına bak", sema="Tablo ilişki şeması", ara="{} tablolarında ara", ilgili="İlgili sayfalar",
               say="{} kod alanı", diger="English", site="ERP Tablo Rehberi", hata="Hata bildir", form="karsilik-duzeltme.yml",
               not_="Üretici firmaların resmî dokümanı değildir. Kodlar sürüme ve kuruluma göre değişebilir; bilinen bir kayıtla kontrol edin. Marka adları ilgili sahiplerine aittir."),
    "en": dict(liste="Most used codes", giris="What do codes such as invoice type, order status and debit or credit mean in 18 ERP programs? The codes you need most when you write a query, by program.",
               baslik="{} codes: document type, status and direction", tanim="The {1} most used code fields in the {0} database and their meanings: {2}.", giris2="The {} code fields that appear most in the ready queries, with their meanings.",
               kod="Code", anlam="Meaning", tablo="Table", fazla="There are {} more codes; see the table page.", hepsi="Search all codes", soru="See the How to questions", sema="Table relationship diagram", ara="Search {} tables", ilgili="Related pages",
               say="{} code fields", diger="Türkçe", site="ERP Table Guide", hata="Report an error", form="fix-match.yml",
               not_="This is not official vendor documentation. Codes can change by version and setup; check them against a known record. Product names belong to their owners."),
}


def sec(kodlar, programlar, veriler, sorular, one):
    """→ {program: [kodlar.json kayıt numaraları]}, Türkçe ve İngilizce için aynı seçim"""
    sira = {p: i for i, p in enumerate(kodlar["p"])}
    sonuc = {}
    for p in programlar:
        pid = p["id"]
        sql = [re.sub(r"--.*", "", r[2]) for r in veriler[pid].get("r", [])] + [re.sub(r"--.*", "", dilde(s["sql"], "tr")) for s in sorular if s["program"] == pid]
        sade = lambda t: re.sub(r"^L[GV]_XXX_(?:XX_)?", "", t)
        sql = [(s, s.lower()) for s in sql]
        puan = []
        for no, (pi, alan, ac, kod, tablo) in enumerate(kodlar["k"]):
            if pi != sira[pid] or len(kod) < 2:
                continue
            a = re.sub(r"[./]", "_", alan).lower()
            tt = [re.sub(r"[./]", "_", sade(t)).lower() for t in tablo]
            # Alan bir değerle karşılaştırılıyorsa ya da CASE içindeyse sorgunun koduna bakılıyordur
            kosul = re.compile(r"(?<![\w])" + re.escape(a) + r"\W{0,4}\s*(?:=|<>|in\b|not in\b|when\b|<|>)")
            n = sum(1 for _, s in sql if any(re.search(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9_])", s) for t in tt) and kosul.search(s))
            ana = sum(1 for t in tablo if t in one[pid])
            gecen = any(alan in one[pid].get(t, []) for t in tablo)
            if n or ana:
                puan.append((-(3 * min(n, 6) + 4 * gecen + min(ana, 3)), no))
        l = []
        for _, no in sorted(puan):
            k = kodlar["k"][no]
            im = {x[0] for x in k[3]}
            # Aynı alanın aynı veya daha kısa listesi ikinci kez yazılmaz
            es = next((i for i, n in enumerate(l) if kodlar["k"][n][1] == k[1] and (im <= {x[0] for x in kodlar["k"][n][3]} or im >= {x[0] for x in kodlar["k"][n][3]})), None)
            if es is None:
                l.append(no)
            elif len(im) > len(kodlar["k"][l[es]][3]):
                l[es] = no
        sonuc[pid] = l[:SINIR]
    return {p: [kodlar["k"][n] for n in l] for p, l in sonuc.items()}


def cevir(secim, kodlar):
    """Türkçe seçimin İngilizce karşılığı. İngilizce verede listesi olmayan alanda kod zaten İngilizce bir sözcükse (ERPNext) anlam boş kalır."""
    sonuc = {}
    for pi, p in enumerate(kodlar["p"]):
        l = [k for k in kodlar["k"] if k[0] == pi]
        for k in secim.get(p, []):
            ks = {x[0] for x in k[3]}
            es = max((x for x in l if x[1] == k[1] and set(x[4]) & set(k[4])), key=lambda x: len({y[0] for y in x[3]} & ks), default=None)
            if es:
                sonuc.setdefault(p, []).append(es)
            elif all(re.fullmatch(r"[A-Z][A-Za-z /&-]{2,}", x[0]) for x in k[3]):
                sonuc.setdefault(p, []).append([k[0], k[1], "", [[x[0], ""] for x in k[3]], k[4]])
    return sonuc


def uret(docs, dil, secim, programlar, one, aciklama, site, koken, dosya_adi):
    """docs[/en]/kod/*.html"""
    m, P = M[dil], {p["id"]: p for p in programlar}
    ek = "en/" if dil == "en" else ""
    hedef = docs / ek / "kod"
    hedef.mkdir(parents=True, exist_ok=True)
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'
    kodlu = lambda x: re.sub(r"`([^`]+)`", r"<code>\1</code>", e(x)).replace("**", "")

    def yaz(dosya, baslik, tanim, govde, renk, ust, veri=""):
        yol = "" if dosya == "index.html" else dosya
        oteki = f"../en/kod/{yol}" if dil == "tr" else f"../../kod/{yol}"
        d = {"DIL": dil, "BASLIK": e(baslik), "TANIM": e(tanim), "ADRES": f"{site}{ek}kod/{yol}", "ADRES_TR": f"{site}kod/{yol}", "ADRES_EN": f"{site}en/kod/{yol}", "VERI": veri, "OLDU": "",
             "RENK": renk, "UST": ust, "GOVDE": govde, "DIGER": f'<a href="{oteki}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger"]}</a>', "NOT": m["not_"], "HATA": forma}
        (hedef / dosya).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")

    for pid in SIRA:
        p, l = P[pid], secim[pid]
        kok = f'{koken}{p["depo"]}/{ek}'
        baslik = m["baslik"].format(p["ad"])
        g = [f"<h1>{e(baslik)}</h1>", f'<p class="c">{m["giris2"].format(len(l))}</p>', "<ul>"]
        # Açıklaması olmayan veya alan adını tekrarlayan kayıtlarda yalnızca alan adı yazılır
        ad = [re.sub(rf"^{re.escape(k[1])}(?::\s*|$)", "", k[2]).strip() or re.split(r"[(;:]", aciklama[pid].get((k[4][0], k[1]), ""))[0].strip(" *†‡") for k in l]
        ad = ["" if x[:1].isdigit() else x for x in ad]
        ad = [({"i": "İ", "ı": "I"}.get(x[0], x[0].upper()) if dil == "tr" else x[0].upper()) + x[1:] if x and "_" not in x.split(" ")[0] else x for x in ad]
        tab = [sorted(k[4], key=lambda t: t not in one[pid]) for k in l]
        g += [f'<li><a href="#k{i}">{kodlu(ad[i]) if ad[i] else f"<code>{e(k[1])}</code>"}</a>{f": <code>{e(k[1])}</code>" if ad[i] else ""} ({e(tab[i][0])})</li>' for i, k in enumerate(l)] + ["</ul>"]
        for i, k in enumerate(l):
            g.append(f'<h2 id="k{i}"><code>{e(k[1])}</code>{" " + kodlu(ad[i]) if ad[i] else ""}</h2>')
            g.append(f"<p>{m['tablo']}: " + ", ".join(f'<a href="{kok}tablo/{dosya_adi(t)}"><code>{e(t)}</code></a>' for t in tab[i][:4]) + "</p>")
            g.append((f'<table><thead><tr><th scope="col">{m["kod"]}</th><th scope="col">{m["anlam"]}</th></tr></thead><tbody>' + "".join(f"<tr><td><code>{e(a)}</code></td><td>{kodlu(b)}</td></tr>" for a, b in k[3][:SATIR]) + "</tbody></table>") if any(b for _, b in k[3]) else "<p>" + ", ".join(f"<code>{e(a)}</code>" for a, _ in k[3][:SATIR]) + "</p>")
            if len(k[3]) > SATIR:
                g.append(f"<p>{m['fazla'].format(len(k[3]) - SATIR)}</p>")
        g.append(f'<h2>{m["ilgili"]}</h2><ul><li><a href="../kodlar.html">{m["hepsi"]}</a></li><li><a href="../nasil/">{m["soru"]}</a></li><li><a href="../sema/{DOSYA[pid]}.html">{m["sema"]}</a></li><li><a href="{kok}">{e(m["ara"].format(p["ad"]))}</a></li></ul>')
        renk = ":root{--a:%s}@media(prefers-color-scheme:dark){:root{--a:%s}}" % tuple(p["renk"])
        tanim = m["tanim"].format(p["ad"], len(l), ", ".join(dict.fromkeys(k[1] for k in l[:7])))
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": baslik, "description": tanim, "inLanguage": dil, "about": p["ad"], "url": f"{site}{ek}kod/{DOSYA[pid]}.html"}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        yaz(DOSYA[pid] + ".html", baslik, kisalt(tanim), "\n".join(g), renk, f'<a href="../">{m["site"]}</a>, <a href="./">{m["liste"]}</a>', ld)
    g = [f"<h1>{m['liste']}</h1><p>{m['giris']}</p><ul>"] + [f'<li><a href="{DOSYA[i]}.html">{e(P[i]["ad"])}</a>: {m["say"].format(len(secim[i]))}</li>' for i in SIRA] + [f'</ul><p><a href="../kodlar.html">{m["hepsi"]}</a></p>']
    yaz("index.html", m["liste"] + (" in ERP databases" if dil == "en" else ": ERP belge türü ve durum kodları"), m["giris"], "\n".join(g), "", f'<a href="../">{m["site"]}</a>')
