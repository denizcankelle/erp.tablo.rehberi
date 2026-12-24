"""Araç sayfaları: sorgu.html (sorgu oluşturucu), kodlar.html (kod arama), indir.html (veri sözlüğü). Metinler burada, işlevler docs/*.js dosyalarında."""
import html
import json
import re
from pathlib import Path

e = html.escape
SABLON = Path(__file__).resolve().parent / "arac-sablon.html"
ORNEK = {
    "tiger": "LG_XXX_XX_INVOICE LG_XXX_XX_STLINE LG_XXX_CLCARD LG_XXX_ITEMS", "go": "LG_XXX_XX_INVOICE LG_XXX_XX_STLINE LG_XXX_CLCARD LG_XXX_ITEMS",
    "netsis": "TBLSTHAR TBLFATUIRS TBLCASABIT TBLSTSABIT", "mikro": "STOK_HAREKETLERI STOKLAR CARI_HESAPLAR", "nebim": "trInvoiceLine trInvoiceHeader cdItemDesc",
    "sap": "VBAP VBAK MAKT KNA1", "r3": "EKPO EKKO LFA1 MAKT", "b1": "INV1 OINV OITM", "bc": "Sales Line;Sales Header;Item;Customer", "odoo": "sale_order_line sale_order res_partner product_product",
    "erpnext": "tabSales Invoice Item;tabSales Invoice;tabItem", "fo": "SalesLine SalesTable InventTable CustTable", "ebs": "OE_ORDER_LINES_ALL OE_ORDER_HEADERS_ALL MTL_SYSTEM_ITEMS_B",
    "wolvox": "FATURAHR FATURA CARI STOK", "eta": "CARHAR CARKART", "dolibarr": "llx_facturedet llx_facture llx_societe llx_product",
    "idempiere": "C_InvoiceLine C_Invoice C_BPartner M_Product", "ofbiz": "ORDER_ITEM ORDER_HEADER PRODUCT",
}
M = {
    "tr": dict(
        site="ERP Tablo Rehberi", diger="English", hata="Hata bildir", form="karsilik-duzeltme.yml",
        not_="Üretici firmaların resmî dokümanı değildir. Marka adları ilgili sahiplerine aittir.",
        sorgu=dict(ad="Sorgu oluşturucu", baslik="ERP sorgu oluşturucu: tabloları seçin, JOIN'leri hazır gelsin",
                   tanim="Logo Tiger, Netsis, Mikro, SAP, Business Central, Odoo ve diğerleri için tabloları ve alanları seçin; bağlantı koşullarıyla birlikte hazır SQL sorgusu alın.",
                   giris="Tabloları seçin, aralarındaki bağlantıyı rehber kursun. Sorgu yalnızca okuma yapar."),
        kodlar=dict(ad="Kod arama", baslik="ERP kod arama: TRCODE, FTIRSIP, hareket türü ve durum kodları",
                    tanim="Logo, Netsis, Mikro, SAP, Business Central, Odoo ve diğer ERP programlarındaki tür ve durum kodlarının anlamını tek kutudan arayın.",
                    giris="Alan adını ve kodu yazın. Örnek:"),
        indir=dict(ad="Veri sözlüğünü indir", baslik="ERP veri sözlüğü: tablo ve alan listesi, Excel ve CSV",
                   tanim="Logo Tiger, Netsis, Mikro, Nebim, SAP, Business Central, Odoo ve diğer ERP programlarının tablo, alan, ilişki ve kod listesini Excel veya CSV olarak indirin.",
                   giris="Excel dosyasında tablolar, alanlar, ilişkiler ve kodlar ayrı sayfalardadır. CSV yalnızca alan listesidir. Dosya telefonunuzda veya bilgisayarınızda, rehberin güncel verisinden hazırlanır."),
        js=dict(sec="Program", firma="Firma no", donem="Dönem no", sirket="Şirket adı", sirketkod="Şirket kodu", sema="Şema", ust="Üst birim", hana="Veritabanı", sinir="Satır sınırı", sinirsiz="Sınırsız",
                ara="Tablo ekle: ad veya açıklama yazın", ornek="Örnekle başla", secilen="Seçilen tablolar", ana="Ana tablo", cikar="Çıkar", basa="Ana tablo yap", alan="{} alan seçili, değiştir", alanara="Alan ara", oneri="Doğrudan bağlanan tablolar",
                bag="Bağlantı", bagsec="{} hangi alanla bağlansın?", sonuc="Sorgu", kopya="Sorguyu kopyala", oldu="Kopyalandı", dikkat="Dikkat edilecekler", yok="Eşleşen tablo yok.", yukle="Yükleniyor…", bozuk="Veri yüklenemedi. Sayfayı yenileyin.", daha="{} alan daha var, aramayla bulun.", bos="Alan listesi olmayan tablo eklenemez.", paylas="Bu sayfanın adresi seçiminizi de içerir; kaydedebilir veya gönderebilirsiniz.",
                hepsi="Bütün programlar", kodara="Örnek: TRCODE 8", butun="Bütün kodlar ({})", tablolar="{} tablo daha", sonucyok="Sonuç yok. Yalnızca alan adını veya yalnızca anlamı deneyin.", bulundu="{} kod listesi", ilk=", ilk {} gösteriliyor", kod="Kod", anlam="Anlamı",
                hazirla="Hazırlanıyor…", x_tablo="Tablolar", x_alan="Alanlar", x_iliski="İlişkiler", x_kod="Kodlar", b_tablo=["Tablo", "Modül", "Açıklama", "Alan sayısı", "Adres"], b_alan=["Tablo", "Tablo açıklaması", "Alan", "Tip", "Uzunluk", "Açıklama"], b_iliski=["Tablo", "Alan", "Bağlandığı tablo", "Bağlandığı alan", "Koşul"], b_kod=["Tablo", "Alan", "Alan açıklaması", "Kod", "Anlamı"], b_kunye="Künye", kunye="{} veri sözlüğü. Kaynak: {}. Apache 2.0 lisanslıdır; üretici firmanın resmî dokümanı değildir. Açıklamanın sonundaki * tek kaynakta görülen veya doğrulanamayan bilgidir. Hazırlanma tarihi: {}.", dosya="veri-sozlugu", tabloalan="{} tablo", durak="nedir ne demek kodu kod nedemek hangi anlami"),
    ),
    "en": dict(
        site="ERP Table Guide", diger="Türkçe", hata="Report an error", form="fix-match.yml",
        not_="This is not official vendor documentation. Product names belong to their owners.",
        sorgu=dict(ad="Query builder", baslik="ERP query builder: pick the tables, get the JOINs",
                   tanim="Pick tables and fields for Logo Tiger, Netsis, Mikro, SAP, Business Central, Odoo and more, and get a ready SQL query with the join conditions.",
                   giris="Pick the tables and let the guide connect them. The query only reads data."),
        kodlar=dict(ad="Code search", baslik="ERP code search: document types, movement types and status codes",
                    tanim="Search the meaning of type and status codes in Logo, Netsis, Mikro, SAP, Business Central, Odoo and other ERP programs from one box.",
                    giris="Type the field name and the code. Examples:"),
        indir=dict(ad="Download the data dictionary", baslik="ERP data dictionary: table and field lists in Excel and CSV",
                   tanim="Download the tables, fields, relations and codes of Logo Tiger, Netsis, Mikro, Nebim, SAP, Business Central, Odoo and other ERP programs as Excel or CSV.",
                   giris="The Excel file has separate sheets for tables, fields, relations and codes. The CSV has the field list only. The file is prepared on your device from the current data of the guide."),
        js=dict(sec="Program", firma="Company no.", donem="Period no.", sirket="Company name", sirketkod="Company code", sema="Schema", ust="Client", hana="Database", sinir="Row limit", sinirsiz="No limit",
                ara="Add a table: type its name or description", ornek="Start with an example", secilen="Selected tables", ana="Main table", cikar="Remove", basa="Make main table", alan="{} fields selected, change", alanara="Search fields", oneri="Directly linked tables",
                bag="Connection", bagsec="Which field should connect {}?", sonuc="Query", kopya="Copy the query", oldu="Copied", dikkat="Things to watch", yok="No matching table.", yukle="Loading…", bozuk="The data could not be loaded. Refresh the page.", daha="{} more fields, use the search.", bos="Tables without a field list cannot be added.", paylas="The address of this page includes your selection; you can save or share it.",
                hepsi="All programs", kodara="Example: VBTYP C", butun="All codes ({})", tablolar="{} more tables", sonucyok="No results. Try only the field name or only the meaning.", bulundu="{} code lists", ilk=", first {} shown", kod="Code", anlam="Meaning",
                hazirla="Preparing…", x_tablo="Tables", x_alan="Fields", x_iliski="Relations", x_kod="Codes", b_tablo=["Table", "Module", "Description", "Fields", "Address"], b_alan=["Table", "Table description", "Field", "Type", "Length", "Description"], b_iliski=["Table", "Field", "Linked table", "Linked field", "Condition"], b_kod=["Table", "Field", "Field description", "Code", "Meaning"], b_kunye="About", kunye="{} data dictionary. Source: {}. Licensed under Apache 2.0; not official vendor documentation. A * at the end of a description marks information seen in one source only or not verified. Prepared on {}.", dosya="data-dictionary", tabloalan="{} tables", durak="what is does mean the code meaning of"),
    ),
}
ORNEK_KOD = {"tr": ["TRCODE 8", "FTIRSIP", "STHAR_HTUR L", "sth_evraktip 4", "iade faturası"], "en": ["TRCODE 8", "VBTYP", "SalesStatus 3", "credit memo"]}


def uret(docs, dil, programlar, sayi, site, koken):
    m, ek = M[dil], "en/" if dil == "en" else ""
    sablon = SABLON.read_text(encoding="utf-8")
    forma = f'<a href="https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template={m["form"]}">{m["hata"]}</a>, <a href="https://github.com/denizcankelle/erp.tablo.rehberi">GitHub</a>'
    P = [dict(id=p["id"], ad=p["ad"], depo=p["depo"], tur=p["tur"], n=sayi[p["id"]], ornek=ORNEK[p["id"]].split(";" if ";" in ORNEK[p["id"]] else " ")) for p in programlar]
    ayar = lambda sayfa: "<script>const AYAR=" + json.dumps(dict(dil=dil, sayfa=sayfa, kok="../" * (2 if dil == "en" else 1), site=site, koken=koken, P=P, m=m["js"]), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n"
    js = lambda *d: "".join(f'<script src="{"../" if dil == "en" else ""}{x}"></script>\n' for x in d)
    govde = {
        "sorgu": '<div id="ust"></div><div id="tablo"></div><div id="sonuc" aria-live="polite"></div>',
        "kodlar": '<form role="search" onsubmit="return false" class="sira" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">'
                  f'<input id="q" type="search" placeholder="{e(m["js"]["kodara"])}" aria-label="{e(m["kodlar"]["ad"])}" autocomplete="off" autocapitalize="off" spellcheck="false"><select id="p" aria-label="Program"></select></form><p id="d" class="mut" role="status"></p><div id="s"></div>',
        "indir": '<div id="s"></div><p id="d" class="mut" role="status"></p>',
    }
    betik = {"sorgu": js("sorgu.js", "sorgu-sayfa.js"), "kodlar": js("kodlar.js"), "indir": js("indir.js")}
    for s in ("sorgu", "kodlar", "indir"):
        giris = e(m[s]["giris"])
        if s == "kodlar":
            giris += " " + ", ".join(f'<a href="?q={x.replace(" ", "+")}">{e(x)}</a>' for x in ORNEK_KOD[dil])
        oteki = f"en/{s}.html" if dil == "tr" else f"../{s}.html"
        digerleri = ", ".join(f'<a href="{x}.html">{e(m[x]["ad"])}</a>' for x in ("sorgu", "kodlar", "indir") if x != s)
        d = {"DIL": dil, "BASLIK": e(m[s]["baslik"]), "TANIM": e(m[s]["tanim"]), "ADRES": f"{site}{ek}{s}.html", "ADRES_TR": f"{site}{s}.html", "ADRES_EN": f"{site}en/{s}.html",
             "UST": f'<a href="./">{m["site"]}</a>, {digerleri}', "GOVDE": f"<h1>{e(m[s]['ad'])}</h1>\n<p>{giris}</p>\n{govde[s]}", "NOT": m["not_"], "HATA": forma,
             "DIGER": f'<a href="{oteki}" hreflang="{"en" if dil == "tr" else "tr"}" lang="{"en" if dil == "tr" else "tr"}">{m["diger"]}</a>', "BETIK": ayar(s) + betik[s]}
        (docs / ek / f"{s}.html").write_text(re.sub(r"\{\{(\w+)\}\}", lambda x: d[x[1]], sablon), encoding="utf-8", newline="\n")
