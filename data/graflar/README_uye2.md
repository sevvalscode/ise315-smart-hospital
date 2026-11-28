# Üye 2 – Hastane Grafı Haritaları

Bu klasörde üç sentetik test haritası bulunur. Bunlar gerçek bir hastanenin mimari planı değildir; arama algoritmalarını ve arayüzü denemek için hazırlanmıştır.

| Dosya | Düğüm | Kenar | Kapsam |
|---|---:|---:|---|
| `ornek_harita.json` | 7 | 6 | 2 kat, A/B blokları, asansör bağlantısı |
| `orta_harita.json` | 12 | 11 | 3 kat, A/B blokları, asansör ve merdiven |
| `buyuk_harita.json` | 18 | 18 | 3 kat, A/B/C blokları, alternatif bağlantılar, asansör ve merdiven |

## Kod arayüzü

```python
from src.modul2_arama.hastane_grafi import graf_yukle

graf = graf_yukle("data/graflar/ornek_harita.json")
print(graf.komsular("ACIL_GIRIS"))
print(graf.koordinatlar())
```

- `komsular(dugum)`: `(komsu_dugum, dakika_maliyeti)` ikililerinin listesini döndürür.
- `koordinatlar()`: düğümün `x`, `y`, `kat`, `blok` ve `birim` bilgilerini döndürür.
- `dugum_bilgisi(dugum)`: tek düğümün tüm metaverisini döndürür.
- Yönsüz kenarlar iki yönde, yönlü kenarlar yalnızca kaynak → hedef yönünde eklenir.
- Koordinatlar soyut ızgara birimleridir; test haritalarında Manhattan uzaklığı kenar maliyetleriyle uyumlu alt sınır olacak şekilde ölçeklenmiştir.

Tüm JSON dosyaları `json_oku()` ile yüklenmeli ve `docs/veri_sozlesmesi.md` ile `src/ortak/sozlesme.py` şemasına uygun olmalıdır.

## Harita görselleri

- Küçük harita: `docs/harita_gorselleri/ornek_harita.png`
- Orta harita: `docs/harita_gorselleri/orta_harita.png`
- Büyük harita: `docs/harita_gorselleri/buyuk_harita.png`

Görseller katları ayrı panellerde gösterir; katlar arası asansör/merdiven geçişleri görselin alt notunda listelenir.
