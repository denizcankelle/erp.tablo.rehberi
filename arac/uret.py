"""Karşılaştırma sayfasını, arama verisini ve site haritasını üretir; adları rehberlerle denetler.

Kullanım: python arac/uret.py              rehberlerin yayımdaki verisini okur
          python arac/uret.py --yerel ..   yan klasörlerdeki depoları okur
          python arac/uret.py --denetle    dosya yazmaz, yalnızca denetler
"""
import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

from karsilastirma import BOLUMLER, PROGRAMLAR

KOK = Path(__file__).resolve().parent.parent
DOCS = KOK / "docs"
KOKEN = "https://denizcankelle.github.io/"
SITE = KOKEN + "erp.tablo.rehberi/"
e = html.escape


def veri_oku(p, yerel):
    if yerel:
        for ad in (p["depo"], p["depo"].replace(".", "-")):
            yol = Path(yerel) / ad / "docs" / "veri.json"
            if yol.exists():
                return json.loads(yol.read_text(encoding="utf-8"))
        sys.exit(f"{p['depo']} bulunamadı")
    with urllib.request.urlopen(f"{KOKEN}{p['depo']}/veri.json", timeout=60) as y:
        return json.load(y)


def alanlar(p, v):
    """{tablo: alan adları}; "X1 … X7" gibi satırlar açılır."""
    sonuc = {}
    for t in v["t"]:
        adlar = set()
        for a in t[4] if p["tur"] == "netsis" else t[3]:
            m = re.match(r"(.*?)(\d+) … .*?(\d+)$", a[0])
            adlar |= {f"{m[1]}{i}" for i in range(int(m[2]), int(m[3]) + 1)} if m else {a[0]}
        if p["tur"] == "tiger":
            adlar |= set(re.findall(r"\w+", t[6]))
        sonuc[t[0]] = adlar
    return sonuc


def dosya_adi(t):
    return re.sub(r"\W+", "_", t.strip("/")) + ".html"


def capa(s):
    s = s.lower().translate(str.maketrans("çğıöşü", "cgiosu")).replace("i̇", "i")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def govde(bilgi):
    n = sum(len(k) for _, k in BOLUMLER)
    g = ["<h1>Programlar arası tablo karşılıkları</h1>",
         f"<p>Aynı bilgi hangi programda hangi tabloda? {n} kavram için tablo adları ve önemli alanlar. Tablo adına dokununca bütün alanları açılır.</p>",
         '<form role="search" onsubmit="return false"><input id="q" type="search" placeholder="Kavram, tablo veya alan ara" aria-label="Ara" autocomplete="off" autocapitalize="off" spellcheck="false"></form>',
         '<div class="pr" role="group" aria-label="Görülecek programlar">' + "".join(
             f'<label class="{p["id"]}"><input type="checkbox" value="{p["id"]}" checked>{e(p["ad"])}</label>' for p in PROGRAMLAR) + "</div>",
         '<p id="d" role="status"></p>']
    for ad, kavramlar in BOLUMLER:
        g.append(f'<section><h2 id="{capa(ad)}">{e(ad)}</h2>')
        for kavram, es, karsilik, aciklama in kavramlar:
            g.append(f'<article id="{capa(kavram)}" data-es="{e(es)}"><h3>{e(kavram)}</h3><dl>')
            for p in PROGRAMLAR:
                satir = "".join(
                    f'<dd><a href="{KOKEN}{p["depo"]}/tablo/{dosya_adi(t)}" title="{e(bilgi[p["id"]][t])}"><code>{e(t)}</code></a> <span>{e(a)}</span></dd>'
                    for t, a in karsilik.get(p["id"], []))
                g.append(f'<div class="{p["id"]}"><dt>{e(p["ad"])}</dt>{satir or "<dd class=yok>Rehberde ayrı bir tablo yok</dd>"}</div>')
            g.append("</dl>" + (f"<p>{e(aciklama)}</p>" if aciklama else "") + "</article>")
        g.append("</section>")
    return "\n".join(g)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--yerel")
    a.add_argument("--denetle", action="store_true")
    a = a.parse_args()
    hatalar, bilgi, sayi = [], {}, {}
    alan = {}
    for p in PROGRAMLAR:
        v = veri_oku(p, a.yerel)
        alan[p["id"]] = alanlar(p, v)
        bilgi[p["id"]] = {t[0]: t[2] for t in v["t"]}
        sayi[p["id"]] = len(v["t"])
    gorulen = set()
    for ad, kavramlar in BOLUMLER:
        for kavram, _, karsilik, _ in kavramlar:
            if capa(kavram) in gorulen:
                hatalar.append(f"{kavram}: iki kez yazılmış")
            gorulen.add(capa(kavram))
            for pid, liste in karsilik.items():
                for t, f in liste:
                    if t not in alan[pid]:
                        hatalar.append(f"{kavram}: {pid} rehberinde {t} tablosu yok")
                        continue
                    hatalar += [f"{kavram}: {t} tablosunda {x} alanı yok" for x in f.split(", ") if x not in alan[pid][t]]
    if hatalar:
        print("\n".join("HATA " + h for h in hatalar))
        sys.exit(f"{len(hatalar)} sorun bulundu.")
    if a.denetle:
        print(f"{len(gorulen)} kavram rehberlerle uyumlu.")
        return
    sablon = (KOK / "arac" / "karsilastirma-sablon.html").read_text(encoding="utf-8")
    renk = "".join(f".{p['id']}{{--r:{p['renk'][0]}}}" for p in PROGRAMLAR)
    koyu = "".join(f".{p['id']}{{--r:{p['renk'][1]}}}" for p in PROGRAMLAR)
    adlar = ", ".join(p["ad"] for p in PROGRAMLAR[:-1]) + " ve " + PROGRAMLAR[-1]["ad"]
    cikti = (sablon.replace("{{RENK}}", f"{renk}@media(prefers-color-scheme:dark){{{koyu}}}")
             .replace("{{ADLAR}}", adlar).replace("{{GOVDE}}", govde(bilgi)))
    (DOCS / "karsilastirma.html").write_text(cikti, encoding="utf-8", newline="\n")
    giris = "\n".join(f'<section style="--r:{p["renk"][0]}"><h2><a href="{KOKEN}{p["depo"]}/">{e(p["ad"])}</a></h2></section>' for p in PROGRAMLAR)
    (DOCS / "index.html").write_text((KOK / "arac" / "index-sablon.html").read_text(encoding="utf-8")
                                     .replace("{{ADLAR}}", adlar).replace("{{PROGRAMLAR}}", giris), encoding="utf-8", newline="\n")
    kavram = [[k, es, {i: [t for t, _ in l] for i, l in kar.items() if l}] for _, ks in BOLUMLER for k, es, kar, _ in ks]
    (DOCS / "veri.json").write_text(json.dumps({"p": [dict(p, n=sayi[p["id"]]) for p in PROGRAMLAR], "k": kavram},
                                               ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"<url><loc>{SITE}</loc></url>\n<url><loc>{SITE}karsilastirma.html</loc></url>\n</urlset>\n", encoding="utf-8", newline="\n")
    print(f"{len(gorulen)} kavram, {len(PROGRAMLAR)} program yazıldı.")


if __name__ == "__main__":
    main()
