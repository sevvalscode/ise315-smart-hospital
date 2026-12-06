# Üye 11 — Akıllı Hastane Masaüstü Uygulaması (Tkinter)

Beş yapay zekâ modülünü tek bir masaüstü arayüzünde, **ekip üyelerinin gerçek
kodunu çağırarak** gösteren yerel demo uygulaması. Web sunucusu, tarayıcı,
React veya dağıtım yoktur. Ekip algoritmalarına ve ortak sözleşmelere
dokunulmamıştır; tüm yeni kod `src/arayuz/masaustu/` altındadır.

## 1. Kurulum (Windows PowerShell, proje kök dizininde)

```powershell
cd C:\Users\Abdulwahab\ise315-smart-hospital-cli
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src\arayuz\masaustu\requirements-masaustu.txt
```

Gereksinimler: Python 3.10+ (Tkinter dahil; python.org kurulumu), matplotlib
(grafikler), pytest (testler). matplotlib yoksa uygulama yine açılır, yalnızca
grafik alanlarında kurulum mesajı görünür.

## 2. Başlatma

İki sürüm vardır; ikisi de aynı adaptörleri ve ekip fonksiyonlarını kullanır.

| Sürüm | Komut | VS Code (F5) yapılandırması |
|---|---|---|
| **Üniversite demo paneli** (tek pencere, sade) | `.\.venv\Scripts\python.exe -m src.arayuz.universite` | Smart Hospital — University GUI |
| Tam masaüstü uygulaması (10 bölüm) | `.\.venv\Scripts\python.exe -m src.arayuz.masaustu` | Smart Hospital — Full Desktop GUI |

### Üniversite demo paneli (`src/arayuz/universite/panel.py`)

Tek pencerede altı bölüm:

- **A · Senaryo ve kontroller:** senaryo listesi (demo + 10 örnek hasta + üretilen
  rastgele senaryolar), *Rastgele Senaryo Üret*, *Senaryoyu Çalıştır*, *Tüm Senaryoları Test Et*.
- **B · Hasta bilgileri:** yaş, ateş, nabız, tansiyon, ağrı, göğüs ağrısı, troponin,
  lökosit, konum (harita düğümü), kaynak ihtiyacı ve hastanedeki boş kaynaklar.
  Boş alan = bilinmiyor (null). Geçersiz girdi kırmızı ile işaretlenir ve hesap çalışmaz.
- **C · Tıbbi sonuçlar:** bulanık aciliyet + risk, kural kararı, kaynak kararı;
  sekmelerde ateşlenen kurallar (EĞER–İSE), açıklama (`karar_aciklamasi`), Minimax ve
  Alfa-Beta tablosu (hamle, skor, genişletilen düğüm, süre, budanan düğüm).
- **D · Arama karşılaştırması:** BFS, DFS, UCS, Greedy, A* için maliyet, genişletilen
  düğüm, süre (ms) ve rota. Satıra tıklayınca o rota haritada gösterilir.
- **E · Grafik gösterim:** çok katlı harita ve seçili rota (canlandırma), algoritma
  karşılaştırma grafiği, Mamdani birleşik çıkış alanı ve ağırlık merkezi.
- **F · Çalışma günlüğü:** senaryo başlangıcı, her modülün sonucu (BAŞARILI / UYARI /
  HATA / ATLANDI, süre), son karar.

Hesaplar arka planda çalışır; pencere donmaz, düğmeler iş bitene kadar kilitlenir.

Alternatif (Üye 11 sözleşme fonksiyonu):
`.\.venv\Scripts\python.exe -c "from src.arayuz.app import arayuz_calistir; arayuz_calistir()"`

Kısayollar: `Ctrl+1 … Ctrl+0` on bölüm arasında geçiş yapar.

## 3. Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

- `tests/test_uye11.py` — adaptörler, senaryo üretici, uçtan uca iş akışı,
  eksik/geçersiz veri, robot modu. Her sonuç ilgili ekip fonksiyonunun doğrudan
  çağrısıyla karşılaştırılır.
- `tests/test_uye11_arayuz.py` — gizli pencereyle on bölümün gezintisi, tüm
  düğmeler, demo senaryosu, form doğrulama, arka plan işlerinin arayüzü
  dondurmaması.
- `tests/test_uye11_dogrulama.py` — beş modülün **bağımsız** doğrulaması: yolların
  kenarları ve maliyetleri grafa göre yeniden toplanır, UCS/A* bağımsız Dijkstra ile,
  BFS en az kenar sayısıyla, Minimax/Alfa-Beta budamasız referans minimax ile,
  ateşlenen kuralların koşulları ayrı bir değerlendiriciyle, Mamdani min-max ve
  ağırlık merkezi elle hesaplanan değerlerle karşılaştırılır.
- `tests/test_uye11_universite.py` — üniversite panelinde görünen her değerin ekip
  fonksiyonlarının doğrudan çıktısıyla aynı olduğu, girdi doğrulama, eksik değerler,
  rastgele senaryo, toplu test ve donmama testleri.

## 4. Bölümler

| # | Bölüm | Kullanılan ekip kodu |
|---|---|---|
| 1 | Kontrol Paneli | `sistem_tanilamasi()` ile 13 modül denetimi |
| 2 | Hasta Verileri ve Senaryo | `hastalari_yukle`, `dogrula_hastalar`, `capraz_dogrula` |
| 3 | Hastane Haritası ve Arama | `HastaneGrafi`, `bfs/dfs/ucs`, `greedy_best_first`, `a_yildiz` |
| 4 | Performans Karşılaştırması | Üye 5 `tum_senaryolari_calistir()` |
| 5 | PEAS | Üye 2 `peas.py` |
| 6 | Kural Tabanlı Karar Destek | Üye 8 kurallar + Üye 9 `ileri_zincirleme`, `karar_aciklamasi` |
| 7 | Bulanık Triyaj | Üye 10 `bulanik_triyaj_hesapla`, `mamdani_cikarim` |
| 8 | Minimax / Alfa-Beta | Üye 6 `minimax_karar`, Üye 7 `alfa_beta_karar`, `budama_analizi` |
| 9 | Acil Durum Simülasyonu | Yedi adımlı uçtan uca akış (`is_akisi.py`) |
| 10 | Sistem Durumu ve Tanılama | Tanılama, test kapsamı, pytest çalıştırıcı |

## 5. Güvenilir demo senaryosu (sunum sırası, ~6 dk)

1. **Kontrol Paneli** — modül durumu tablosu: 10/13 hazır; 3 dikkat satırını
   (main.py boş, IDS yok, H009 bulanık kapsam boşluğu) açıklayın.
2. **"▶ Demo senaryosunu çalıştır"** — H001 (62 yaş, göğüs ağrısı, nabız 124,
   troponin yüksek, lökosit bilinmiyor), büyük harita. Beklenen çıktılar:
   - Kural: K01 → K26 → K05 → K08 → K13 → K10; ön tanı **"55 Yaş Üstü Yüksek
     Riskli Kalp Krizi Şüphesi"**, YÜKSEK, **AMELIYATHANE**
   - Bulanık aciliyet: **83.87 / 100 (KRİTİK)**
   - Kaynak: Minimax ve Alfa-Beta ilk hamle **H001**, skor 83.87; düğüm 6 → 4 (%33.3 budama)
   - Rota (A*): ACIL_GIRIS → KORIDOR_A1 → ASANSOR_A_K1 → ASANSOR_A_K2 →
     KORIDOR_B2 → AMELIYATHANE_B2, **13 dk**, UCS ile optimal doğrulandı
   - "Rotayı canlandır" ile hastanın adım adım hareketi
3. **Kural Tabanlı Karar Destek → "Açıklama (neden?)"** — kararın kural zinciri ve
   eksik kanıt (lökosit).
4. **Bulanık Triyaj → "Çıkış ve durulaştırma"** — kırpılmış/birleştirilmiş alan ve
   ağırlık merkezi çizgisi; "Giriş üyelikleri" sekmesi.
5. **Minimax ve Alfa-Beta** — "Boş ameliyathane" değerini **2**, derinliği **8**
   yapıp "Kararı hesapla": Minimax 18 düğüm, Alfa-Beta 11 düğüm (%38.9 tasarruf),
   aynı karar (H001); oyun akışı MAX→H001, MIN→P001.
6. **Hastane Haritası** — Orta harita, ACIL_GIRIS → YOGUN_BAKIM_B3, "Sedye robotu
   modu" açık: yol yok (3. kata yalnız merdiven çıkar). Kapatınca yol bulunur.
7. **Performans** — "Karşılaştırmayı çalıştır": 45 senaryo × N tekrar, üç grafik + tablo.
8. **Simülasyon → "Rastgele, tohum: 33"** — sepsis profili, GORUNTULEME_A1 →
   YOGUN_BAKIM_B3 (25 dk). Aynı tohum her zaman aynı senaryoyu üretir.
9. **Sistem Durumu → "Testleri çalıştır"** — tüm paket arayüz donmadan çalışır.

## 6. Sözlü savunma için anahtar fonksiyonlar

- **`is_akisi.acil_senaryo_calistir(senaryo, veri, derinlik, robot_modu)`** — yedi
  adımı sırayla işletir. Her adım `TAMAM / UYARI / HATA / ATLANDI` döndürür; bir
  adım başarısızsa ona bağlı adımlar sonuç uydurmadan **atlanır**. Aciliyet puanı
  (Modül 5) ve hedef birim (Modül 4) `acil_vaka_olustur()` ile Modül 3'e girer;
  hedef birim haritadaki `birim_dugumleri` ile düğüme çevrilip Modül 2'de aranır.
- **`adaptorler.kural_cikarimi()`** — hasta `_duzlestir` ile düz olgulara açılır,
  `ileri_zincirleme` üç değerli mantıkla çalışır (null = bilinmiyor), açıklama
  `karar_aciklamasi` ile üretilir.
- **`adaptorler.bulanik_triyaj()`** — `bulanik_triyaj_hesapla` sonucunu verir; grafik
  için aynı girdilerle `mamdani_cikarim` eğrisi alınır ve ağırlık merkezi yeniden
  hesaplanarak tutarlılık doğrulanır.
- **`adaptorler.kaynak_dagitimi()`** — `budama_analizi` ile Minimax ve Alfa-Beta aynı
  durumda çalıştırılır; `oyunu_oynat` iki oyuncunun da Alfa-Beta ile oynadığı
  optimal oyun akışını oyun sonuna kadar ilerletir.
- **`adaptorler.graf_olustur(harita, robot_modu)`** — Üye 2'nin README notuna göre
  robot modunda katlar arası merdiven kenarlarını çıkarır (asansör kalır).
- **`arkaplan.ArkaplanIsci`** — hesaplar tek işçi iş parçacığında çalışır, sonuçlar
  kuyrukla Tk ana döngüsüne taşınır (Tkinter iş parçacığı güvenli değildir).
  Tek işçi, Minimax'ın modül düzeyindeki düğüm sayacının bozulmasını önler.
- **`harita_tuvali.HaritaTuvali`** — bina kesiti: katlar üst üste, aynı x ölçeği;
  asansör/merdiven durakları dikey hizalanır. Sol tık başlangıç, sağ tık hedef.

## 7. Dosyalar

```
src/arayuz/masaustu/
├── __main__.py           python -m ile başlatma
├── uygulama.py           ana pencere, gezinti, durum çubuğu
├── adaptorler.py         ekip modüllerine ince adaptörler + tanılama
├── is_akisi.py           uçtan uca yedi adımlı akış ve karar raporu
├── senaryo.py            demo / örnek / rastgele (tohumlu) senaryolar
├── arkaplan.py           arayüzü dondurmayan arka plan işçisi
├── tema.py               lacivert–kırmızı–beyaz–gri tasarım sistemi
├── bilesenler.py         kart, tablo, metrik, form, grafik alanı
├── harita_tuvali.py      etkileşimli çok katlı harita
├── grafikler.py          matplotlib çizimleri
└── sayfalar/             on bölüm

src/arayuz/universite/    tek pencereli üniversite demo paneli (aynı adaptörleri kullanır)
├── __main__.py
└── panel.py
```

`src/arayuz/app.py` (`arayuz_calistir`) ve `src/arayuz/senaryo_uretici.py`
(`rastgele_senaryo`) Üye 11'in sözleşme fonksiyonlarıdır; bu pakete yönlendirir.
