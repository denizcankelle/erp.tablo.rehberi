# ERP Tablo Rehberi MCP sunucusu

[English](#english)

Claude, Cursor veya VS Code gibi yapay zekâ araçları SQL yazarken tablo ve alan adlarını buradan öğrenir, tahmin etmez. 13 programın rehberini, kod listelerini ve tablo bağlantılarını kapsar.

- Veritabanınıza bağlanmaz, sorgu çalıştırmaz; yalnızca bu sitedeki açık bilgiyi okur.
- Bağımlılığı yoktur. Elle kurulumda bilgisayarda [Node.js](https://nodejs.org) 18 veya üstü ve Git olmalıdır.

## Kurulum

**Claude Desktop, en kolayı:** [Son sürümden](https://github.com/denizcankelle/erp.tablo.rehberi/releases/latest) `erp-tablo-rehberi-….mcpb` dosyasını indirip çift tıklayın, açılan pencerede Yükle deyin. Node.js veya Git kurmanız gerekmez.

**Claude Desktop, elle:** Ayarlar → Geliştirici → Yapılandırmayı düzenle. Açılan dosyaya şunu yazın, sonra programı kapatıp açın:

```json
{
  "mcpServers": {
    "erp-tablo-rehberi": {
      "command": "npx",
      "args": ["-y", "github:denizcankelle/erp.tablo.rehberi"]
    }
  }
}
```

**Claude Code:**

```bash
claude mcp add erp-tablo-rehberi -- npx -y github:denizcankelle/erp.tablo.rehberi
```

Windows'ta `npx` bulunamazsa `"command": "cmd"` ve `"args": ["/c", "npx", "-y", "github:denizcankelle/erp.tablo.rehberi"]` yazın.

## Neler sorabilirsiniz?

- "Logo Tiger'da KDV matrahı hangi alanda?"
- "Netsis'te STHAR_HTUR L ne demek?"
- "SAP Business One'da müşteri faturası, satırları ve kalem kartını bağlayan sorguyu yaz."

| Araç | Ne yapar? |
|---|---|
| `tablo_ara` | Konu, tablo veya alan adından tabloyu bulur |
| `tablo_getir` | Tablonun alanlarını, anahtarını ve bağlandığı tabloları verir |
| `kod_ara` | Tür ve durum kodlarının anlamını verir |
| `sorgu_yaz` | Seçilen tabloları doğru anahtarlarla bağlayan SELECT yazar |
| `karsilik_bul` | Aynı bilginin diğer programlardaki tablosunu verir |

Bilgiler üretici firmaların resmî dokümanı değildir. Yazılan sorguyu önce deneme ortamında çalıştırın.

## English

An MCP server that gives AI tools such as Claude, Cursor or VS Code the table names, fields, codes and joins of 13 ERP programs, so they do not have to guess when writing SQL. It does not connect to your database and has no dependencies. The easiest way in Claude Desktop: download the `erp-tablo-rehberi-….mcpb` file from the [latest release](https://github.com/denizcankelle/erp.tablo.rehberi/releases/latest) and double-click it. For other tools use the configuration above; that way needs Node.js 18 or later and Git. Ask for English with `dil: "en"` or simply write in English.

| Tool | What it does |
|---|---|
| `tablo_ara` | Finds tables by topic, table or field name |
| `tablo_getir` | Returns the fields, key and relations of a table |
| `kod_ara` | Returns the meaning of type and status codes |
| `sorgu_yaz` | Writes a SELECT that joins the chosen tables with the right keys |
| `karsilik_bul` | Finds the matching table in other programs |

This is not official vendor documentation. Try the query on a test system first.
