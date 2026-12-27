"""Karşılaştırma sayfasını, arama verisini ve site haritasını üretir; adları rehberlerle denetler.

Kullanım: python arac/uret.py              rehberlerin yayımdaki verisini okur
          python arac/uret.py --yerel ..   yan klasörlerdeki depoları okur
          python arac/uret.py --denetle    dosya yazmaz, yalnızca denetler
          python arac/uret.py --ingilizce  İngilizce sayfaları da (docs/en) üretir
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import araclar as arac_sayfa
import gecis
import iliski
import ingilizce as en
import kod_sayfa
import kodlar
import hata
import nasil
import sema
from karsilastirma import BOLUMLER, PROGRAMLAR

KOK = Path(__file__).resolve().parent.parent
DOCS = KOK / "docs"
KOKEN = "https://denizcankelle.github.io/"
SITE = KOKEN + "erp.tablo.rehberi/"
e = html.escape


def indir(url, timeout=60):
    """GitHub ara sıra 503 veriyor; birkaç kez yeniden dener."""
    for bekle in (3, 10, 30, 60, 90, 0):
        try:
            return urllib.request.urlopen(url, timeout=timeout)
        except urllib.error.HTTPError as h:
            if h.code < 500 and h.code != 429 or not bekle:
                raise
        except urllib.error.URLError:
            if not bekle:
                raise
        time.sleep(bekle)


def veri_oku(p, yerel, ek=""):
    if yerel:
        for ad in (p["depo"], p["depo"].replace(".", "-")):
            yol = Path(yerel) / ad / "docs" / ek / "veri.json"
            if yol.exists():
                return json.loads(yol.read_text(encoding="utf-8"))
        sys.exit(f"{p['depo']} bulunamadı")
    with indir(f"{KOKEN}{p['depo']}/{ek}veri.json", timeout=60) as y:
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


TR = dict(baslik="Programlar arası tablo karşılıkları", giris="Aynı bilgi hangi programda hangi tabloda? {} kavram için tablo adları ve önemli alanlar. Tablo adına dokununca bütün alanları açılır.",
          ara="Kavram, tablo veya alan ara", etiket="Ara", grup="Görülecek programlar", yok="Rehberde ayrı bir tablo yok")


def programlar(dil):
    return [p for p in PROGRAMLAR if dil != "en" or p.get("en", True)]


def govde(bilgi, dil):
    P = programlar(dil)
    m = en.GOVDE if dil == "en" else TR
    n = sum(len(k) for _, k in BOLUMLER)
    g = [f"<h1>{m['baslik']}</h1>", f"<p>{m['giris'].format(n)}</p>",
         f'<form role="search" onsubmit="return false"><input id="q" type="search" placeholder="{m["ara"]}" aria-label="{m["etiket"]}" autocomplete="off" autocapitalize="off" spellcheck="false"></form>',
         f'<div class="pr" role="group" aria-label="{m["grup"]}">' + "".join(
             f'<label class="{p["id"]}"><input type="checkbox" value="{p["id"]}" checked>{e(p["ad"])}</label>' for p in P) + "</div>",
         '<p id="d" role="status"></p>']
    for ad, kavramlar in BOLUMLER:
        ad = en.BOLUM[ad] if dil == "en" else ad
        g.append(f'<section><h2 id="{capa(ad)}">{e(ad)}</h2>')
        for kavram, es, karsilik, aciklama in kavramlar:
            if dil == "en":
                kavram, es, aciklama = en.KAVRAM[kavram]
            g.append(f'<article id="{capa(kavram)}" data-es="{e(es)}"><h3>{e(kavram)}</h3><dl>')
            for p in P:
                baslik = bilgi[p["id"]]
                satir = "".join(
                    f'<dd><a href="{KOKEN}{p["depo"]}/{"en/" if dil == "en" else ""}tablo/{dosya_adi(t)}"' + (f' title="{e(baslik[t])}"' if t in baslik else "")
                    + f"><code>{e(t)}</code></a> <span>{e(a)}</span></dd>" for t, a in karsilik.get(p["id"], []))
                g.append(f'<div class="{p["id"]}"><dt>{e(p["ad"])}</dt>{satir or f"<dd class=yok>{m['yok']}</dd>"}</div>')
            g.append("</dl>" + (f"<p>{e(aciklama)}</p>" if aciklama else "") + "</article>")
        g.append("</section>")
    return "\n".join(g)


def yaz(dil, bilgi, sayi):
    P = programlar(dil)
    hedef = DOCS / "en" if dil == "en" else DOCS
    hedef.mkdir(exist_ok=True)
    son = " and " if dil == "en" else " ve "
    adlar = e(", ".join(p["ad"] for p in P[:-1]) + son + P[-1]["ad"])
    renk = "".join(f".{p['id']}{{--r:{p['renk'][0]}}}" for p in P)
    koyu = "".join(f".{p['id']}{{--r:{p['renk'][1]}}}" for p in P)
    ek = "en/" if dil == "en" else ""
    giris = "\n".join(f'<section style="--r:{p["renk"][0]}"><h2><a href="{KOKEN}{p["depo"]}/{ek}">{e(p["ad"])}</a></h2></section>' for p in P)
    for sablon, dosya in (("index-sablon.html", "index.html"), ("karsilastirma-sablon.html", "karsilastirma.html")):
        s = (KOK / "arac" / sablon).read_text(encoding="utf-8")
        if dil == "en":
            for a, b in en.SABLON:
                s = s.replace(a, b)
            s = re.sub(r"const ES=\[\[.*?\]\];", lambda _: "const ES=" + en.ES + ";", s)
        yol = "" if dosya == "index.html" else dosya
        dilbag = "".join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{"en/" if x == "en" else ""}{yol}">\n' for x in ("tr", "en"))
        diger = f'<p><a href="../{yol}" hreflang="tr" lang="tr">Türkçe</a></p>' if dil == "en" else f'<p><a href="en/{yol}" hreflang="en" lang="en">English</a></p>'
        s = (s.replace('<link rel="icon"', dilbag + '<link rel="icon"', 1).replace("<footer>\n", "<footer>\n" + diger + "\n", 1)
             .replace("{{RENK}}", f"{renk}@media(prefers-color-scheme:dark){{{koyu}}}").replace("{{ADLAR}}", adlar)
             .replace("{{PROGRAMLAR}}", giris).replace("{{GOVDE}}", govde(bilgi, dil) if "karsi" in dosya else ""))
        (hedef / dosya).write_text(s, encoding="utf-8", newline="\n")
    kavram = []
    for _, ks in BOLUMLER:
        for k, es, kar, _ in ks:
            if dil == "en":
                k, es, _ = en.KAVRAM[k]
            kavram.append([k, es, {i: [t for t, _ in l] for i, l in kar.items() if l and any(p["id"] == i for p in P)}])
    (hedef / "veri.json").write_text(json.dumps({"p": [dict(p, n=sayi[p["id"]]) for p in P], "k": kavram}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")


def sayfa_metni(p, yol, yerel):
    if yerel:
        for ad in (p["depo"], p["depo"].replace(".", "-")):
            if (Path(yerel) / ad / yol).exists():
                return (Path(yerel) / ad / yol).read_text(encoding="utf-8")
    with indir(f"https://raw.githubusercontent.com/denizcankelle/{p['depo']}/main/{yol}", timeout=60) as y:
        return y.read().decode("utf-8")


def araclar(veriler, ing, alan, yerel):
    """Sorgu oluşturucunun ve kod aramasının verisi: docs/iliski/*.json, docs[/en]/kodlar.json"""
    yaz_ = lambda yol, v: (yol.parent.mkdir(parents=True, exist_ok=True), yol.write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n"))
    one = {p["id"]: {} for p in PROGRAMLAR}   # karşılaştırma ve soru sayfalarında geçen alanlar
    for _, ks in BOLUMLER:
        for _, _, kar, _ in ks:
            for pid, l in kar.items():
                for t, f in l:
                    x = one[pid].setdefault(t, [])
                    x += [y for y in f.split(", ") if y not in x]
    ana = {k: {t: list(f) for t, f in v.items()} for k, v in one.items()}
    for p in PROGRAMLAR:
        i, _ = iliski.cikar(p["id"], veriler[p["id"]], alan[p["id"]])
        if p["id"] == "bc":   # koşuldaki seçenek adı (Item) → veritabanındaki sayı (2)
            sec = {(t[0], f[0]): {a.lower(): int(k) for k, a in kodlar.ayir(f[3])[1] if k.isdigit()} for t in ing["bc"]["t"] for f in t[3]}
            for s, h, _, sabit in i:
                for x in sabit:
                    k = sec.get((s if x[0] == 0 else h, x[1]), {})
                    if isinstance(x[3], str) and k:
                        x[3] = k.get(x[3].lower() or "blank", 0 if x[3] == "" else x[3])
                    if isinstance(x[3], str):
                        x[3] = {"true": 1, "false": 0}.get(x[3], int(x[3]) if x[3].isdigit() else x[3])
                sabit[:] = [x for x in sabit if not (isinstance(x[3], str) and re.search(r"[&<>|]|\.\.", x[3]))]
        yaz_(DOCS / "iliski" / f"{p['id']}.json", iliski.json_veri(i, one[p["id"]]))
    for dil, n in (("tr", 0), ("en", 1)):
        metin = {p["id"]: sayfa_metni(p, kodlar.SAYFA[p["id"]][n], yerel) for p in PROGRAMLAR if p["id"] in kodlar.SAYFA}
        yaz_(DOCS / ("en" if n else "") / "kodlar.json", kodlar.topla(dil, PROGRAMLAR, {k: (v, ing[k] if n else v) for k, v in veriler.items()}, metin, alan, one))
    return ana


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--yerel")
    a.add_argument("--denetle", action="store_true")
    a.add_argument("--ingilizce", action="store_true")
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
            if kavram not in en.KAVRAM:
                hatalar.append(f"{kavram}: arac/ingilizce.py içinde İngilizcesi yok")
            for pid, liste in karsilik.items():
                for t, f in liste:
                    if t not in alan[pid]:
                        hatalar.append(f"{kavram}: {pid} rehberinde {t} tablosu yok")
                        continue
                    hatalar += [f"{kavram}: {t} tablosunda {x} alanı yok" for x in f.split(", ") if x not in alan[pid][t]]
    sayfalar, h = gecis.hazirla(alan)
    hatalar += h
    sorular, h = nasil.hazirla(alan)
    hatalar += h + [f"{s['ad']}: {s['kars']} kavramı yok" for s in sorular if s["kars"] and s["kars"] not in en.KAVRAM]
    mesajlar, h = hata.hazirla(PROGRAMLAR, sorular)
    hatalar += h
    semalar, h = sema.hazirla(PROGRAMLAR, alan, lambda p, yol: sayfa_metni(p, yol, a.yerel))
    hatalar += h
    if hatalar:
        print("\n".join("HATA " + h for h in hatalar))
        sys.exit(f"{len(hatalar)} sorun bulundu.")
    if a.denetle:
        print(f"{len(gorulen)} kavram, {len(sayfalar)} geçiş sayfası ({sum(s['say'] for s in sayfalar)} eşleşme) ve {len(sorular)} soru rehberlerle uyumlu, {len(mesajlar)} hata sayfası ve {len(semalar['tr'])} ilişki şeması tamam.")
        return
    veriler = {p["id"]: veri_oku(p, a.yerel) for p in PROGRAMLAR}
    ing = {p["id"]: veri_oku(p, a.yerel, "en/") for p in PROGRAMLAR}
    ana = araclar(veriler, ing, alan, a.yerel)
    yaz("tr", bilgi, sayi)
    if a.ingilizce or (DOCS / "en").exists():
        yaz("en", {p["id"]: {} for p in PROGRAMLAR}, sayi)
    for dil in ("tr", "en"):
        gecis.uret(DOCS, dil, sayfalar, PROGRAMLAR, bilgi, SITE, KOKEN, dosya_adi, capa)
        arac_sayfa.uret(DOCS, dil, programlar(dil), sayi, SITE, KOKEN)
        aciklama = {}
        for p in PROGRAMLAR:
            if any(s["program"] == p["id"] for s in sorular):
                v = veri_oku(p, a.yerel, "en/" if dil == "en" else "")
                aciklama[p["id"]] = {t[0]: (t[2], {x[0]: x[5 if p["tur"] == "netsis" else 3] for x in (t[4] if p["tur"] == "netsis" else t[3])}) for t in v["t"]}
        nasil.uret(DOCS, dil, sorular, PROGRAMLAR, aciklama, SITE, KOKEN, dosya_adi, {"tr": {k: capa(k) for k in en.KAVRAM}, "en": {k: capa(x[0]) for k, x in en.KAVRAM.items()}})
        sema.uret(DOCS, dil, semalar, PROGRAMLAR, {i: {t[0]: t[2] for t in (ing if dil == "en" else veriler)[i]["t"]} for i in veriler}, sorular, SITE, KOKEN, dosya_adi)
        if dil == "tr":
            secim = kod_sayfa.sec(json.loads((DOCS / "kodlar.json").read_text(encoding="utf-8")), PROGRAMLAR, veriler, sorular, ana)
        else:
            secim = kod_sayfa.cevir(secim, json.loads((DOCS / "en" / "kodlar.json").read_text(encoding="utf-8")))
        kaynak = veriler if dil == "tr" else ing
        alan_ad = {p["id"]: {(t[0], x[0]): x[5 if p["tur"] == "netsis" else 3] for t in kaynak[p["id"]]["t"] for x in (t[4] if p["tur"] == "netsis" else t[3])} for p in PROGRAMLAR}
        kod_sayfa.uret(DOCS, dil, secim, PROGRAMLAR, ana, alan_ad, SITE, KOKEN, dosya_adi)
        hata.uret(DOCS, dil, mesajlar, sorular, PROGRAMLAR, SITE, KOKEN)
    adres = ["", "karsilastirma.html", "sorgu.html", "kodlar.html", "indir.html"] + (["en/", "en/karsilastirma.html", "en/sorgu.html", "en/kodlar.html", "en/indir.html"] if (DOCS / "en").exists() else [])
    adres += [f"{x}gecis/{y}" for x in ("", "en/") for y in [""] + [s["ad"] + ".html" for s in sayfalar]]
    adres += [f"{x}nasil/{y}" for x in ("", "en/") for y in [""] + [s["ad"] + ".html" for s in sorular]]
    adres += [f"{x}sema/{y}" for x in ("", "en/") for y in [""] + [sema.DOSYA[p["id"]] + ".html" for p in PROGRAMLAR]]
    adres += [f"{x}kod/{y}" for x in ("", "en/") for y in [""] + [sema.DOSYA[p["id"]] + ".html" for p in PROGRAMLAR]]
    adres += [f"{x}hata/{y}" for x in ("", "en/") for y in [""] + [s["ad"] + ".html" for s in mesajlar]]
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE}{x}</loc></url>\n" for x in adres) + "</urlset>\n", encoding="utf-8", newline="\n")
    print(f"{len(gorulen)} kavram, {len(PROGRAMLAR)} program, {len(sayfalar)} geçiş sayfası, {len(sorular)} soru, {len(mesajlar)} hata sayfası, {len(PROGRAMLAR)} ilişki şeması ve kod sayfası yazıldı.")


if __name__ == "__main__":
    main()
