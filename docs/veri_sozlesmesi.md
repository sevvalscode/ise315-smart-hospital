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
    "ACIL_GIRIS": { "x": 0, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Acil Servis" },
    "KORIDOR_A1": { "x": 1, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Koridor" },
    "ASANSOR_A_K1": { "x": 1, "y": 1, "kat": 1, "blok": "A Blok", "birim": "Asansor" },
    "ASANSOR_A_K2": { "x": 1, "y": 1, "kat": 2, "blok": "A Blok", "birim": "Asansor" },
    "KORIDOR_B2": { "x": 2, "y": 1, "kat": 2, "blok": "B Blok", "birim": "Koridor" },
    "AMELIYATHANE_B2": { "x": 3, "y": 1, "kat": 2, "blok": "B Blok", "birim": "Ameliyathane" },
    "YOGUN_BAKIM_B2": { "x": 2, "y": 2, "kat": 2, "blok": "B Blok", "birim": "Yogun Bakim" }
  },
  "kenarlar": [
    { "kaynak": "ACIL_GIRIS", "hedef": "KORIDOR_A1", "maliyet": 2, "yonlu": false },
    { "kaynak": "KORIDOR_A1", "hedef": "ASANSOR_A_K1", "maliyet": 2, "yonlu": false },
    { "kaynak": "ASANSOR_A_K1", "hedef": "ASANSOR_A_K2", "maliyet": 4, "yonlu": false },
    { "kaynak": "ASANSOR_A_K2", "hedef": "KORIDOR_B2", "maliyet": 2, "yonlu": false },
    { "kaynak": "KORIDOR_B2", "hedef": "AMELIYATHANE_B2", "maliyet": 3, "yonlu": false },
    { "kaynak": "KORIDOR_B2", "hedef": "YOGUN_BAKIM_B2", "maliyet": 2, "yonlu": false }
  ],
  "birim_dugumleri": {
    "ACIL_SERVIS": "ACIL_GIRIS",
    "AMELIYATHANE": "AMELIYATHANE_B2",
    "YOGUN_BAKIM": "YOGUN_BAKIM_B2"
  }
}
```

| Anahtar | Tip | Açıklama |
|---|---|---|
| `harita_adi` | metin | Haritanın adı |
| `maliyet_birimi` | metin | Kenar maliyetlerinin birimi (`dakika`) |
| `dugumler` | sözlük | Düğüm adı → `{x, y, kat, blok, birim}` |
| `kenarlar` | liste | `{kaynak, hedef, maliyet, yonlu}` |
| `birim_dugumleri` | sözlük | Birim adı → temsilci düğüm adı |

Düğüm alanları: `x` ve `y` sayısal koordinatlar, `kat` sıfır veya pozitif tam sayı, `blok` (ör. `A Blok`) ve `birim` boş olmayan metindir. Her kenarın uçları tanımlı düğüm olmalı; maliyeti pozitif dakika değeri, `yonlu` alanı boolean olmalıdır. Katlar arası bağlantılarda en az bir uç asansör veya merdiven düğümü olmalıdır.

Asansör ve merdiven durakları kat başına ayrı düğüm olarak modellenir (ör. `ASANSOR_A_K1` ve `ASANSOR_A_K2`); bu düğümler arasındaki kenar katlar arası geçişi temsil eder. Koordinatlar görsel yerleşim için soyut ızgara birimleridir; test haritalarında her kenarın dakika maliyeti, uç koordinatlar arasındaki Manhattan uzaklığından küçük seçilmemiştir. Böylece koordinatlardan hesaplanan Manhattan sezgiseli rota maliyetini olduğundan büyük tahmin etmez.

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
