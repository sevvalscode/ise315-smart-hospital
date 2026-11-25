# Veri Sözleşmesi

Bu belge, modüller arasında taşınan JSON dosyalarının şemalarını tanımlar.
Zorunlu anahtarlar `src/ortak/sozlesme.py` içindeki doğrulama fonksiyonlarıyla birebir aynıdır.

## 1. Harita — `data/graflar/ornek_harita.json`

```json
{
  "harita_adi": "Kucuk_Test_Hastanesi",
  "dugumler": {
    "ACIL_GIRIS": { "x": 0, "y": 0, "kat": 1, "birim": "Acil Servis" },
    "KORIDOR_1": { "x": 10, "y": 0, "kat": 1, "birim": "Koridor" },
    "AMELIYATHANE_1": { "x": 10, "y": 20, "kat": 2, "birim": "Ameliyathane" }
  },
  "kenarlar": [
    { "kaynak": "ACIL_GIRIS", "hedef": "KORIDOR_1", "maliyet": 10, "yonlu": false },
    { "kaynak": "KORIDOR_1", "hedef": "AMELIYATHANE_1", "maliyet": 25, "yonlu": false }
  ],
  "birim_dugumleri": {
    "AMELIYATHANE": "AMELIYATHANE_1",
    "YOGUN_BAKIM": "AMELIYATHANE_1"
  }
}
```

| Anahtar | Tip | Açıklama |
|---|---|---|
| `harita_adi` | metin | Haritanın adı |
| `dugumler` | sözlük | Düğüm adı → `{x, y, kat, birim}` |
| `kenarlar` | liste | `{kaynak, hedef, maliyet, yonlu}` |
| `birim_dugumleri` | sözlük | Birim adı → temsilci düğüm adı |

Doğrulama: `dogrula_harita()`

## 2. Hastalar — `data/hastalar/ornek_hastalar.json`

```json
[
  {
    "hasta_id": "H001",
    "konum": "ACIL_GIRIS",
    "yas": 62,
    "ates": 39.1,
    "nabiz": 124,
    "tansiyon_buyuk": 150,
    "tansiyon_kucuk": 95,
    "gogus_agrisi": true,
    "agri_seviyesi": 8,
    "tahlil": { "troponin_yuksek": true, "lokosit": 14500 }
  }
]
```

Doğrulama: `dogrula_hastalar()`

## 3. Kurallar — `data/kurallar/ornek_kurallar.json`

```json
[
  {
    "kural_id": "K01",
    "oncelik": 10,
    "kosullar": [
      { "alan": "gogus_agrisi", "operator": "==", "deger": true },
      { "alan": "nabiz", "operator": ">=", "deger": 120 }
    ],
    "sonuc_on_tani": "Akut Kardiyak Risk",
    "risk_seviyesi": "YUKSEK",
    "hedef_birim": "AMELIYATHANE"
  }
]
```

Koşul nesnesi: `{alan, operator, deger}`.
Doğrulama: `dogrula_kurallar()`

## 4. Kaynaklar — `data/kaynaklar/kaynaklar.json`

```json
{
  "bos_yogun_bakim_yatagi": 2,
  "bos_ameliyathane": 1,
  "hazir_cerrahi_ekip": 2,
  "planli_bekleyen_vaka_sayisi": 3,
  "planli_vaka_oncelik_ortalamasi": 55.0
}
```

Doğrulama: `dogrula_kaynaklar()`

## Okuma Kuralı

Tüm JSON dosyaları yalnızca `src/ortak/veri_io.py` içindeki `json_oku()` ile okunur.
