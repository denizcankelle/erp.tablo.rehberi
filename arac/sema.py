"""İlişki şeması sayfaları: rehberlerdeki iliski-semasi.md dosyasını telefonda okunan ağaca çevirir.

Kaynak, rehberin kendi dosyasıdır (<klasör>/iliski-semasi.md ve en/guide/relations.md). GitHub'da çizim olarak görünen
`A ||--o{ B : "alan"` satırları burada iç içe listeye dönüşür: üstte bağlanılan tablo, altında ona bağlanan tablolar.
Tablo adları her üretimde rehberin verisiyle denetlenir.
"""
import html
import json
import re

from nasil import SABLON, SIRA, kisalt

e = html.escape
KLASOR = dict(tiger="tiger", go="go", netsis="netsis", mikro="mikro", nebim="nebim", b1="b1", sap="sap", r3="r3", bc="bc", fo="fo", odoo="odoo",
              erpnext="erpnext", ebs="ebs", wolvox="wolvox", eta="eta", dolibarr="dolibarr", idempiere="idempiere", ofbiz="ofbiz")
DOSYA = dict(tiger="logo-tiger", go="logo-go", netsis="netsis", mikro="mikro", nebim="nebim-v3", b1="sap-business-one", sap="sap-s4hana", r3="sap-ecc", bc="business-central",
             fo="dynamics-365-fo", odoo="odoo", erpnext="erpnext", ebs="oracle-ebs", wolvox="akinsoft-wolvox", eta="eta", dolibarr="dolibarr", idempiere="idempiere", ofbiz="ofbiz")
SATIR = re.compile(r'^\s+("[^"]+"|\S+)\s+([|}o]{2})--([|{o]{2})\s+("[^"]+"|\S+)\s*:\s*"?([^"]*)"?\s*$')
CSS = """
.k{list-style:none;padding:0;margin:10px 0}.k .k{margin:0 0 0 14px;border-left:2px solid var(--line)}
.k li{margin:0;padding:5px 0;max-width:none;position:relative}.k .k>li{padding-left:18px}
.k .k>li:before{content:"";position:absolute;left:0;top:25px;width:14px;border-top:2px solid var(--line)}
.k .k>li:last-child:after{content:"";position:absolute;left:-2px;top:27px;bottom:0;border-left:2px solid var(--bg)}
.n{display:inline-block;max-width:100%;border:1px solid var(--line);border-radius:6px;background:var(--card);padding:6px 10px}
.k>li>.n{border-left:3px solid var(--a)}.k .k>li>.n{border-left:1px solid var(--line)}
.n a{font-weight:600;color:var(--a)}.n span,.n small{display:block;color:var(--mut);font-size:.88rem;line-height:1.4}
"""

M = {
    "tr": dict(liste="Tablo ilişki şemaları", giris="18 ERP programında tablolar birbirine hangi alanla bağlanıyor? Cari, stok, fatura, sipariş ve muhasebe tablolarının ilişki şemaları.",
               baslik="{} tablo ilişki şeması", tanim="{0} tabloları birbirine hangi alanla bağlanır? {2} tablo ve {3} bağlantı tek sayfada. Konular: {1}.",
               oku="Alttaki tablo, üstündeki tabloya kutusunda yazan alanla bağlanır. Tablo adına dokununca bütün alanları açılır.", tek="bire bir",
               yukari="Buna bağlanan tablolar yukarıda", kur="Bu programda sorgu oluştur", md="Aynı şemalar GitHub'da çizim olarak", soru="Nasıl yapılır? sorularına bak", ara="{} tablolarında ara", ilgili="İlgili sayfalar",
               say="{} tablo, {} bağlantı", diger="English", site="ERP Tablo Rehberi", hata="Hata bildir", form="karsilik-duzeltme.yml",
               not_="Üretici firmaların resmî dokümanı değildir; bağlantıları kendi veritabanınızda doğrulayın. Marka adları ilgili sahiplerine aittir."),
    "en": dict(liste="Table relationship diagrams", giris="Which field links the tables in 18 ERP programs? Relationship diagrams of the customer, item, invoice, order and accounting tables.",
               baslik="{} table relationship diagram", tanim="Which fields link the {0} tables? {2} tables and {3} links on one page. Topics: {1}.",
               oku="A table links to the one above it through the field written in its box. Tap a table name to see all its fields.", tek="one to one",
               yukari="The tables that link to it are shown above", kur="Build a query for this program", md="The same diagrams as drawings on GitHub", soru="See the How to questions", ara="Search {} tables", ilgili="Related pages",
               say="{} tables, {} links", diger="Türkçe", site="ERP Table Guide", hata="Report an error", form="fix-match.yml",
               not_="This is not official vendor documentation; check the links on your own database. Product names belong to their owners."),
}


def sade(t):
    """Şemadaki kısa ad ile rehberdeki tam adı buluşturur: CLCARD ↔ LG_XXX_CLCARD, SalesInvoice ↔ tabSales Invoice"""
    t = re.sub(r"^(?:LG_XXX_XX_|LG_XXX_|LG_|L_)", "", t)
    t = re.sub(r"^LV_(?:XXX_)?(?:XX_)?", "LV", t)
    return re.sub(r"\W", "", re.sub(r"^tab(?=[A-Z])", "", t)).lower()


def oku(metin, alan):
    """→ (giriş paragrafları, [(başlık, paragraflar, [(üst, alt, alan, bire bir mi)])], hatalar)"""
    ad = {}
    for t in alan:
        ad.setdefault(sade(t), t)
    giris, bolum, hatalar, kod = [], [], [], ""
    for l in metin.splitlines():
        if l.startswith("```"):
            kod = "" if kod else l[3:].strip() or "kod"
        elif kod == "mermaid":
            m = SATIR.match(l)
            if m:
                a, x, y, b, f = m.groups()
                a, b = a.strip('"'), b.strip('"')
                hatalar += [f"şemadaki {t} tablosu rehberde yok" for t in (a, b) if t not in alan and sade(t) not in ad]
                a, b = (t if t in alan else ad.get(sade(t), t) for t in (a, b))
                if "}" in x and "{" not in y:
                    a, b, x, y = b, a, y, x
                bolum[-1][2].append((a, b, f, "{" not in y and "}" not in y))
            elif l.strip() and l.strip() != "erDiagram":
                hatalar.append(f"okunamayan şema satırı: {l.strip()}")
        elif not kod and l.startswith("## "):
            bolum.append((l[3:].strip(), [], []))
        elif not kod and l.strip() and not l.startswith(("#", "|", "[←", "- ")):
            (bolum[-1][1] if bolum else giris).append(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", l.strip()))
    # GitHub'daki çizime ait cümleler ağaç görünümünde geçersizdir
    for a, b in (("Okun üstündeki alan", "Kutudaki alan"), ("The field on the arrow", "The field in the box")):
        giris = [x.replace(a, b) for x in giris]
    giris = [re.sub(r"\s*[^.]*(?:kısaltıldı|yazılmadı|are left out of the diagrams|prefixes are left out)\.", "", x) for x in giris]
    return giris, [b for b in bolum if b[2]], hatalar


def agac(bag, ciz, yukari):
    """Bağlantı listesi → iç içe <ul>. Bir tablonun altı yalnızca ilk geçtiği yerde açılır."""
    alt, sira = {}, []
    for a, b, f, tek in bag:
        for t in (a, b):
            if t not in sira:
                sira.append(t)
        alt.setdefault(a, []).append((b, f, tek))
    bagli = {b for a, b, _, _ in bag if a != b}
    acildi = set()

    def dal(t, f="", tek=False, yol=()):
        cocuk = alt.get(t, [])
        if t in acildi or t in yol:
            return f"<li>{ciz(t, f, tek, yukari if cocuk else '')}</li>"
        acildi.add(t)
        ic = "".join(dal(b, g, k, yol + (t,)) for b, g, k in cocuk)
        return f"<li>{ciz(t, f, tek, '')}" + (f'<ul class="k">{ic}</ul>' if ic else "") + "</li>"

    # Önce kökler; yalnızca döngüde kalan tablolar sonda kendi başına açılır
    g = "".join(dal(t) for t in sira if t not in bagli)
    g += "".join(dal(t) for t in sira if t in alt and t not in acildi)
    return f'<ul class="k">{g}</ul>'


def hazirla(programlar, alan, metin_oku):
    """metin_oku(program, yol) → metin. → {dil: {program: (giriş, bölümler)}}, hatalar"""
    veri, hatalar = {"tr": {}, "en": {}}, []
    for p in programlar:
        for dil, yol in (("tr", f"{KLASOR[p['id']]}/iliski-semasi.md"), ("en", "en/guide/relations.md")):
            giris, bolum, h = oku(metin_oku(p, yol), alan[p["id"]])
            veri[dil][p["id"]] = (giris, bolum)
            hatalar += [f"{p['depo']}/{yol}: {x}" for x in h]
        if [b[2] for b in veri["tr"][p["id"]][1]] and [len(b[2]) for b in veri["tr"][p["id"]][1]] != [len(b[2]) for b in veri["en"][p["id"]][1]]:
            hatalar.append(f"{p['depo']}: Türkçe ve İngilizce şemalar farklı")
    return veri, hatalar


def uret(docs, dil, veri, programlar, bilgi, sorular, site, koken, dosya_adi):
    """docs[/en]/sema/*.html. bilgi: {program: {tablo: açıklama}}"""
    m, P = M[dil], {p["id"]: p for p in programlar}
    ek = "en/" if dil == "en" else ""
    hedef = docs / ek / "sema"
    hedef.mkdir(parents=True, exist_ok=True)
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'
    kodlu = lambda x: re.sub(r"`([^`]+)`", r"<code>\1</code>", e(x)).replace("**", "")
    soran = {s["program"] for s in sorular}

    def yaz(dosya, baslik, tanim, govde, renk, ust, veri=""):
        yol = "" if dosya == "index.html" else dosya
        oteki = f"../en/sema/{yol}" if dil == "tr" else f"../../sema/{yol}"
        d = {"DIL": dil, "BASLIK": e(baslik), "TANIM": e(tanim), "ADRES": f"{site}{ek}sema/{yol}", "ADRES_TR": f"{site}sema/{yol}", "ADRES_EN": f"{site}en/sema/{yol}", "VERI": veri, "OLDU": "",
             "RENK": renk + CSS, "UST": ust, "GOVDE": govde, "DIGER": f'<a href="{oteki}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger"]}</a>', "NOT": m["not_"], "HATA": forma}
        (hedef / dosya).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")

    say = {}
    for pid in SIRA:
        p, (giris, bolum) = P[pid], veri[dil][pid]
        kok = f'{koken}{p["depo"]}/{ek}'

        def ciz(t, f, tek, not_):
            ac = bilgi[pid].get(t, "")
            return ('<div class="n">' + (f"<small><code>{e(f)}</code>{', ' + m['tek'] if tek else ''}</small>" if f else "")
                    + f'<a href="{kok}tablo/{dosya_adi(t)}"><code>{e(t)}</code></a>' + (f"<span>{kodlu(ac)}</span>" if ac else "") + (f"<small>{not_}</small>" if not_ else "") + "</div>")

        tablo, bag = {t for b in bolum for x in b[2] for t in x[:2]}, sum(len(b[2]) for b in bolum)
        say[pid] = (len(tablo), bag)
        baslik = m["baslik"].format(p["ad"])
        g = [f"<h1>{e(baslik)}</h1>", f'<p class="c">{m["oku"]}</p>'] + [f"<p>{kodlu(x)}</p>" for x in giris]
        if len(bolum) > 4:
            g.append("<ul>" + "".join(f'<li><a href="#b{i}">{e(b[0])}</a></li>' for i, b in enumerate(bolum, 1)) + "</ul>")
        for i, (ad, para, liste) in enumerate(bolum, 1):
            g += [f'<h2 id="b{i}">{e(ad)}</h2>'] + [f"<p>{kodlu(x)}</p>" for x in para] + [agac(liste, ciz, m["yukari"])]
        yol = "en/guide/relations.md" if dil == "en" else f"{KLASOR[pid]}/iliski-semasi.md"
        g.append(f"<h2>{m['ilgili']}</h2><ul>" + (f'<li><a href="../nasil/">{m["soru"]}</a></li>' if pid in soran else "")
                 + f'<li><a href="../sorgu.html?p={pid}">{m["kur"]}</a></li><li><a href="{kok}">{e(m["ara"].format(p["ad"]))}</a></li>'
                 + f'<li><a href="https://github.com/denizcankelle/{p["depo"]}/blob/main/{yol}">{m["md"]}</a></li></ul>')
        renk = ":root{--a:%s}@media(prefers-color-scheme:dark){:root{--a:%s}}" % tuple(p["renk"])
        konu = "; ".join(b[0] for b in bolum[:4])
        tanim = m["tanim"].format(p["ad"], konu, *say[pid])
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": baslik, "description": tanim, "inLanguage": dil, "about": p["ad"], "url": f"{site}{ek}sema/{DOSYA[pid]}.html"}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        yaz(DOSYA[pid] + ".html", baslik, kisalt(tanim), "\n".join(g), renk, f'<a href="../">{m["site"]}</a>, <a href="./">{m["liste"]}</a>', ld)
    g = [f"<h1>{m['liste']}</h1><p>{m['giris']}</p><ul>"] + [f'<li><a href="{DOSYA[i]}.html">{e(P[i]["ad"])}</a>: {m["say"].format(*say[i])}</li>' for i in SIRA] + ["</ul>"]
    yaz("index.html", m["liste"] if dil == "en" else "ERP tablo ilişki şemaları: tablolar nasıl bağlanır?", m["giris"], "\n".join(g), "", f'<a href="../">{m["site"]}</a>')
