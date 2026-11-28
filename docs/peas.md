# PEAS Tabloları ve Ortam Karakterizasyonu

Bu bölüm, hastane içindeki iki temel ajanı amaç, çevre, eyleyiciler ve algılayıcılar açısından tanımlar.

## 1. Acil Müdahale Koordinatörü

| PEAS bileşeni | Açıklama |
|---|---|
| **Performans ölçütü (P)** | Acil vakaya zamanında müdahale edilmesi; hastanın doğru birime yönlendirilmesi; yatak, ilaç, sedye ve sağlık ekibinin uygun kullanılması; bekleme süresinin azaltılması. |
| **Çevre (E)** | Hastane yerleşkesi ve birimleri, hastalar, hasta yakınları, sağlık çalışanları, mobil robotlar ve tıbbi kaynaklar. |
| **Eyleyiciler (A)** | Öncelik belirleme, hastayı birime yönlendirme, robotlara görev atama, kaynak ayırma ve yeni bilgilere göre plan güncelleme. |
| **Algılayıcılar (S)** | Hasta kayıtları ve yaşamsal bulgular, triyaj/karar destek çıktıları, birim dolulukları, personel/robot konumları ve hastane grafı. |

## 2. Sedye/İlaç Robotu

| PEAS bileşeni | Açıklama |
|---|---|
| **Performans ölçütü (P)** | Hastayı veya malzemeyi doğru noktaya güvenli ulaştırma, çarpışmaları önleme, rota maliyetini ve görev süresini azaltma, engellerde güvenli yeniden planlama. |
| **Çevre (E)** | Hastane odaları, koridorları ve blokları; asansör ve merdivenler; hastalar, personel, ziyaretçiler, diğer robotlar ve şarj/teslim noktaları. |
| **Eyleyiciler (A)** | İlerleme, yön değiştirme, asansör/merdiven geçişini kullanma, hasta/malzeme alma ve teslim etme, engelde durma/kaçınma ve yeni rota isteme. |
| **Algılayıcılar (S)** | Anlık konum, kat ve yön; harita düğümleri ve kenar maliyetleri; engel/yoğunluk sensörleri; hedef ve görev bilgisi; batarya durumu. |

## 3. Ortam Karakterizasyonu

| Özellik | Sınıflandırma | Gerekçe |
|---|---|---|
| **Gözlemlenebilirlik** | Kısmen gözlemlenebilir | Ajanlar hasta kayıtları, sensörler ve sistem verilerine erişebilir; ancak kalabalık, anlık engeller, insan davranışları ve tüm klinik değişkenler eksiksiz gözlemlenemez. |
| **Determinizm** | Stokastik | Aynı eylem her zaman aynı sonucu doğurmayabilir. Koridor yoğunluğu, insan hareketleri, asansör bekleme süresi ve acil durum değişiklikleri sonucu etkiler. |
| **Epizodiklik** | Ardışık (sequential) | Bir karar sonraki durumları etkiler. Örneğin robotun seçtiği rota varış süresini, koordinatörün kaynak ataması ise sonraki hasta planlarını etkileyebilir. |
| **Dinamizm** | Dinamik | Ajanlar karar verirken hastaların durumu, kaynak uygunluğu, koridor trafiği ve robot konumları değişebilir. |
| **Ajan sayısı** | Çoklu ajan | Koordinatör, taşıma robotları, sağlık personeli ve diğer otomatik sistemler aynı ortamda etkileşim hâlindedir. |

**Modelleme notu:** Bu sınıflandırma gerçek hastane operasyonunun genel modeli içindir. Tek bir rota arama denemesinde harita ve kenar maliyetleri sabit kabul edilirse, o arama alt problemi deterministik olarak ele alınabilir.

## 4. Ajanların Birlikte Çalışma Senaryosu

Acil servise yeni bir hasta getirildiğinde Acil Müdahale Koordinatörü, hastanın kayıtlarını ve triyaj sonucunu değerlendirerek uygun birimi belirler. Gerekli sedye veya ilaç taşıma görevini Sedye/İlaç Robotu'na iletir. Robot, başlangıç ve hedef düğümlerini hastane grafında eşleştirir; koridor, blok ve kat bağlantılarını dikkate alarak rota arama modülünün hesapladığı güzergâhta ilerler. Yol üzerinde engel veya yoğunluk değişikliği algılarsa güncel durum bilgisini sisteme iletir ve yeni rota talep eder. Görev tamamlandığında koordinatöre teslim bilgisini gönderir.

## 5. Graf Modeliyle İlişki

Hastane yerleşkesi ağırlıklı bir graf olarak modellenir: `G = (V, E)`. `V` düğümleri girişleri, birimleri, koridorları, asansör/merdiven duraklarını; `E` kenarları ise geçilebilir bağlantıları temsil eder. Her düğüm `x`, `y`, `kat`, `blok` ve `birim` bilgisi taşır. Her kenar, geçiş süresini dakika cinsinden maliyet olarak tutar. Katlar arası hareket, ilgili asansör veya merdivenin farklı katlardaki durak düğümleri arasında kenar kurularak gösterilir.
