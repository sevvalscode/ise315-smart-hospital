# Veri Sözleşmesi

Bu belge, modüller arasında taşınan JSON dosyalarının şemalarını tanımlar.
Zorunlu anahtarlar `src/ortak/sozlesme.py` içindeki doğrulama fonksiyonlarıyla birebir aynıdır.

## Genel Kurallar

- **Maliyet birimi:** Haritadaki tüm kenar `maliyet` değerleri **dakika** cinsindendir
  (`"maliyet_birimi": "dakika"`). Yol/arama hesaplarında maliyetler doğrudan dakika olarak toplanır.
- **Bilinmeyen değerler:** Ölçülemeyen veya sonucu bilinmeyen test/ölçüm değerleri için `null`
  kullanılır (Python'da `None`). `null`, doğrulama hatası değildir; örneğin `"lokosit": null`.
- **Kural önceliği:** `oncelik` alanında **`1` en yüksek önceliktir**; sayı büyüdükçe öncelik düşer.
- **Çapraz doğrulama:** Beş dosya birlikte `capraz_dogrula()` ile kontrol edilir.

## 1. Harita — `data/graflar/ornek_harita.json`

```json
{
  "harita_adi": "Kucuk_Test_Hastanesi",
  "maliyet_birimi": "dakika",
  "dugumler": {
    "ACIL_GIRIS": { "x": 0, "y": 0, "kat": 1, "birim": "Acil Servis" },
    "KORIDOR_1": { "x": 10, "y": 0, "kat": 1, "birim": "Koridor" },
    "ASANSOR_1": { "x": 10, "y": 10, "kat": 1, "birim": "Asansor" },
    "AMELIYATHANE_1": { "x": 10, "y": 20, "kat": 2, "birim": "Ameliyathane" },
    "YOGUN_BAKIM_1": { "x": 30, "y": 20, "kat": 2, "birim": "Yogun Bakim" }
  },
  "kenarlar": [
    { "kaynak": "ACIL_GIRIS", "hedef": "KORIDOR_1", "maliyet": 2, "yonlu": false },
    { "kaynak": "KORIDOR_1", "hedef": "ASANSOR_1", "maliyet": 2, "yonlu": false },
    { "kaynak": "ASANSOR_1", "hedef": "AMELIYATHANE_1", "maliyet": 4, "yonlu": false },
    { "kaynak": "ASANSOR_1", "hedef": "YOGUN_BAKIM_1", "maliyet": 5, "yonlu": false }
  ],
  "birim_dugumleri": {
    "AMELIYATHANE": "AMELIYATHANE_1",
    "YOGUN_BAKIM": "YOGUN_BAKIM_1"
  }
}
```

| Anahtar | Tip | Açıklama |
|---|---|---|
| `harita_adi` | metin | Haritanın adı |
| `maliyet_birimi` | metin | Kenar maliyetlerinin birimi (`dakika`) |
| `dugumler` | sözlük | Düğüm adı → `{x, y, kat, birim}` |
| `kenarlar` | liste | `{kaynak, hedef, maliyet, yonlu}` |
| `birim_dugumleri` | sözlük | Birim adı → temsilci düğüm adı |

Doğrulama: `dogrula_harita()`

## 2. Hastalar — `data/hastalar/ornek_hastalar.json`

```json
[
  {
    "hasta_id": "H001",
    "vaka_turu": "acil",
    "konum": "ACIL_GIRIS",
    "yas": 62,
    "ates": 39.1,
    "nabiz": 124,
    "tansiyon_buyuk": 150,
    "tansiyon_kucuk": 95,
    "gogus_agrisi": true,
    "agri_seviyesi": 8,
    "tahlil": {
      "troponin_yuksek": true,
      "lokosit": null
    },
    "kaynak_ihtiyaci": {
      "yogun_bakim_yatagi": 1,
      "ameliyathane": 1,
      "cerrahi_ekip": 1
    }
  }
]
```

- `konum`, haritanın `dugumler` anahtarlarından biri olmalıdır.
- `tahlil` altında `troponin_yuksek` ve `lokosit` bulunur; bilinmeyen sonuç `null` olabilir.
- `kaynak_ihtiyaci`, hastanın ihtiyaç duyduğu kaynak miktarlarını belirtir.

Doğrulama: `dogrula_hastalar()`

## 3. Kurallar — `data/kurallar/ornek_kurallar.json`

```json
[
  {
    "kural_id": "K01",
    "oncelik": 1,
    "kosul_birlestirme": "AND",
    "kosullar": [
      { "alan": "gogus_agrisi", "operator": "==", "deger": true },
      { "alan": "nabiz", "operator": ">=", "deger": 120 }
    ],
    "sonuc_on_tani": "Akut Kardiyak Risk",
    "risk_seviyesi": "YUKSEK",
    "onerilen_birim": "AMELIYATHANE"
  }
]
```

- `oncelik`: **`1` en yüksek önceliktir**; büyük sayı daha düşük öncelik demektir.
- `kosul_birlestirme`: yalnızca `"AND"` veya `"OR"` olabilir.
- `onerilen_birim`, haritanın `birim_dugumleri` içinde tanımlı olmalıdır.
- Koşul nesnesi: `{alan, operator, deger}`.

Doğrulama: `dogrula_kurallar()`

## 4. Kaynaklar — `data/kaynaklar/kaynaklar.json`

```json
{
  "bos_yogun_bakim_yatagi": 2,
  "bos_ameliyathane": 1,
  "hazir_cerrahi_ekip": 2
}
```

Anlık boş kaynak sayılarını tutar. Doğrulama: `dogrula_kaynaklar()`

## 5. Planlı Vakalar — `data/kaynaklar/planli_vakalar.json`

```json
[
  {
    "vaka_id": "P001",
    "oncelik_puani": 60.0,
    "kaynak_ihtiyaci": {
      "yogun_bakim_yatagi": 1,
      "ameliyathane": 1,
      "cerrahi_ekip": 1
    }
  },
  {
    "vaka_id": "P002",
    "oncelik_puani": 45.0,
    "kaynak_ihtiyaci": {
      "yogun_bakim_yatagi": 0,
      "ameliyathane": 1,
      "cerrahi_ekip": 1
    }
  }
]
```

Ameliyathane için sırada bekleyen planlı vakaları ve her birinin kaynak ihtiyacını tutar.
Doğrulama: `dogrula_planli_vakalar()`

## Çapraz Doğrulama

`capraz_dogrula(harita, hastalar, kurallar, kaynaklar, planli_vakalar)` şunları denetler:

1. Her hastanın `konum` değeri `harita["dugumler"]` içinde tanımlı mı?
2. Her kuralın `onerilen_birim` değeri `harita["birim_dugumleri"]` içinde tanımlı mı?
3. Her kuralın `kosul_birlestirme` değeri `"AND"` veya `"OR"` mı?
4. Tahlil ve ölçüm alanlarında bilinmeyen değerler `null` (`None`) olarak kabul ediliyor mu?

Uyuşmazlık bulunursa açıklayıcı bir `ValueError` yükseltilir.

## Okuma Kuralı

Tüm JSON dosyaları yalnızca `src/ortak/veri_io.py` içindeki `json_oku()` ile okunur.
