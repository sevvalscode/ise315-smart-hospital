# Akıllı Hastane ve Otonom Acil Müdahale Sistemi (Smart Hospital & Triage AI)

ISE 315 – Yapay Zekaya Giriş · Dönem Projesi · 11 kişilik ekip

## Proje Özeti
Bir hastane yerleşkesinde acil durum yönetimini 5 temel yapay zeka modülüyle çözen uçtan uca bir sistemdir:

| Modül | Konu | Yöntem |
|---|---|---|
| 1 | Ajan mimarisi | PEAS tablosu, ortam karakterizasyonu |
| 2 | Rota bulma | BFS, DFS/IDS, UCS, Greedy, A* (graf üzerinde) |
| 3 | Kaynak dağıtımı | Minimax ve Alfa-Beta budama (2 oyunculu, sıfır toplamlı) |
| 4 | Tıbbi karar destek | Kural tabanlı sistem, ileri zincirleme, açıklama mekanizması |
| 5 | Bulanık triyaj | Mamdani çıkarımı, ağırlık merkezi ile durulaştırma |

Tüm algoritmaların çekirdeği (veri yapıları dahil) öğrenciler tarafından sıfırdan yazılır. Hazır arama, oyun, çıkarım veya bulanık mantık kütüphanesi kullanılmaz.

## Kurulum
```bash
# Python 3.10 veya üzeri gerekir
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py                   # Konsol demosu
streamlit run src/arayuz/app.py  # Arayüz (Üye 11 farklı bir arayüz seçerse değişir)
```

## Klasör Yapısı ve Kim Nerede Çalışır?

| Klasör / Dosya | Sahibi | Açıklama |
|---|---|---|
| `main.py` | Üye 1 + Üye 11 | Modülleri birleştiren ana program |
| `src/ortak/` | Üye 1 | JSON okuma/yazma yardımcıları, ortak veri sözleşmesi |
| `src/modul1_ajan/` | Üye 2 | PEAS tabloları, hastane grafı (G = (V, E)) kurulumu |
| `src/modul2_arama/bilgisiz_arama.py` | Üye 3 | BFS, DFS/IDS, UCS |
| `src/modul2_arama/bilgili_arama.py` | Üye 4 | Greedy Best-First, A*, h(n) |
| `src/modul2_arama/karsilastirma.py` | Üye 5 | 5 algoritmayı aynı senaryoda çalıştırıp karşılaştırma |
| `src/modul3_rekabetci/oyun_durumu.py`, `minimax.py` | Üye 6 | Oyun tanımı ve Minimax |
| `src/modul3_rekabetci/degerlendirme.py`, `alfa_beta.py`, `budama_analizi.py` | Üye 7 | Statik değerlendirme, Alfa-Beta, budama analizi |
| `src/modul4_kural/bilgi_tabani.py` | Üye 8 | Olgular, 20-30 IF-THEN kuralı, çakışma çözümü |
| `src/modul4_kural/cikarim_motoru.py`, `aciklama.py` | Üye 9 | İleri zincirleme, "neden bu karar?" açıklaması |
| `src/modul5_bulanik/` | Üye 10 | Üyelik fonksiyonları, Mamdani, centroid |
| `src/arayuz/` | Üye 11 | Canlı demo arayüzü, rastgele senaryo üretici |
| `data/` | Herkes (ilgili alt klasör) | JSON/CSV veri dosyaları |
| `tests/` | Her üye kendi modülü için | Birim testleri |
| `docs/` | Üye 1 (birleştirir), herkes kendi bölümünü yazar | Teknik rapor parçaları |

## Veri Akışı (Kısa)
```
data/graphs ──► modul1 ──► modul2 (arama) ──┐
data/patients ─► modul4 (kural) ──► modul5 (bulanık) ──┤──► main.py / arayuz
                 modul3 (kaynak oyunu) ────────────────┘
```
Modüller birbirine düz Python fonksiyonları ve sözlükler (dict) üzerinden bağlanır. Modül, arayüzden bağımsızdır.

## Çalışma Kuralları
- Herkes yalnızca kendi klasöründeki dosyalarda çalışır, başkasının dosyasını değiştirmez (gerekirse ilgili üyeye söyler).
- Her dosyanın başındaki yorum bloğunda sorumlu üye, amaç, girdi/çıktı ve teslim edilecek kişiler yazar. Kod yazarken bu blokları güncel tutun.
- Kod, değişken adları, yorumlar ve dokümantasyon Türkçe yazılır.
- Her üye kendi hesabıyla ve düzenli aralıklarla commit atar. Son gün toplu yükleme yapılmaz.
- Her üye kendi koduna tam hâkim olmalıdır, sözlü savunmada satır satır sorulacaktır.

## Ekip
| No | Rol | Ad Soyad | Öğrenci No |
|---|---|---|---|
| 1 | Proje Koordinatörü ve Sistem Mimarı | | |
| 2 | Ajan ve Durum Uzayı Modelleme Uzmanı | | |
| 3 | Bilgisiz Arama Sorumlusu | | |
| 4 | Bilgili Arama Sorumlusu | | |
| 5 | Arama Karşılaştırma ve Analiz Sorumlusu | | |
| 6 | Rekabetçi Arama ve Minimax Sorumlusu | | |
| 7 | Alfa-Beta Budama ve Analiz Sorumlusu | | |
| 8 | Mantıksal Bilgi Tabanı Mühendisi | | |
| 9 | Çıkarım Motoru ve Açıklama Modülü Sorumlusu | | |
| 10 | Bulanık Denetim ve Matematiksel Modelleme | | |
| 11 | Arayüz (GUI), Entegrasyon ve Test Sorumlusu | | |
