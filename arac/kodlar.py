"""Alan açıklamalarındaki ve rehber sayfalarındaki kod listelerini toplar: docs/kodlar.json, docs/en/kodlar.json

Biçim: {"p": [program kimlikleri], "k": [[program, alan, açıklama, [[kod, anlam], ...], [tablolar]], ...]}
  Aynı alanda aynı kodları taşıyan tablolar tek kayıtta toplanır.
"""
import re

KOD = r"(?:-?\d{1,4}|[A-ZÇĞİÖŞÜ][A-Z0-9]{0,3}|'[^']{0,12}'|\d[A-Z]|[a-z_]{2,24}|to [a-z]{3,10})"
IKI = re.compile(rf"^({KOD})\s*:\s*(.+)$")
BOS = re.compile(rf"^('?(?:-?\d{{1,4}}|[A-Z][A-Z0-9]?|\d[A-Z])'?)\s+(?![=:.])(.+)$")
SON = re.compile(r"\s*[*†‡]+$")


def bol(s):
    """Parantez dışındaki ; ve , ayraçlarından böler; ; varsa yalnızca onu kullanır."""
    ay = ";" if re.search(r";\s*'?-?\w{1,24}'?\s*[: ]", s) else ","
    r, d, b = [], 0, ""
    for c in s:
        d += (c == "(") - (c == ")")
        if c == ay and d <= 0:
            r.append(b)
            b = ""
        else:
            b += c
    return [x.strip() for x in r + [b] if x.strip()]


def liste(s):
    """Bir metin parçasını kod listesine çevirir; liste değilse []"""
    s = re.sub(r"(?<=[^\s,;:(]) (?=\d{1,3}\s?: ?\S)", "; ", s) if len(re.findall(r"(?:^|[^,;:(] )\d{1,3}\s?: ?\S", s)) > 1 else s
    p, k, bicim = bol(s), [], None
    for x in p:
        m = IKI.match(x)
        b = "i" if m else "b"
        m = m or BOS.match(x)
        if m and bicim in (None, b):
            bicim = b
            k.append([m[1].strip("'"), m[2].strip()])
        elif k:
            k[-1][1] += ", " + x
        else:
            return []
    if k:
        k[-1][1] = re.sub(r"\s+(?:gibi|for example|etc\.?)$", "", k[-1][1])
    if len(k) < 2 or len({x[0] for x in k}) < len(k) or any(len(x[1]) > 90 for x in k):
        return []
    return k


def ayir(aciklama):
    """Açıklama → (kısa ad, kodlar)"""
    a = SON.sub("", aciklama or "")
    m = re.match(r"(.*?) \((`[^`]+` \w.*)\)$", a)   # Belge durumu (`AP` onaylandı, `CL` kapandı)
    if m:
        k = [list(x) for x in re.findall(r"`([^`]+)` ((?:(?!, `).)+)", m[2])]
        k[-1:] = [[k[-1][0], re.sub(r" (?:ve|and) \d+ (?:kod daha|more(?: codes)?)$", "", k[-1][1])]]
        if len(k) > 1:
            return m[1], k
    # En dıştaki parantezler
    bas = []
    for i, c in enumerate(a):
        if c == "(":
            bas.append(i)
        elif c == ")" and bas:
            j = bas.pop()
            if not bas:
                k = liste(a[j + 1:i])
                if k:
                    return (a[:j].rstrip(" :") or a), k
    m = re.match(r"^([^:;(]{3,80}?)[:;]\s+(.+)$", a)
    if m:
        k = liste(m[2].rstrip("."))
        if k:
            return m[1], k
    k = liste(a.rstrip("."))
    return ("", k) if len(k) > 1 else (a, [])


TABLO_BAS = re.compile(r"^#{2,4} (.+)$")


def sayfadan(metin, alan):
    """Kod tablolarını okur: başlıkta veya altındaki satırda `TABLO.ALAN` geçen | Kod | Anlamı | tabloları."""
    sonuc, hedef, satirlar = [], [], []
    ad = ""
    def bitir():
        nonlocal satirlar
        if satirlar and hedef:
            k = []
            for h in satirlar:
                for i in range(0, len(h) - 1, 2):
                    if h[i] and h[i + 1]:
                        k.append([h[i].strip("`"), re.sub(r"`|\s*\*$|\[([^\]]+)\]\([^)]*\)", r"\1", h[i + 1]).strip()])
            c = []
            for a, b in k:
                y, z = re.split(r", | / |/", a.replace("`", "")), b.split(" / ")
                # "101 / 102 | mal girişi / iptali"
                c += [[y[0].strip(), z[0]], [y[1].strip(), z[0] + ", " + z[1]]] if len(y) == len(z) == 2 else [[x.strip(), b] for x in y]
            k = c
            say = len(k)
            k = [x for x in k if re.fullmatch(r"-?[\w ]{1,24}", x[0]) and len(x[0].split()) < 2]
            if len(k) < say * 0.7:
                k = []
            k.sort(key=lambda x: (not x[0].lstrip('-').isdigit(), int(x[0]) if x[0].lstrip('-').isdigit() else 0, x[0]))
            if len(k) > 1:
                sonuc.append((list(hedef), ad, k))
        satirlar = []
    tek, baglam = {}, []
    for t, fs in alan.items():
        for f in fs:
            tek.setdefault(f, []).append(t)
    def coz(x):
        t, _, f = x.partition(".")
        if f:
            tam = [y for y in alan if y == t or y.endswith("_" + t) or re.sub(r"^(LG_XXX_XX_|LG_XXX_)", "", y) == t]
            tam.sort(key=lambda y: y != t)
            return [(y, f) for y in tam[:1] if f in alan[y]]
        if len(tek.get(x, [])) == 1:
            return [(tek[x][0], x)]
        bag = [t for t in tek.get(x, []) if re.sub(r"^(LG_XXX_XX_|LG_XXX_)", "", t) in baglam]
        return [(t, x) for t in (bag[:1] or ([] if any(t.startswith("LG_") for t in alan) else tek.get(x, [])))]
    tablo = False
    for l in metin.splitlines():
        m = TABLO_BAS.match(l)
        if m:
            bitir(); tablo = False
            ad = re.sub(r"\s*\(?`.*", "", m[1]).strip(" :†*") or m[1].replace("`", "")
            baglam = re.findall(r"`([A-Z_]+)`", l)
            hedef = [y for x in re.findall(r"`([\w.]+)`", l) for y in coz(x)]
        elif l.startswith("|"):
            h = [x.strip() for x in l.strip().strip("|").split("|")]
            if re.match(r"^:?-{2,}", h[0]):
                continue
            if re.fullmatch(r"(Kod|Numara|Code|Number)", h[0]) and len(h) % 2 == 0:
                tablo = True
                continue
            if re.fullmatch(r"`\w+`", h[0]) and len(h) == 2 and not tablo:   # | `CURRSTAT` | Durum |
                y = [f for f in coz(h[0].strip("`"))]
                if y and h[1] in ("Durum", "Status"):
                    hedef, tablo = y, True
                continue
            if tablo:
                satirlar.append(h)
        else:
            if l.strip():
                bitir()
                tablo = False
                y = [z for x in re.findall(r"`([\w.]+)`", l) for z in coz(x)]
                if re.match(r"^`[\w.]+`", l) and y:
                    hedef = y
    bitir()
    return sonuc


SAYFA = {k: (f"{k2}/tablolar.md", "en/guide/tables.md") for k, k2 in dict(tiger="tiger", go="go", mikro="mikro", nebim="nebim", sap="sap", r3="r3", b1="b1", bc="bc", odoo="odoo", erpnext="erpnext", fo="fo", ebs="ebs", wolvox="wolvox", eta="eta", dolibarr="dolibarr", idempiere="idempiere", ofbiz="ofbiz").items()}
SAYFA["netsis"] = ("netsis/kod-listeleri.md", "en/guide/code-lists.md")


def topla(dil, programlar, veri, metin, alan, one):
    """veri: {program: (Türkçe veri, dildeki veri)}, metin: {program: sayfa metni}"""
    kume = {}
    def ekle(p, t, f, ac, k, one=False):
        a = (p, f, tuple(map(tuple, k)))
        x = kume.setdefault(a, [p, f, ac, k, []])
        if t not in x[4]:
            x[4].append(t)
        if one:
            x[2] = ac
    for n, p in enumerate(programlar):
        i, j = (4, 5) if p["tur"] == "netsis" else (3, 3)
        var = set()
        alanad = {(t[0], a[0]): ayir(a[j])[0].split(" (")[0] for t in veri[p["id"]][1]["t"] for a in t[i]}
        for hedefler, ad, k in sayfadan(metin.get(p["id"]) or "", alan[p["id"]]):
            for t, f in hedefler:
                var.add((t, f))
                ekle(n, t, f, alanad.get((t, f)) or ad, k, True)
        tr, v = veri[p["id"]]
        for t0, t in zip(tr["t"], v["t"]):
            for a0, a in zip(t0[i], t[i]):
                ac, k = ayir(a[j])
                if k and (t[0], a[0]) not in var and [x[0] for x in k] == [x[0] for x in ayir(a0[j])[1]]:
                    ekle(n, t[0], a[0], ac, k)
    for x in kume.values():   # bilinen tablolar önce
        x[4].sort(key=lambda t: t not in one[programlar[x[0]]["id"]])
    return {"p": [p["id"] for p in programlar], "k": list(kume.values())}
