"""Rehberlerdeki ilişki satırlarını tek biçime çevirir: docs/iliski/<program>.json

Biçim: {"o": {tablo: [öne çıkan alanlar]}, "t": [tablo adları], "i": [[kaynak, hedef, [[kaynak alanı, hedef alanı], ...], [[taraf, alan, işlem, değer], ...]], ...]}
  kaynak ve hedef "t" içindeki sıra numarasıdır; taraf 0 kaynak, 1 hedef tablodur; işlem = , <> veya IN'dir.
  Kaynak satır çoktur, hedef tektir (fatura satırı → malzeme). Koşulu makineyle okunamayan ilişkiler alınmaz.
"""
import re

SAYI = r"-?\d+(?:\.\d+)?"

# Netsis rehberinde ilişki listesi yoktur; ad kuralı ve şemadaki bağlantılar kullanılır.
NETSIS_KART = {
    "TBLSTSABIT": ("STOK_KODU", "STOK_KODU STOKKODU MAMUL_KODU HAM_KODU"), "TBLCASABIT": ("CARI_KOD", "CARI_KOD CARI_KODU CARIKOD CARIKODU"),
    "TBLSTOKDP": ("DEPO_KODU", "DEPO_KODU"), "TBLCARIPLASIYER": ("PLASIYER_KODU", "PLASIYER_KODU PLA_KODU"), "TBLPROJE": ("PROJE_KODU", "PROJE_KODU PROJEKODU"),
    "TBLKASAMAS": ("KSMAS_KOD", "KSMAS_KOD"), "TBLBNKHESSABIT": ("NETHESKODU", "NETHESKODU"), "TBLBNKSABIT": ("NETBANKAKODU", "NETBANKAKODU"),
    "TBLISEMRI": ("ISEMRINO", "ISEMRINO"), "TBLCAODEMAS": ("ODEKOD", "ODEKOD"), "TBLESNYAPMAS": ("YAPKOD", "YAPKOD"), "TBLMUPLAN": ("HESAP_KODU", "HES_KOD HESAP_KODU"),
}
NETSIS_EK = [
    ("TBLSTHAR", "TBLFATUIRS", [["FISNO", "FATIRS_NO"], ["STHAR_FTIRSIP", "FTIRSIP"], ["SUBE_KODU", "SUBE_KODU"]]),
    ("TBLSIPATRA", "TBLSIPAMAS", [["FISNO", "FATIRS_NO"], ["STHAR_FTIRSIP", "FTIRSIP"], ["SUBE_KODU", "SUBE_KODU"]]),
    ("TBLFATUEK", "TBLFATUIRS", [["FATIRSNO", "FATIRS_NO"], ["FKOD", "FTIRSIP"], ["CKOD", "CARI_KODU"]]),
    ("TBLMUHFIS", "TBLMUHMAS", [["FISNO", "MAS_FISNO"], ["AY_KODU", "AY_KODU"]]),
    ("TBLSTHAR", "TBLSIPATRA", [["STHAR_SIPNUM", "FISNO"], ["STRA_SIPKONT", "STRA_SIPKONT"], ["STOK_KODU", "STOK_KODU"], ["SUBE_KODU", "SUBE_KODU"]]),
    ("TBLSERITRA", "TBLSTHAR", [["STRA_INC", "INCKEYNO"]]),
    ("TBLCASABIT", "TBLMUPLAN", [["M_KOD", "HESAP_KODU"]]),
]


def degerler(s):
    """'01, 02, 61 - 64' → [1, 2, 61, 62, 63, 64]"""
    r = []
    for x in filter(None, (y.strip() for y in s.split(","))):
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", x)
        if m and int(m[2]) - int(m[1]) < 40:
            r += range(int(m[1]), int(m[2]) + 1)
        elif re.fullmatch(r"\d+", x):
            r.append(int(x))
        else:
            return None
    return r


def coz(tur, kaynak, alanlar, hedef, kosul, S, H, anahtar):
    """(eşleşmeler, sabitler) veya None. S ve H: kaynak ve hedef tablonun alan adları."""
    af = [x.strip() for x in alanlar.split(", ")] if alanlar not in S else [alanlar]
    k, sabit = kosul.strip().removesuffix("*").strip(), []
    if tur == "logo":
        if af[0] == "LOGICALREF" or ("LOGICALREF" not in H and H):
            return None
        k = re.sub(r"[()]", " ", k)
        if re.search(r"\w+\.\w+", k):  # TRCODE=INVOICE.TRCODE: üçüncü tabloya bakar
            k = re.sub(r"(?i)\s*and\s+\w+\s*=\s*\w+\.\w+", "", k)
        if k:
            for p in re.findall(r"(\w+)\s*=\s*([\d\s,\-]+)", k):
                d = degerler(p[1])
                if p[0] not in S or not d:
                    return None
                sabit.append([0, p[0], "IN" if len(d) > 1 else "=", d if len(d) > 1 else d[0]])
            if not sabit:
                return None
        return [[af[0], "LOGICALREF"]], sabit
    if k.endswith(" birlikte eşleşir"):
        af = k[:-17].split(", ")
        return ([[x, x] for x in af], []) if all(x in S and x in H for x in af) else None
    if tur == "odoo":
        m = re.search(r"\.(\w+) alanına eşit$", k)
        return ([[af[0], m[1]]], []) if m and "jsonb" not in k else None
    if re.search(r"diğer düzeyler|vergi şeması|hesap planı|şirket kodundan|tarih geçerli|OITL|Müşteri kartının|Fiyat listesi satırının|\bde ekleyin|ile birlikte|de eşit,", k) and tur != "bc":
        if "tarih" not in k and "hesap planı" not in k:
            return None
    k = re.sub(r" \((?:durum|masraf yeri|sipariş|PYP öğesi|satış belgesi|fatura|aynı tablo)\)|, dil filtreli|, tarih geçerl[^,]*|, KTOPL (?:şirket)[^,]*$|, KTOPL şirket kodundan.*", "", k)
    if re.fullmatch(r"(?:.* alan(?:ların|ın)? (?:da |hepsi )?eşit|Alanların hepsi eşit|Tip ve kod birlikte|Madde tipi ve kod birlikte|Altı alanın hepsi)", k):
        return ([[x, x] for x in af], []) if all(x in S and x in H for x in af) else None
    esler, parcalar = [], [k]
    ayrac = "; " if tur == "bc" else None
    if ayrac:
        parcalar = k.split(ayrac)
    else:
        parcalar = [y for x in re.split(r" ve |, (?=[^,]*(?:=|eşit|eşleşir))", k) for y in [x]]
    for p in parcalar:
        p = p.strip()
        iken = p.endswith(" iken")
        p = p[:-5] if iken else p
        m = re.fullmatch(r"(.+?) ile eşleşir", p)
        if m or p == "anahtarla eşleşir":
            h = m[1] if m else anahtar
            if h == "SystemId" or (H and h not in H and "." in h) or not h:
                return None
            esler.append([af[0], h])
            continue
        m = re.fullmatch(r"(.+?) eşit", p)
        if m and m[1] in S and m[1] in H:
            esler.append([m[1], m[1]])
            continue
        if re.fullmatch(r"\w+", p) and p in S and p in H:
            esler.append([p, p])
            continue
        if p in ("LangCode",) and p in H:
            continue
        m = re.fullmatch(r"(.+?) (=|≠) (.+)", p)
        if not m:
            return None
        a, op, b = m[1].strip(), {"=": "=", "≠": "<>"}[m[2]], m[3].strip()
        b2 = b.split(".", 1)[1] if b.startswith(hedef + ".") else None
        ham = b.strip("'")
        if b2 and b2 in H and a in S:
            esler.append([a, b2])
        elif b2:
            return None
        elif iken:
            if a not in S:
                return None
            sabit.append([0, a, op, "" if ham in ("boş", "") else ham])
        elif b.startswith("'") or re.fullmatch(SAYI, b):
            taraf = 0 if a in S and a not in H else 1 if a in H and a not in S else 0 if tur != "sap" and a in S else 1 if a in H else None
            if taraf is None:
                return None
            sabit.append([taraf, a, op, int(b) if re.fullmatch(r"-?\d+", b) else ham])
        elif tur in ("b1", "nebim"):
            if a in S and b in H:
                esler.append([a, b])
            elif b in S and a in H:
                esler.append([b, a])
            else:
                return None
        else:  # bc, sap, mikro: hedef alanı solda
            if a in H and b in S:
                esler.append([b, a])
            elif a in S and b in H:
                esler.append([a, b])
            else:
                return None
    return (esler, sabit) if esler else None


NEBIM_KART = [   # iki alanlı kartlar: rehberde yalnızca bazı tabloların ilişki satırında yazıyor
    (("ItemTypeCode", "ItemCode"), ("cdItem", "cdItemDesc")), (("CurrAccTypeCode", "CurrAccCode"), ("cdCurrAcc", "cdCurrAccDesc")),
    (("WarehouseCode",), ("cdWarehouse", "cdWarehouseDesc")), (("ColorCode",), ("cdColor", "cdColorDesc")),
]

TUR = {"tiger": "logo", "go": "logo", "sap": "sap", "r3": "sap", "b1": "b1", "bc": "bc", "odoo": "odoo", "nebim": "nebim", "mikro": "mikro", "erpnext": "erpnext", "fo": "fo", "ebs": "ebs", "wolvox": "mikro", "eta": "mikro", "dolibarr": "mikro", "idempiere": "mikro", "ofbiz": "mikro"}


def cikar(pid, v, alan):
    """(ilişkiler, okunamayanlar)"""
    yok, son = [], {}
    def ekle(s, h, es, sabit):
        ters = (h, s, tuple(sorted((b, a) for a, b in es)))
        a = (s, h, tuple(sorted(map(tuple, es))))
        if ters not in son and a not in son:
            son[a] = [s, h, es, sabit]
    if pid == "netsis":
        for s, h, es in NETSIS_EK:
            ekle(s, h, es, [])
        for t in v["t"]:
            for kart, (anahtar, adlar) in NETSIS_KART.items():
                if t[0] == kart or not t[4]:
                    continue
                for f in adlar.split():
                    if f in alan[t[0]]:
                        ekle(t[0], kart, [[f, anahtar]], [])
        for t in v["t"]:
            for f, h, k in t[6] if len(t) > 6 else []:
                if k.endswith(" ile eşleşir") and h != t[0]:
                    ekle(t[0], h, [[f, k[:-12]]], [])
        return list(son.values()), yok
    T = {t[0]: t for t in v["t"]}
    ust = []
    for t in v["t"]:
        for f, h, k in t[4]:
            if h not in T:
                yok.append((t[0], f, h, k))
                continue
            c = coz(TUR[pid], t[0], f, h, k, alan[t[0]], alan[h], T[h][5].split(", ")[-1] if TUR[pid] != "logo" else "")
            if not c:
                yok.append((t[0], f, h, k))
                continue
            es, sabit = c
            s = t[0]
            # ERPNext: üst belgenin name alanından satırlara yazılan ilişki ters çevrilir
            if pid == "erpnext" and f == "name" and es == [["name", "parent"]]:
                s, h, es, sabit = h, s, [["parent", "name"]], [[1 - x[0], *x[1:]] for x in sabit]
                ust.append((s, h, es, sabit))
                continue
            ekle(s, h, es, sabit)
    for x in ust:
        a = (x[0], x[1], (("parent", "name"),))
        if a not in son:
            ekle(*x)
    if pid == "nebim":
        for t in v["t"]:
            for alanlar, kartlar in NEBIM_KART:
                for kart in kartlar:
                    if t[0] not in kartlar[:1] + kartlar[1:] and all(f in alan[t[0]] for f in alanlar) and kart in T:
                        ekle(t[0], kart, [[f, f] for f in alanlar], [])
    return list(son.values()), yok


def json_veri(iliskiler, one=None):
    ad = sorted({x for i in iliskiler for x in i[:2]})
    no = {x: n for n, x in enumerate(ad)}
    return {"o": one or {}, "t": ad, "i": [[no[s], no[h], es] + ([sabit] if sabit else []) for s, h, es, sabit in iliskiler]}
