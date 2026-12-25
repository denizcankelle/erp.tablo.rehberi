"""Programların tablo karşılıkları. Sayfayı üretmek için: python arac/uret.py

Her satır: kavram, aramada kullanılacak diğer adlar, program -> [(tablo, önemli alanlar)], açıklama.
Tiger, Netsis ve S/4HANA karşılıkları bu dosyada, diğer programlarınki arac/karsilik/<program>.json dosyalarındadır.
Tablo ve alan adları her üretimde rehberlerin verisiyle karşılaştırılır; olmayan ad hata verir.
"""

import json
from pathlib import Path

PROGRAMLAR = [
    dict(id="tiger", tur="tiger", ad="Logo Tiger", depo="tiger.tablo.rehberi", renk=["#1f4fa3", "#8db4f5"]),
    dict(id="go", tur="tiger", ad="Logo GO", depo="logo.go.tablo.rehberi", renk=["#3b3fa0", "#adb0f7"]),
    dict(id="netsis", tur="netsis", ad="Logo Netsis", depo="netsis.tablo.rehberi", renk=["#0b6b4f", "#5cc9a1"]),
    dict(id="mikro", tur="sap", ad="Mikro", depo="mikro.tablo.rehberi", renk=["#0f6674", "#6fc7d4"]),
    dict(id="nebim", tur="sap", ad="Nebim V3", depo="nebim.tablo.rehberi", renk=["#a01f5c", "#f291bd"]),
    dict(id="sap", tur="sap", ad="SAP S/4HANA", depo="sap.hana.tablo.rehberi", renk=["#8a3b12", "#f0a878"]),
    dict(id="r3", tur="sap", ad="SAP R/3 (ECC)", depo="sap.r3.tablo.rehberi", renk=["#9b1c3a", "#f29bb0"]),
    dict(id="b1", tur="sap", ad="SAP Business One", depo="sap.b1.tablo.rehberi", renk=["#5b3a9c", "#c3a9f5"]),
    dict(id="bc", tur="sap", ad="Business Central", depo="dynamics.bc.tablo.rehberi", renk=["#0b5c8a", "#7cc4ea"]),
    dict(id="odoo", tur="sap", ad="Odoo", depo="odoo.tablo.rehberi", renk=["#714067", "#d9a5cf"]),
    dict(id="erpnext", tur="sap", ad="ERPNext", depo="erpnext.tablo.rehberi", renk=["#1f5fa8", "#8cbcf2"]),
    dict(id="fo", tur="sap", ad="Dynamics 365 F&O", depo="dynamics.fo.tablo.rehberi", renk=["#0f6b5c", "#74d3c1"]),
    dict(id="ebs", tur="sap", ad="Oracle EBS", depo="oracle.ebs.tablo.rehberi", renk=["#a8371f", "#f0a08c"]),
    dict(id="wolvox", tur="sap", ad="Akınsoft Wolvox", depo="wolvox.tablo.rehberi", renk=["#4d6b12", "#b9d46a"]),
    dict(id="eta", tur="sap", ad="ETA", depo="eta.tablo.rehberi", renk=["#1a6b8f", "#86cbe8"]),
    dict(id="dolibarr", tur="sap", ad="Dolibarr", depo="dolibarr.tablo.rehberi", renk=["#7a4b12", "#e0b36a"]),
    dict(id="idempiere", tur="sap", ad="iDempiere", depo="idempiere.tablo.rehberi", renk=["#8a2b4e", "#ef9ab8"]),
    dict(id="ofbiz", tur="sap", ad="Apache OFBiz", depo="ofbiz.tablo.rehberi", renk=["#a3431a", "#f2a37e"]),
]

BOLUMLER = [
    ("Cari hesap", [
        ("Cari kart", "müşteri satıcı tedarikçi iş ortağı", dict(
            tiger=[("LG_XXX_CLCARD", "CODE, DEFINITION_, CARDTYPE")],
            netsis=[("TBLCASABIT", "CARI_KOD, CARI_ISIM, CARI_TIP")],
            sap=[("BUT000", "PARTNER, NAME_ORG1"), ("KNA1", "KUNNR, NAME1"), ("LFA1", "LIFNR, NAME1")]),
         "SAP'de müşteri ve satıcı ayrı tablolardadır; ikisi iş ortağı kaydında birleşir."),
        ("Cari hareket", "borç alacak bakiye", dict(
            tiger=[("LG_XXX_XX_CLFLINE", "CLIENTREF, DATE_, SIGN, AMOUNT")],
            netsis=[("TBLCAHAR", "CARI_KOD, TARIH, BORC, ALACAK")],
            sap=[("ACDOCA", "KUNNR, LIFNR, HSL"), ("BSID", "KUNNR, SHKZG, DMBTR"), ("BSIK", "LIFNR, SHKZG, DMBTR")]),
         "Tiger'da borç/alacak SIGN alanıyla (0 borç, 1 alacak), SAP'de SHKZG alanıyla (S borç, H alacak) ayrılır. BSID ve BSIK yalnızca açık kalemlerdir."),
        ("Vade ve borç kapama", "ödeme tahsilat kapatma", dict(
            tiger=[("LG_XXX_XX_PAYTRANS", "CARDREF, DATE_, TOTAL, PAID, CROSSREF")],
            netsis=[("TBLCAHAR", "VADE_TARIHI, KAPATILMIS_TUTAR")],
            sap=[("BSID", "ZFBDT, ZBD1T")]), ""),
        ("Sevkiyat adresi", "adres teslim", dict(
            tiger=[("LG_XXX_SHIPINFO", "CLIENTREF, CODE, ADDR1")],
            netsis=[],
            sap=[("ADRC", "ADDRNUMBER, STREET, CITY1"), ("KNVP", "KUNNR, PARVW, KUNN2")]), ""),
        ("Ödeme planı", "ödeme koşulu vade", dict(
            tiger=[("LG_XXX_PAYPLANS", "CODE, DEFINITION_"), ("LG_XXX_PAYLINES", "PAYPLANREF, AFTERDAYS")],
            netsis=[("TBLCAODEMAS", "ODEKOD, ACIKLAMA"), ("TBLCAODETRA", "ODEKOD, GUN, ORAN")],
            sap=[("T052", "ZTERM, ZTAG1, ZTAG2")]), ""),
        ("Satış elemanı", "plasiyer satış temsilcisi", dict(
            tiger=[("LG_XXX_SLSMAN", "CODE, DEFINITION_"), ("LG_SLSMAN", "CODE, DEFINITION_, FIRMNR")],
            netsis=[("TBLCARIPLASIYER", "PLASIYER_KODU, PLASIYER_ACIKLAMA")],
            sap=[("KNVP", "PARVW, PERNR")]), "SAP'de satış elemanı müşterinin muhatap rolüdür."),
    ]),
    ("Stok", [
        ("Stok kartı", "malzeme ürün", dict(
            tiger=[("LG_XXX_ITEMS", "CODE, NAME, CARDTYPE")],
            netsis=[("TBLSTSABIT", "STOK_KODU, STOK_ADI")],
            sap=[("MARA", "MATNR, MTART, MEINS"), ("MAKT", "MATNR, SPRAS, MAKTX")]), "SAP'de malzemenin adı dile göre ayrı tabloda tutulur."),
        ("Stok hareketi", "malzeme hareketi giriş çıkış", dict(
            tiger=[("LG_XXX_XX_STLINE", "STOCKREF, TRCODE, IOCODE, AMOUNT")],
            netsis=[("TBLSTHAR", "STOK_KODU, STHAR_GCKOD, STHAR_GCMIK")],
            sap=[("MATDOC", "MATNR, BWART, SHKZG, MENGE")]), "Tiger ve Netsis'te bu tablo aynı zamanda fatura ve irsaliye satırlarını tutar."),
        ("Depo bakiyesi", "ambar toplamı eldeki stok", dict(
            tiger=[("LG_XXX_XX_GNTOTST", "STOCKREF, INVENNO, ONHAND")],
            netsis=[("TBLSTOKPH", "STOK_KODU, DEPO_KODU, TOP_GIRIS_MIK, TOP_CIKIS_MIK")],
            sap=[("MARD", "MATNR, WERKS, LGORT, LABST")]), "Tiger'da INVENNO = -1 bütün ambarların toplamıdır."),
        ("Depo tanımı", "ambar", dict(
            tiger=[("L_CAPIWHOUSE", "FIRMNR, NR, NAME")],
            netsis=[("TBLSTOKDP", "DEPO_KODU, DEPO_ISMI")],
            sap=[("T001L", "WERKS, LGORT, LGOBE")]), ""),
        ("Depo içi yer", "raf hücre stok yeri", dict(
            tiger=[("LG_XXX_LOCATION", "INVENNR, CODE, NAME")],
            netsis=[("TBLDEPMAS", "DEPO_KODU, HUCREKODU")],
            sap=[("LAGP", "LGNUM, LGTYP, LGPLA")]), ""),
        ("Birim", "ölçü birimi çevrim", dict(
            tiger=[("LG_XXX_UNITSETL", "UNITSETREF, CODE, CONVFACT1, CONVFACT2"), ("LG_XXX_ITMUNITA", "ITEMREF, UNITLINEREF")],
            netsis=[("TBLSTSABIT", "OLCU_BR1, OLCU_BR2, PAY_1, PAYDA_1"), ("TBLSTBIRIM", "OLCUBIRIMI, PAY, PAYDA")],
            sap=[("MARM", "MATNR, MEINH, UMREZ, UMREN")]), ""),
        ("Barkod", "ean gtin", dict(
            tiger=[("LG_XXX_UNITBARCODE", "ITEMREF, BARCODE")],
            netsis=[("TBLSTOKBAR", "STOK_KODU, BARKOD")],
            sap=[("MEAN", "MATNR, MEINH, EAN11")]), ""),
        ("Fiyat", "fiyat listesi", dict(
            tiger=[("LG_XXX_PRCLIST", "CARDREF, PRICE, CURRENCY, BEGDATE")],
            netsis=[("TBLSTOKFIAT", "STOKKODU, A_S, FIYAT1, BASTAR")],
            sap=[("KONP", "KNUMH, KSCHL, KBETR")]), "SAP'de fiyat koşul kaydıdır; hangi müşteri ve malzemeye ait olduğu A ile başlayan koşul tablolarındadır."),
        ("Seri ve lot", "parti seri numarası", dict(
            tiger=[("LG_XXX_XX_SERILOTN", "ITEMREF, CODE, SLTYPE"), ("LG_XXX_XX_SLTRANS", "STTRANSREF, SLREF")],
            netsis=[("TBLSERITRA", "SERI_NO, STOK_KODU, STRA_INC")],
            sap=[("MCH1", "MATNR, CHARG, VFDAT"), ("EQUI", "SERNR, MATNR")]), "SAP'de lot (parti) MCH1'de, seri numarası EQUI'dedir."),
    ]),
    ("Satış ve satınalma", [
        ("Sipariş başlığı", "satış siparişi satınalma siparişi", dict(
            tiger=[("LG_XXX_XX_ORFICHE", "FICHENO, TRCODE, CLIENTREF")],
            netsis=[("TBLSIPAMAS", "FATIRS_NO, FTIRSIP, CARI_KODU")],
            sap=[("VBAK", "VBELN, KUNNR"), ("EKKO", "EBELN, LIFNR")]), "Tiger ve Netsis'te satış ile satınalma aynı tablodadır, türü bir kod ayırır. SAP'de satış VBAK, satınalma EKKO tablosundadır."),
        ("Sipariş satırı", "sipariş kalemi", dict(
            tiger=[("LG_XXX_XX_ORFLINE", "ORDFICHEREF, STOCKREF, AMOUNT, SHIPPEDAMOUNT")],
            netsis=[("TBLSIPATRA", "FISNO, STOK_KODU, STHAR_GCMIK")],
            sap=[("VBAP", "VBELN, POSNR, MATNR, KWMENG"), ("EKPO", "EBELN, EBELP, MATNR, MENGE")]), ""),
        ("İrsaliye", "sevk teslimat", dict(
            tiger=[("LG_XXX_XX_STFICHE", "FICHENO, TRCODE, INVOICEREF")],
            netsis=[("TBLFATUIRS", "FATIRS_NO, FTIRSIP, CARI_KODU")],
            sap=[("LIKP", "VBELN, KUNNR"), ("LIPS", "VBELN, POSNR, MATNR, LFIMG")]), "Netsis'te irsaliye ile fatura aynı tablodadır; FTIRSIP alanı ayırır (3 satış irsaliyesi, 4 alış irsaliyesi)."),
        ("Fatura başlığı", "satış faturası alış faturası", dict(
            tiger=[("LG_XXX_XX_INVOICE", "FICHENO, TRCODE, CLIENTREF, NETTOTAL")],
            netsis=[("TBLFATUIRS", "FATIRS_NO, FTIRSIP, CARI_KODU, GENELTOPLAM")],
            sap=[("VBRK", "VBELN, FKART, KUNAG, NETWR"), ("RBKP", "BELNR, LIFNR, RMWWR")]), "Netsis'te FTIRSIP 1 satış, 2 alış faturasıdır. SAP'de satış faturası VBRK, satıcı faturası RBKP tablosundadır."),
        ("Fatura satırı", "fatura kalemi", dict(
            tiger=[("LG_XXX_XX_STLINE", "INVOICEREF, STOCKREF, AMOUNT, LINENET")],
            netsis=[("TBLSTHAR", "FISNO, STHAR_FTIRSIP, STOK_KODU, STHAR_NF")],
            sap=[("VBRP", "VBELN, POSNR, MATNR, FKIMG, NETWR"), ("RSEG", "BELNR, BUZEI, EBELN, MENGE")]), ""),
        ("Teklif", "satınalma teklifi", dict(
            tiger=[("LG_XXX_PURCHOFFER", "FICHENO, TRCODE, CLIENTREF")],
            netsis=[("TBLTEKLIFMAS", "FATIRS_NO, FTIRSIP, CARI_KODU"), ("TBLTEKLIFTRA", "FISNO, STOK_KODU")],
            sap=[("VBAK", "VBELN, VBTYP, AUART")]), "SAP'de satış teklifi VBAK içinde VBTYP = 'B' ile durur."),
        ("Talep", "satınalma talebi ihtiyaç", dict(
            tiger=[("LG_XXX_XX_DEMANDFICHE", "FICHENO, DATE_, STATUS"), ("LG_XXX_XX_DEMANDLINE", "DEMANDFICHEREF, ITEMREF")],
            netsis=[("TBLTEKLIFMAS", "FATIRS_NO, FTIRSIP")],
            sap=[("EBAN", "BANFN, BNFPO, MATNR, MENGE")]), ""),
    ]),
    ("Finans ve muhasebe", [
        ("Hesap planı", "muhasebe hesabı ana hesap", dict(
            tiger=[("LG_XXX_EMUHACC", "CODE, DEFINITION_")],
            netsis=[("TBLMUPLAN", "HESAP_KODU, HS_ADI")],
            sap=[("SKA1", "KTOPL, SAKNR"), ("SKAT", "SPRAS, SAKNR, TXT50")]), ""),
        ("Muhasebe fişi başlığı", "yevmiye mahsup", dict(
            tiger=[("LG_XXX_XX_EMFICHE", "FICHENO, TRCODE, DATE_")],
            netsis=[("TBLMUHMAS", "AY_KODU, MAS_FISNO, FISTIP")],
            sap=[("BKPF", "BUKRS, BELNR, GJAHR, BLART")]), ""),
        ("Muhasebe fişi satırı", "yevmiye kalemi", dict(
            tiger=[("LG_XXX_XX_EMFLINE", "ACCFICHEREF, ACCOUNTREF, DEBIT, CREDIT")],
            netsis=[("TBLMUHFIS", "AY_KODU, FISNO, HES_KOD, BA, TUTAR")],
            sap=[("ACDOCA", "RBUKRS, BELNR, RACCT, HSL"), ("BSEG", "BUKRS, BELNR, HKONT, SHKZG, DMBTR")]), ""),
        ("Mizan", "hesap toplamları aylık", dict(
            tiger=[("LG_XXX_XX_EMUHTOT", "ACCOUNTREF, MONTH_, DEBIT, CREDIT")],
            netsis=[("TBLMUPLANSUBE", "HESAP_KODU, BOAY_TUT1, ALAY_TUT1")],
            sap=[("ACDOCA", "RACCT, POPER, HSL")]), "S/4HANA'da toplam tablosu yoktur, mizan ACDOCA satırlarından toplanır."),
        ("Banka hesabı", "banka", dict(
            tiger=[("LG_XXX_BNCARD", "CODE, DEFINITION_"), ("LG_XXX_BANKACC", "BANKREF, CODE")],
            netsis=[("TBLBNKSABIT", "NETBANKAKODU, BANKAADI"), ("TBLBNKHESSABIT", "NETHESKODU, BANKAHESNO")],
            sap=[("T012K", "BUKRS, HBKID, HKTID, BANKN")]), ""),
        ("Banka hareketi", "banka ekstresi havale", dict(
            tiger=[("LG_XXX_XX_BNFLINE", "BNACCREF, DATE_, SIGN, AMOUNT")],
            netsis=[("TBLBNKHESTRA", "NETHESKODU, TARIH, BA, TUTAR")],
            sap=[("FEBKO", "KUKEY, HBKID, AZNUM"), ("FEBEP", "KUKEY, KWBTR, BUDAT")]), "SAP satırları içeri alınan elektronik ekstredir."),
        ("Kasa", "kasa hareketi nakit", dict(
            tiger=[("LG_XXX_KSCARD", "CODE, NAME"), ("LG_XXX_XX_KSLINES", "CARDREF, DATE_, SIGN, AMOUNT")],
            netsis=[("TBLKASAMAS", "KSMAS_KOD, KSMAS_NAME"), ("TBLKASA", "KSMAS_KOD, TARIH, IO, TUTAR")],
            sap=[("TCJ_C_JOURNALS", "COMP_CODE, CAJO_NUMBER"), ("TCJ_DOCUMENTS", "CAJO_NUMBER, H_RECEIPTS, H_PAYMENTS")]), ""),
        ("Çek ve senet", "kıymetli evrak bordro", dict(
            tiger=[("LG_XXX_XX_CSCARD", "DOC, CURRSTAT, DUEDATE, AMOUNT"), ("LG_XXX_XX_CSTRANS", "CSREF, STATUS")],
            netsis=[("TBLMCEK", "SC_NO, VADETRH, TUTAR"), ("TBLBCEK", "SC_NO, VADETRH, TUTAR"), ("TBLMSEN", "SC_NO, VADETRH, TUTAR"), ("TBLBSEN", "SC_NO, VADETRH, TUTAR")],
            sap=[("PAYR", "CHECT, ZALDT, RWBTR"), ("BSID", "UMSKZ, DMBTR")]), "Netsis'te müşteri çeki, borç çeki, müşteri senedi ve borç senedi ayrı tablolardadır. SAP'de alınan çek ve senetler BSID içinde özel defter göstergesiyle (UMSKZ) durur."),
        ("Masraf merkezi", "masraf yeri gider yeri", dict(
            tiger=[("LG_XXX_EMCENTER", "CODE, DEFINITION_")],
            netsis=[("TBLMASRAF", "MKOD, ACIKLAMA")],
            sap=[("CSKS", "KOKRS, KOSTL, DATBI")]), ""),
        ("Döviz kuru", "kur döviz", dict(
            tiger=[("L_DAILYEXCHANGES", "DATE_, CRTYPE, RATES1")],
            netsis=[],
            sap=[("TCURR", "KURST, FCURR, TCURR, GDATU, UKURS")]), "TCURR'da GDATU tarihi ters çevrilmiş saklanır."),
        ("Sabit kıymet", "demirbaş duran varlık amortisman", dict(
            tiger=[("LG_XXX_FAREGIST", "REGCODE, DATEIN, INVALUE"), ("LG_XXX_FAYEAR", "FREGREF, YEAR_")],
            netsis=[],
            sap=[("ANLA", "BUKRS, ANLN1, ANLKL"), ("ANLB", "ANLN1, AFABE, AFASL")]), ""),
    ]),
    ("Üretim ve kalite", [
        ("Reçete", "ürün ağacı bom", dict(
            tiger=[("LG_XXX_BOMASTER", "CODE, MAINPRODREF"), ("LG_XXX_BOMLINE", "BOMREVREF, ITEMREF, AMOUNT")],
            netsis=[("TBLSTOKURM", "MAMUL_KODU, HAM_KODU, MIKTAR")],
            sap=[("MAST", "MATNR, WERKS, STLNR"), ("STPO", "STLNR, IDNRK, MENGE")]), ""),
        ("Üretim emri", "iş emri üretim siparişi", dict(
            tiger=[("LG_XXX_PRODORD", "FICHENO, DATE_, STATUS")],
            netsis=[("TBLISEMRI", "ISEMRINO, STOK_KODU, MIKTAR")],
            sap=[("AFKO", "AUFNR, GAMNG"), ("AFPO", "AUFNR, MATNR, PSMNG")]), ""),
        ("Rota", "iş planı operasyon", dict(
            tiger=[("LG_XXX_ROUTING", "CODE, NAME"), ("LG_XXX_RTNGLINE", "ROUTINGREF, OPERATIONREF")],
            netsis=[("TBLROTAMAS", "ROTA_KODU, ACIKLAMA"), ("TBLROTATRA", "ROTAMAS_ID, OPKODU")],
            sap=[("MAPL", "MATNR, PLNNR"), ("PLKO", "PLNNR, PLNAL")]), ""),
        ("İş istasyonu", "makine iş yeri", dict(
            tiger=[("LG_XXX_WORKSTAT", "CODE, NAME")],
            netsis=[("TBLMRPMAKINE", "DEMIR_KODU, DEMIR_ISMI")],
            sap=[("CRHD", "ARBPL, WERKS")]), ""),
        ("Üretim girişi", "üretim sonu teyit gerçekleşme", dict(
            tiger=[("LG_XXX_XX_STLINE", "TRCODE, STOCKREF, AMOUNT")],
            netsis=[("TBLSTOKURS", "URETSON_FISNO, URETSON_MAMUL, URETSON_MIKTAR")],
            sap=[("AFRU", "AUFNR, VORNR, LMNGA"), ("MATDOC", "AUFNR, BWART, MENGE")]), "Tiger'da üretimden giriş STLINE içinde TRCODE = 13 satırlarıdır."),
        ("Kalite kontrol", "muayene", dict(
            tiger=[("LG_XXX_QCSET", "CODE, NAME"), ("LG_XXX_XX_SLQCASGN", "ITEMREF, QCSETREF")],
            netsis=[("TBLKKMAS", "KKNO, STOKKODU"), ("TBLKKTRA", "KKNO, KONTROLMIKTAR, KABULRED")],
            sap=[("QALS", "PRUEFLOS, MATNR, WERK")]), ""),
    ]),
    ("Personel ve bordro", [
        ("Çalışan", "personel işçi", dict(
            tiger=[("LG_XXX_EMPLOYEE", "CODE, NAME"), ("LH_XXX_PERSON", "CODE, NAME, SURNAME")],
            netsis=[("TBLMRPISCI", "SICILNO, ISIM")],
            sap=[("PA0001", "PERNR, WERKS"), ("PA0002", "PERNR, VORNA, NACHN")]), "Tiger'daki LG_XXX_EMPLOYEE ve Netsis'teki tablo üretim çalışanıdır. LH_ ile başlayanlar ayrı bir ürün olan Logo Bordro Plus'ındır."),
        ("Görev ve departman", "pozisyon organizasyon atama kadro", dict(
            tiger=[("LH_XXX_ASSIGN", "PERREF, TITLE, ENDDATE")],
            netsis=[],
            sap=[("PA0001", "PERNR, ORGEH, PLANS, STELL")]), ""),
        ("Puantaj ve çalışma saati", "zaman çizelgesi mesai devam", dict(
            tiger=[("LH_XXX_PNTLINE", "PERREF, PERDBEG, TYP, DAY_, HOUR_")],
            netsis=[],
            sap=[("CATSDB", "PERNR, WORKDATE, AWART"), ("PA2002", "PERNR, BEGDA, AWART, STDAZ")]), "Logo Bordro Plus puantajı günlük giriş çıkış değil, dönemlik bordro satırıdır."),
        ("İzin ve devamsızlık", "yıllık izin rapor", dict(
            tiger=[("LH_XXX_ACTPLNLN", "PERREF, ACTIVITYREF, PERIOD")],
            netsis=[],
            sap=[("PA2001", "PERNR, AWART, BEGDA, ENDDA, ABWTG"), ("PA2006", "PERNR, KTART, ANZHL, KVERB")]), ""),
        ("Ücret tanımı", "maaş brüt", dict(
            tiger=[("LH_XXX_ASSIGN", "PERREF, WAGE_WAGE, WAGE_CLCTYPE")],
            netsis=[],
            sap=[("PA0008", "PERNR, BEGDA, LGA01, BET01, ANSAL")]), ""),
        ("Bordro sonucu", "maaş tahakkuk ödeme kesinti", dict(
            tiger=[("LH_XXX_PNTCARD", "PERREF, PERDBEG, BALN_GROSSWAGE"), ("LH_XXX_PNTLINE", "PREF, TYP, GROSSAM, NETAM")],
            netsis=[],
            sap=[("PCL2", "RELID, SRTFD"), ("PPOIX", "PERNR, RUNID, LGART, BETRG")]), "SAP'de bordro sonucu PCL2 içinde sıkıştırılmış durur, SQL ile okunamaz; muhasebeye aktarılan satırlar PPOIX tablosundadır. Odoo ve ERPNext'in bordrosu ayrı üründür, rehberde yoktur."),
    ]),
    ("e-Belge", [
        ("e-Fatura", "e-arşiv e-belge", dict(
            tiger=[("LG_XXX_XX_EINVOICEDET", "INVOICEREF, PROFILEID, ESTATUS"), ("LG_XXX_XX_EARCHIVEDET", "INVOICEREF, EARCHIVESTATUS")],
            netsis=[("TBLEFATURA", "GIB_FATIRS_NO, FATIRS_NO, DURUM, UUID"), ("TBLEARSIV", "GIB_FATIRS_NO, FATIRS_NO, DURUM")],
            sap=[]), "SAP'de e-belge tabloları kullanılan çözüme göre değişir; SAP rehberindeki Türkiye sayfasına bakın."),
        ("e-Belge durumu", "e-fatura gib gönderim yanıt hata", dict(
            tiger=[("LG_XXX_XX_INVOICE", "EINVOICE, ESTATUS, EINVOICETYP"), ("LG_XXX_XX_RESPONSEHISTORY", "DOCTYPE, DOCREF, ESTATUS, RESPONSECODE, RESPONSEDESC")],
            netsis=[("TBLEFATURA", "DURUM, RESPONSECODE, ZARFID"), ("TBLEFATYANIT", "YANITID, DURUM, REFZARFID")],
            sap=[]), ""),
        ("Gelen e-Fatura", "alış faturası eşleştirme", dict(
            tiger=[],
            netsis=[("TBLEFATMAS", "EFATINCKEYNO, FATIRS_NO, CARI_ISIM, GENELTOPLAM"), ("TBLEFATKALEM", "EFATMASINC, STOK_KODU, STRA_GCMIK")],
            sap=[]), ""),
        ("e-İrsaliye", "irsaliye sevk plaka şoför", dict(
            tiger=[("LG_XXX_XX_EINVOICEDET", "STFREF, PROFILEID, ESTATUS")],
            netsis=[("TBLEIRSMAS", "FATIRS_NO, UUID, DURUM, RESPONSECODE"), ("TBLEIRSEK", "GIB_FATIRS_NO, LICENSEPLATEID, CARRIERVKN")],
            sap=[]), ""),
        ("e-Defter", "berat yevmiye kebir", dict(
            tiger=[("LG_XXX_EBOOKINFO", "PERYEAR, PERMONTH, BOOKSTATUS, REPORTSTARTDATE"), ("LG_XXX_XX_EBOOKDETAILDOC", "EMFICHEREF, DOCUMENTTYPE, DOCUMENTNR")],
            netsis=[("TBLEDEFTER", "YIL_KODU, AY_KODU, TIP, DURUM, BERAT_DOSYAADI")],
            sap=[]), ""),
    ]),
    ("Genel tanımlar", [
        ("Firma veya şirket", "işletme şirket kodu", dict(
            tiger=[("L_CAPIFIRM", "NR, NAME")],
            netsis=[("TBLISLETMELER", "ISLETME_KODU, ADI")],
            sap=[("T001", "BUKRS, BUTXT")]), "Netsis'te her şirket çoğunlukla ayrı veritabanıdır."),
        ("Şube veya işyeri", "tesis", dict(
            tiger=[("L_CAPIDIV", "FIRMNR, NR, NAME")],
            netsis=[("TBLSUBELER", "SUBE_KODU, UNVAN")],
            sap=[("T001W", "WERKS, NAME1")]), "SAP'deki karşılığı üretim yeridir (plant), tam aynı kavram değildir."),
        ("Proje", "pyp", dict(
            tiger=[("LG_XXX_PROJECT", "CODE, NAME")],
            netsis=[("TBLPROJE", "PROJE_KODU, PROJE_ACIKLAMA")],
            sap=[("PROJ", "PSPID, POST1"), ("PRPS", "POSID, POST1")]), ""),
        ("Kullanıcı", "yetki", dict(
            tiger=[("L_CAPIUSER", "NR, NAME")],
            netsis=[("TBLKULLANP", "KULLANICI_NO, KULLANICI_ISIM")],
            sap=[("USR02", "BNAME, UFLAG"), ("USR21", "BNAME, PERSNUMBER")]), ""),
        ("Kaydı kim oluşturdu", "oluşturan değiştiren tarih log", dict(
            tiger=[("LG_XXX_CLCARD", "CAPIBLOCK_CREATEDBY, CAPIBLOCK_MODIFIEDBY")],
            netsis=[("TBLCASABITEK", "KAYITYAPANKUL, DUZELTMEYAPANKUL")],
            sap=[("CDHDR", "OBJECTCLAS, OBJECTID, USERNAME, UDATE"), ("CDPOS", "TABNAME, FNAME, VALUE_OLD, VALUE_NEW")]), "Tiger ve Netsis'te bu alanlar tabloların çoğunda bulunur. SAP değişiklikleri alan alan ayrı tablolarda tutar."),
    ]),
]

# Diğer programların karşılıklarını kavramlara ekle.
_KAVRAM = {k: kar for _, ks in BOLUMLER for k, _, kar, _ in ks}
for _yol in sorted((Path(__file__).parent / "karsilik").glob("*.json")):
    for _k, _l in json.loads(_yol.read_text(encoding="utf-8")).items():
        _KAVRAM[_k][_yol.stem] = [tuple(x) for x in _l]
