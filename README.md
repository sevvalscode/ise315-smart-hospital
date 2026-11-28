# Akıllı Hastane ve Otonom Acil Müdahale Sistemi

ISE 315 – Yapay Zekaya Giriş · Dönem Projesi · 11 kişilik ekip

## Proje Özeti

Hastane yerleşkesinde acil durum yönetimini 5 yapay zeka modülüyle çözen uçtan uca sistem:

| Modül | Konu | Yöntem |
|---|---|---|
| 1 | Ajan mimarisi | PEAS tablosu, ortam karakterizasyonu |
| 2 | Rota bulma | BFS, DFS/IDS, UCS, Greedy, A* |
| 3 | Kaynak dağıtımı | Minimax ve Alfa-Beta budama |
| 4 | Tıbbi karar destek | Kural tabanı, ileri zincirleme, açıklama |
| 5 | Bulanık triyaj | Mamdani çıkarımı, ağırlık merkezi |

Algoritmaların tamamı sıfırdan yazılır; hazır arama, oyun, çıkarım veya bulanık mantık kütüphanesi kullanılmaz.

## Klasör Yapısı

```
main.py
README.md
requirements.txt
.gitignore
data/
├── graflar/              ornek_harita.json, orta_harita.json, buyuk_harita.json
├── hastalar/ornek_hastalar.json
├── kurallar/ornek_kurallar.json
└── kaynaklar/kaynaklar.json, planli_vakalar.json
docs/
├── mimari_diyagram_sonhali.drawio
├── mimari_diyagram_sonhali.png
├── peas.md
├── harita_gorselleri/    Üç test haritasının görselleri
└── veri_sozlesmesi.md
src/
├── arayuz/            app.py, senaryo_uretici.py
├── modul1_ajan/       peas.py
├── modul2_arama/      hastane_grafi.py, bilgisiz_arama.py, bilgili_arama.py, karsilastirma.py
├── modul3_rekabetci/  oyun_durumu.py, minimax.py, alfa_beta.py, budama_analizi.py
├── modul4_kural/      bilgi_tabani.py, cikarim_motoru.py, aciklama.py
├── modul5_bulanik/    uyelik.py, mamdani.py, durulastirma.py
└── ortak/             sozlesme.py, veri_io.py
tests/
├── test_ortak.py
└── test_uye2.py
```

## Sorumluluklar
| Üye | Rol / Sorumluluk Alanı | Sorumlu Olduğu Klasör / Dosya | Temel Görev Tanımı |
| :--- | :--- | :--- | :--- |
| **Üye 1** | Proje Koordinatörü & Sistem Mimarı | `main.py`, `src/ortak/`, `docs/` (birleştirme) | Modüller arası veri akışı, mimari tasarım, JSON veri sözleşmesi, GitHub organizasyonu ve sistem entegrasyonu. |
| **Üye 2** | Ajan & Durum Uzayı Modelleme Uzmanı | `src/modul1_ajan/peas.py`, `src/modul2_arama/hastane_grafi.py`, `data/graflar/` | PEAS formülasyonu, ortam analizi ve yerleşke durum uzayı graf modelinin (G = (V, E)) kurulması. |
| **Üye 3** | Bilgisiz Arama Algoritmaları Sorumlusu | `src/modul2_arama/bilgisiz_arama.py` | BFS, DFS/IDS ve UCS çekirdek algoritmaları ve veri yapıları (OPEN/CLOSED listeleri). |
| **Üye 4** | Bilgili Arama Algoritmaları Sorumlusu | `src/modul2_arama/bilgili_arama.py` | Greedy Best-First, $A^*$ algoritması ve sezgisel fonksiyon (h(n))tasarımı. |
| **Üye 5** | Arama Performans & Kıyaslama Sorumlusu | `src/modul2_arama/karsilastirma.py` | 5 arama algoritmasını aynı senaryolarda çalıştırıp yol maliyeti, süre ve genişletilen düğüm kıyaslaması üretme. |
| **Üye 6** | Rekabetçi Arama & Minimax Sorumlusu | `src/modul3_rekabetci/oyun_durumu.py`, `minimax.py`, `data/kaynaklar/` | Kaynak paylaşım oyunu ağacı (durum, hamleler, bitiş koşulu) ve Minimax algoritması tasarımı. |
| **Üye 7** |Alfa-Beta Budama & Analiz Sorumlusu | `src/modul3_rekabetci/alfa_beta.py`, `budama_analizi.py` (ve `oyun_durumu.py` içinde statik değerlendirme) | Statik değerlendirme fonksiyonu, Alfa-Beta budama prosedürü ve Minimax vs. Alfa-Beta düğüm tasarrufu analizi. |
| **Üye 8** | Mantıksal Bilgi Tabanı Mühendisi | `src/modul4_kural/bilgi_tabani.py`, `data/hastalar/`, `data/kurallar/` | Tıbbi olgular, en az 20–30 önerme/yüklem mantığı kuralı (IF-THEN) ve kural çakışma çözümü. |
| **Üye 9** | Çıkarım Motoru & Açıklama Sorumlusu | `src/modul4_kural/cikarim_motoru.py`, `aciklama.py` | İleri/Geri zincirleme çıkarım işletimi ve "Neden bu karar?" açıklama mekanizması. |
| **Üye 10** | Bulanık Denetim & Modelleme Sorumlusu | `src/modul5_bulanik/uyelik.py`, `mamdani.py`, `durulastirma.py` | Üyelik fonksiyonları, bulanıklaştırma, Mamdani kural çıkarımı ve ağırlık merkezi (centroid) durulaştırma. |
| **Üye 11** | Arayüz (GUI) & Demo Senaryo Sorumlusu | `src/arayuz/app.py`, `src/arayuz/senaryo_uretici.py` | Çalışır canlı demo arayüzünün geliştirilmesi, rastgele senaryo üretimi ve kıyaslama senaryolarının işletimi. |

## Çalışma Kuralları

- Herkes kendi klasöründeki dosyalarda çalışır.
- JSON dosyaları yalnızca `src/ortak/veri_io.py` içindeki `json_oku()` ile okunur.
- Şemalar `docs/veri_sozlesmesi.md` ve `src/ortak/sozlesme.py` ile birebir uyumlu olmalıdır.

## ⚠️
GitHub katkı grafiği (Contributor Insights), commit'teki e-posta adresine bakar. Adres GitHub hesabınla eşleşmezse commit sana yazılmaz ve katkın görünmez. İlk commit'inden **önce** kendi bilgisayarında şunu çalıştır:

```bash
git config --global user.name "Ad Soyad"
git config --global user.email "github-hesabindaki-eposta@ornek.com"
```

Kontrol etmek için:
```bash
git config --global user.name
git config --global user.email
```

## Sistem Mimarisi
![Sistem Mimarisi](docs/mimari_diyagram_sonhali.png)





## Üye 2 – PEAS ve Hastane Durum Uzayı

Üye 2 kapsamındaki teslim dosyaları:

- `docs/peas.md`: İki ajan için PEAS tabloları, ortam karakterizasyonu ve birlikte çalışma senaryosu.
- `src/modul1_ajan/peas.py`: PEAS ve ortam özelliklerini sözlük olarak sunan fonksiyonlar.
- `data/graflar/ornek_harita.json`: Küçük test haritası (7 düğüm, 6 kenar).
- `data/graflar/orta_harita.json`: Orta test haritası (12 düğüm, 11 kenar).
- `data/graflar/buyuk_harita.json`: Büyük test haritası (18 düğüm, 18 kenar).
- `data/graflar/README_uye2.md`: Harita kapsamı ve kod kullanım açıklaması.
- `src/modul2_arama/hastane_grafi.py`: Ağırlıklı graf sınıfı ve JSON'dan graf yükleme.
- `tests/test_uye2.py`: PEAS ve graf davranış testleri.

### Graf veri modeli

Her düğüm `x`, `y`, `kat`, `blok` ve `birim` alanlarını taşır. Her kenarda `kaynak`, `hedef`, pozitif `maliyet` (dakika) ve `yonlu` alanları bulunur. Katlar arası bağlantılar kat başına ayrı asansör/merdiven durak düğümleri üzerinden kurulur. Haritalar sentetik algoritma test verileridir; gerçek hastane planı değildir.

`HastaneGrafi.komsular(dugum)` komşu düğümleri ve maliyetleri, `koordinatlar()` arayüz için konum metaverisini, `dugum_bilgisi(dugum)` ise tek düğümün tüm bilgilerini döndürür. `graf_yukle()` JSON'u yalnızca ortak `json_oku()` okuyucusuyla açar ve veri sözleşmesine göre doğrular.

**Robot erişilebilirliği notu:** Harita genel hastane bağlantılarını gösterir. Merdiven kenarları genel graf içinde yer alabilir; sedye/ilaç robotunun kullanabileceği geçişler, robot yeteneklerine göre arama katmanında filtrelenmelidir. Robotun merdiven kullanabildiği varsayılmamalıdır. Asansör geçişleri robot rotası için uygun erişim seçeneğidir.

### Harita görselleri

- [Küçük harita](docs/harita_gorselleri/ornek_harita.png)
- [Orta harita](docs/harita_gorselleri/orta_harita.png)
- [Büyük harita](docs/harita_gorselleri/buyuk_harita.png)

### Üye 2 testleri

Proje kök dizininde:

```bash
python -m pytest -q
```

Üye 2 testleri özellikle PEAS fonksiyonlarını, üç haritanın şemaya uygunluğunu, graf yüklemeyi, yönlü/yönsüz kenarları, blok/kat/koordinat metaverisini, harita bağlantılılığını ve Manhattan sezgiseli için kenar maliyeti alt sınırını kontrol eder.
