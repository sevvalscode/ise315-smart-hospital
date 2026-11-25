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
├── graflar/ornek_harita.json
├── hastalar/ornek_hastalar.json
├── kurallar/ornek_kurallar.json
└── kaynaklar/kaynaklar.json
docs/
├── peas.md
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
└── test_ortak.py
```

## Sorumluluklar

| Klasör / Dosya | Sahibi |
|---|---|
| `main.py` | Üye 1 + Üye 11 |
| `src/ortak/` | Üye 1 |
| `src/modul1_ajan/, src/modul2_arama/hastane_grafi.py` | Üye 2 |
| `src/modul2_arama/bilgisiz_arama.py` | Üye 3 |
| `src/modul2_arama/bilgili_arama.py` | Üye 4 |
| `src/modul2_arama/karsilastirma.py` | Üye 5 |
| `src/modul3_rekabetci/oyun_durumu.py`, `minimax.py` | Üye 6 |
| `src/modul3_rekabetci/alfa_beta.py`, `budama_analizi.py` | Üye 7 |
| `src/modul4_kural/bilgi_tabani.py` | Üye 8 |
| `src/modul4_kural/cikarim_motoru.py`, `aciklama.py` | Üye 9 |
| `src/modul5_bulanik/` | Üye 10 |
| `src/arayuz/` | Üye 11 |
| `data/`, `tests/`, `docs/` | İlgili üyeler |

## Çalışma Kuralları

- Herkes yalnızca kendi klasöründeki dosyalarda çalışır.
- Kod, değişken adları, yorumlar ve dokümantasyon Türkçe yazılır.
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
