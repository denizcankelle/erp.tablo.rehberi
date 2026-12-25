"""Hata mesajı sayfaları: ERP veritabanında sık görülen SQL hatalarının nedeni ve çözümü.

Kaynak: arac/hata/<ad>.txt
  @program       ilgili program kimlikleri, boşlukla
  @no            hata numarası; yoksa -
  @mesaj         hatanın ekranda görünen metni
  @soru, @cevap  Türkçe | İngilizce
  @neden, @coz   birden çok olabilir; @coz sırayla yapılır
  @kod           başlık | title, ardından "KOD ; anlam | meaning" satırları
  @sql           başlık | title, ardından bir sonraki @ satırına kadar sorgu; {{türkçe|english}}
  @not, @bak     not ve ilgili "Nasıl yapılır?" sayfaları (virgülle)
"""
import html
import json
import re
from pathlib import Path

from gecis import ikili
from nasil import SABLON, dilde, kisalt

e = html.escape
KLASOR = Path(__file__).resolve().parent / "hata"
SIRA = """invalid-object-name invalid-column-name ambiguous-column-name group-by-hatasi varchar-numeric-donusumu varchar-datetime-donusumu
collation-conflict subquery-returned-more-than-1-value divide-by-zero join-toplam-katlaniyor turkce-karakter-sorunu login-failed-for-user cannot-open-database
network-related-error select-permission-denied sorgu-zaman-asimi deadlock-1205 ora-00942 hana-invalid-table-name relation-does-not-exist mysql-1146-table-doesnt-exist""".split()
GRUP = [({"tr": "Sorgu hataları", "en": "Query errors"}, 0, 9), ({"tr": "Yanlış veya bozuk görünen sonuçlar", "en": "Wrong or broken results"}, 9, 11),
        ({"tr": "Bağlantı ve yetki", "en": "Connection and permission"}, 11, 15), ({"tr": "Yavaşlık ve kilitlenme", "en": "Slow queries and locks"}, 15, 17),
        ({"tr": "Oracle, SAP HANA, PostgreSQL ve MariaDB", "en": "Oracle, SAP HANA, PostgreSQL and MariaDB"}, 17, 21)]
M = {
    "tr": dict(liste="SQL hata mesajları", baslik="ERP veritabanında SQL hata mesajları ve çözümleri", giris="ERP veritabanından rapor alırken sık görülen hatalar: ne anlama geldiği, nedeni ve çözümü.", neden="Neden olur?", coz="Nasıl çözülür?",
               dikkat="Dikkat edilecekler", ilgili="İlgili sayfalar", nasil="Nasıl yapılır?", tablo="{} tablolarında ara", kopya="Kopyala", oldu="Kopyalandı", kodlar=("Kod", "Anlamı"), form="karsilik-duzeltme.yml", hata="Hata bildir", diger="English", site="ERP Tablo Rehberi",
               not_="Üretici firmaların resmî dokümanı değildir. Yetki ve sunucu ayarlarını yalnızca veritabanı yöneticisi değiştirmelidir. Marka adları ilgili sahiplerine aittir."),
    "en": dict(liste="SQL error messages", baslik="SQL error messages in ERP databases and how to fix them", giris="Errors you often see when reporting from an ERP database: what they mean, why they happen and how to fix them.", neden="Why does it happen?", coz="How to fix it",
               dikkat="Things to watch", ilgili="Related pages", nasil="How to", tablo="Search {} tables", kopya="Copy", oldu="Copied", kodlar=("Code", "Meaning"), form="fix-match.yml", hata="Report an error", diger="Türkçe", site="ERP Table Guide",
               not_="This is not official vendor documentation. Only the database administrator should change permissions and server settings. Product names belong to their owners."),
}


def oku(yol):
    s = dict(ad=yol.stem, neden=[], coz=[], not_=[], kod=[], sql=[], bak=[])
    acik = None
    for l in yol.read_text(encoding="utf-8").splitlines():
        if l.startswith("@") and re.match(r"@(program|no|mesaj|soru|cevap|neden|coz|kod|sql|not|bak)\b", l):
            k, _, v = l[1:].partition(" ")
            acik = k
            if k in ("neden", "coz"):
                s[k].append(ikili(v))
            elif k == "not":
                s["not_"].append(ikili(v))
            elif k in ("kod", "sql"):
                s[k].append((ikili(v), []))
            elif k in ("soru", "cevap"):
                s[k] = ikili(v)
            elif k == "program":
                s[k] = v.split()
            elif k == "bak":
                s[k] = v.split(", ")
            else:
                s[k] = v
        elif acik == "kod" and l.strip():
            k, _, a = l.partition(" ; ")
            s["kod"][-1][1].append((k.strip(), ikili(a)))
        elif acik == "sql":
            s["sql"][-1][1].append(l)
    return s


def hazirla(programlar, sorular):
    P, N = {p["id"] for p in programlar}, {s["ad"] for s in sorular}
    sayfalar = {y.stem: oku(y) for y in KLASOR.glob("*.txt")}
    hatalar = [f"hata/{x}: sıralamada var, dosyası yok" for x in SIRA if x not in sayfalar] + [f"hata/{x}: arac/hata.py sıralamasında yok" for x in sayfalar if x not in SIRA]
    for s in sayfalar.values():
        hatalar += [f"hata/{s['ad']}: {k} eksik" for k in ("program", "no", "mesaj", "soru", "cevap", "neden", "coz") if not s.get(k)]
        hatalar += [f"hata/{s['ad']}: {p} programı yok" for p in s["program"] if p not in P] + [f"hata/{s['ad']}: nasil/{b} yok" for b in s["bak"] if b not in N]
        metin = [s["soru"], s["cevap"], *s["neden"], *s["coz"], *s["not_"]] + [x[0] for x in s["kod"] + s["sql"]]
        hatalar += [f"hata/{s['ad']}: İngilizcesi eksik: {m['tr'][:40]}" for m in metin if not m["tr"] or not m["en"]]
    return [sayfalar[x] for x in SIRA if x in sayfalar], hatalar


def uret(docs, dil, sayfalar, sorular, programlar, site, koken):
    m, P, N = M[dil], {p["id"]: p for p in programlar}, {s["ad"]: s for s in sorular}
    ek = "en/" if dil == "en" else ""
    hedef = docs / ek / "hata"
    hedef.mkdir(parents=True, exist_ok=True)
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'
    kodlu = lambda x: re.sub(r"`([^`]+)`", r"<code>\1</code>", e(x))
    duz = lambda x: x.replace("`", "")
    liste = lambda l, t="ul": f"<{t}>" + "".join(f"<li>{x}</li>" for x in l) + f"</{t}>"

    def yaz(dosya, baslik, tanim, govde, ust, veri=""):
        yol = "" if dosya == "index.html" else dosya
        oteki = f"../en/hata/{yol}" if dil == "tr" else f"../../hata/{yol}"
        o = "en" if dil == "tr" else "tr"
        d = {"DIL": dil, "BASLIK": e(baslik), "TANIM": e(tanim), "ADRES": f"{site}{ek}hata/{yol}", "ADRES_TR": f"{site}hata/{yol}", "ADRES_EN": f"{site}en/hata/{yol}", "VERI": veri, "OLDU": m["oldu"],
             "RENK": "", "UST": ust, "GOVDE": govde, "DIGER": f'<a href="{oteki}" hreflang="{o}" lang="{o}">{m["diger"]}</a>', "NOT": m["not_"], "HATA": forma}
        (hedef / dosya).write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")

    for s in sayfalar:
        g = [f"<h1>{e(s['soru'][dil])}</h1>", f'<p class="m" translate="no">{e(s["mesaj"])}</p>', f'<p class="c">{kodlu(s["cevap"][dil])}</p>',
             f"<h2>{m['neden']}</h2>", liste(kodlu(x[dil]) for x in s["neden"]), f"<h2>{m['coz']}</h2>", liste((kodlu(x[dil]) for x in s["coz"]), "ol")]
        for bas, satir in s["kod"]:
            g.append(f"<h2>{kodlu(bas[dil])}</h2><table><thead><tr>" + "".join(f'<th scope="col">{b}</th>' for b in m["kodlar"]) + "</tr></thead><tbody>" + "".join(f"<tr><td><code>{e(k)}</code></td><td>{kodlu(a[dil])}</td></tr>" for k, a in satir) + "</tbody></table>")
        for bas, satir in s["sql"]:
            sql = dilde("\n".join(satir).strip(), dil)
            g.append(f'<h2>{kodlu(bas[dil])}</h2><div class="s"><button type="button">{m["kopya"]}</button><pre tabindex="0"><code>{e(sql)}</code></pre></div>')
        g.append(f"<h2>{m['dikkat']}</h2>" + liste(kodlu(x[dil]) for x in s["not_"]))
        ilgili = [f'<a href="../nasil/{b}.html">{e(N[b]["soru"][dil])}</a>' for b in s["bak"]]
        ilgili += [f'<a href="{koken}{P[p]["depo"]}/{ek}">{e(m["tablo"].format(P[p]["ad"]))}</a>' for p in s["program"][:4]]
        g.append(f"<h2>{m['ilgili']}</h2>" + liste(ilgili))
        veri = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": s["soru"][dil], "description": duz(s["cevap"][dil]), "inLanguage": dil, "url": f"{site}{ek}hata/{s['ad']}.html"}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        yaz(s["ad"] + ".html", s["soru"][dil], kisalt(duz(s["cevap"][dil])), "\n".join(g), f'<a href="../">{m["site"]}</a>, <a href="./">{m["liste"]}</a>', veri)
    g = [f"<h1>{m['liste']}</h1><p>{m['giris']}</p>"]
    for ad, a, b in GRUP:
        g.append(f"<h2>{ad[dil]}</h2>" + liste(f'<a href="{s["ad"]}.html">{e(s["soru"][dil])}</a>' + ("" if s["no"] == "-" else f' <code>{e(s["no"])}</code>') for s in sayfalar[a:b]))
    yaz("index.html", m["baslik"], m["giris"], "\n".join(g), f'<a href="../">{m["site"]}</a>, <a href="../nasil/">{m["nasil"]}</a>')
