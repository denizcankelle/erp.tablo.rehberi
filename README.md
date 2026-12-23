# ERP Tablo Rehberi

Logo Tiger, Logo Netsis ve SAP S/4HANA veritabanı tablolarını tek yerden arama ve karşılaştırma.

- **[Üç programda birden ara](https://denizcankelle.github.io/erp.tablo.rehberi/)**: tablo, alan veya kavram yazın
- **[Tablo karşılıkları](https://denizcankelle.github.io/erp.tablo.rehberi/karsilastirma.html)**: cari kart Tiger'da `CLCARD`, Netsis'te `TBLCASABIT`, SAP'de `KNA1`

## Rehberler

| Program | Site | Depo |
|---|---|---|
| Logo Tiger | [arama](https://denizcankelle.github.io/tiger.tablo.rehberi/) | [tiger.tablo.rehberi](https://github.com/denizcankelle/tiger.tablo.rehberi) |
| Logo Netsis | [arama](https://denizcankelle.github.io/netsis.tablo.rehberi/) | [netsis.tablo.rehberi](https://github.com/denizcankelle/netsis.tablo.rehberi) |
| SAP S/4HANA | [arama](https://denizcankelle.github.io/sap.hana.tablo.rehberi/) | [sap.hana.tablo.rehberi](https://github.com/denizcankelle/sap.hana.tablo.rehberi) |

> **Not:** Karşılıklar kavram düzeyindedir; tablolar birebir aynı yapıda değildir. İçerik yapay zekâ yardımıyla hazırlanmıştır, Logo Yazılım'ın veya SAP'nin resmî dokümanı değildir. Kullanmadan önce kendi veritabanınızda kontrol edin.

## Nasıl çalışır?

Arama sayfası verisini rehberlerin kendisinden okur; rehber güncellenince arama da güncellenir. Karşılıklar [`arac/karsilastirma.py`](arac/karsilastirma.py) dosyasındadır. Değiştirdikten sonra `python arac/uret.py` komutunu çalıştırın: adları rehberlerle karşılaştırır, yanlış ad varsa durur, yoksa sayfayı üretir. Aynı denetim GitHub'da her değişiklikte ve haftada bir kendiliğinden yapılır.

Sürümler: [DEGISIKLIKLER.md](DEGISIKLIKLER.md)

## Katkı

Yanlış veya eksik bir karşılık görürseniz [formu](https://github.com/denizcankelle/erp.tablo.rehberi/issues/new?template=karsilik-duzeltme.yml) doldurun. Tek bir tablonun açıklamasıyla ilgili düzeltmeleri o programın deposuna yazın.

## Lisans

[Apache 2.0](LICENSE). Logo, Tiger, Netsis, SAP ve S/4HANA ilgili sahiplerinin markalarıdır.
