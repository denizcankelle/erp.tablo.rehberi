"""MCP sunucusunu Claude Desktop'a çift tıklayarak kurulan pakete (.mcpb) çevirir ve resmî MCP dizini için server.json yazar.
Kullanım: python arac/mcp_paket.py <hedef klasör>   (GitHub Actions: .github/workflows/yayin.yml)"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
DEPO = "https://github.com/denizcankelle/erp.tablo.rehberi"
P = json.loads((KOK / "package.json").read_text(encoding="utf-8"))
S = P["version"]
KISA = "Tables, fields, codes and SQL joins of 18 ERP systems: Logo, Netsis, Mikro, Wolvox, SAP, Odoo, D365"
assert len(KISA) <= 100

manifest = {
    "manifest_version": "0.3", "name": P["name"], "display_name": "ERP Tablo Rehberi", "version": S, "description": KISA,
    "long_description": "Claude SQL yazarken ERP tablo ve alan adlarını tahmin etmez, ERP Tablo Rehberi'nden okur. Veritabanınıza bağlanmaz, sorgu çalıştırmaz.\n\nLets Claude look up ERP table names, fields, codes and joins instead of guessing them. It does not connect to your database.",
    "author": {"name": "Denizcan Kelle", "url": "https://github.com/denizcankelle"},
    "repository": {"type": "git", "url": DEPO + ".git"}, "homepage": "https://denizcankelle.github.io/erp.tablo.rehberi/", "documentation": DEPO + "/tree/main/mcp", "support": DEPO + "/issues",
    "server": {"type": "node", "entry_point": "mcp/sunucu.js", "mcp_config": {"command": "node", "args": ["${__dirname}/mcp/sunucu.js"]}},
    "tools": [{"name": a, "description": d} for a, d in (
        ("tablo_ara", "Konu, tablo veya alan adından tabloyu bulur / Finds tables by topic, table or field name"), ("tablo_getir", "Tablonun alanlarını ve bağlantılarını verir / Returns the fields and relations of a table"),
        ("kod_ara", "Tür ve durum kodlarının anlamı / Meaning of type and status codes"), ("sorgu_yaz", "Seçilen tabloları bağlayan SELECT / A SELECT that joins the chosen tables"), ("karsilik_bul", "Aynı bilginin diğer programlardaki tablosu / Matching table in other programs"))],
    "keywords": ["erp", "sql", "database", "logo-tiger", "netsis", "mikro", "nebim", "sap", "odoo", "dynamics-365"], "license": P["license"],
    "compatibility": {"platforms": ["win32", "darwin", "linux"], "runtimes": {"node": ">=18"}},
}


def main():
    hedef = Path(sys.argv[1])
    hedef.mkdir(parents=True, exist_ok=True)
    ad = f"erp-tablo-rehberi-{S}.mcpb"
    dosyalar = {"manifest.json": json.dumps(manifest, ensure_ascii=False, indent=2).encode()}
    dosyalar.update({x: (KOK / x).read_bytes() for x in ("package.json", "mcp/sunucu.js", "docs/sorgu.js", "docs/kodlar.js", "mcp/README.md", "LICENSE")})
    # Sunucuda kayıtlı araçlarla paketteki liste aynı mı?
    kod = dosyalar["mcp/sunucu.js"].decode()
    for t in manifest["tools"]:
        assert re.search(rf"^  {t['name']}: \{{", kod, re.M), t["name"]
    with zipfile.ZipFile(hedef / ad, "w", zipfile.ZIP_DEFLATED) as z:
        for x, b in sorted(dosyalar.items()):
            i = zipfile.ZipInfo(x, (2026, 1, 1, 0, 0, 0))   # aynı içerik her zaman aynı özeti versin
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, b)
    ozet = hashlib.sha256((hedef / ad).read_bytes()).hexdigest()
    sunucu = {
        "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json", "name": "io.github.denizcankelle/erp-tablo-rehberi", "title": "ERP Tablo Rehberi", "description": KISA,
        "websiteUrl": "https://denizcankelle.github.io/erp.tablo.rehberi/", "repository": {"url": DEPO, "source": "github", "subfolder": "mcp"}, "version": S,
        "packages": [{"registryType": "mcpb", "identifier": f"{DEPO}/releases/download/v{S}/{ad}", "fileSha256": ozet, "transport": {"type": "stdio"}}],
    }
    (hedef / "server.json").write_text(json.dumps(sunucu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(ad, ozet)


if __name__ == "__main__":
    main()
