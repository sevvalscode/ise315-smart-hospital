# Üye 11 — Akıllı Hastane Üniversite Demo Paneli (Tkinter)

Beş yapay zekâ modülünü tek pencerede, **ekip üyelerinin gerçek kodunu çağırarak**
gösteren yerel demo uygulaması. Web sunucusu, tarayıcı veya dağıtım yoktur. Ekip
algoritmalarına ve ortak sözleşmelere dokunulmamıştır; tüm arayüz kodu
`src/arayuz/smart_hospital_gui/` altındadır ve başka bir arayüz paketine bağımlı değildir.

## 1. Kurulum (Windows PowerShell, proje kök dizininde)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src\arayuz\smart_hospital_gui\requirements-smart-hospital-gui.txt
```

Python 3.10+ (Tkinter dahil), matplotlib (grafikler), pytest (testler). matplotlib
yoksa panel yine açılır; yalnızca grafik alanlarında kurulum mesajı görünür.

## 2. Başlatma

```powershell
.\.venv\Scripts\python.exe -m src.arayuz.smart_hospital_gui
```

VS Code: **F5** → "Smart Hospital — GUI". Üye 11 sözleşme fonksiyonu da
aynı paneli açar: `from src.arayuz.app import arayuz_calistir; arayuz_calistir()`.

Tek pencerede altı bölüm:

- **A · Senaryo ve kontroller:** senaryo listesi (demo + 10 örnek hasta + üretilen
  rastgele senaryolar), *Rastgele Senaryo Üret*, *Senaryoyu Çalıştır*, *Tüm Senaryoları Test Et*.
- **B · Hasta bilgileri:** harita, konum, yaş, ateş, nabız, tansiyon, göğüs ağrısı, ağrı,
  troponin, lökosit, kaynak ihtiyacı ve boş kaynaklar. Boş alan = bilinmiyor (null).
  Sayı olmayan girdi kırmızı işaretlenir ve hesap çalışmaz; olağan aralık dışındaki
  sayılar günlükte uyarı üretir.
- **C · Tıbbi sonuçlar:** bulanık aciliyet + risk, kural kararı, kaynak kararı, rota;
  sekmelerde ateşlenen kurallar (EĞER–İSE), açıklama (`karar_aciklamasi`), Minimax ve
  Alfa-Beta tablosu (hamle, skor, genişletilen düğüm, süre, budanan düğüm).
- **D · Arama karşılaştırması:** BFS, DFS, UCS, Greedy, A* için maliyet, genişletilen
  düğüm, süre (ms) ve rota. Satıra tıklayınca o rota haritada gösterilir.
- **E · Grafik gösterim:** çok katlı harita ve seçili rota (canlandırma), algoritma
  karşılaştırma grafiği, Mamdani birleşik çıkış alanı ve ağırlık merkezi.
- **F · Çalışma günlüğü:** her modülün sonucu (BAŞARILI / UYARI / HATA / ATLANDI, süre).

Hesaplar arka planda çalışır; pencere donmaz, düğmeler iş bitene kadar kilitlenir.

## 3. Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

- `tests/test_uye11.py` — adaptörler, senaryo üretici, uçtan uca iş akışı, eksik/geçersiz
  veri, H009. Her sonuç ilgili ekip fonksiyonunun doğrudan çağrısıyla karşılaştırılır.
- `tests/test_uye11_smart_hospital_gui.py` — panelde görünen her değerin ekip fonksiyonlarının
  doğrudan çıktısıyla aynı olduğu, girdi doğrulama, rastgele senaryo, toplu test, donmama.
- `tests/test_uye11_dogrulama.py` — beş modülün bağımsız doğrulaması (Dijkstra, budamasız
  referans minimax, ayrı kural değerlendirici, elle hesaplanan Mamdani/ağırlık merkezi).

## 4. Demo akışı (~5 dk)

1. **F5**. Günlükte main.py notunu gösterin: ana entegrasyon (Üye 1) boş olduğu için akış
   Üye 11 adaptörüyle (`is_akisi.py`) yürür.
2. **Demo — H001** → **▶ Senaryoyu Çalıştır**: "55 Yaş Üstü Yüksek Riskli Kalp Krizi
   Şüphesi" → AMELIYATHANE (YÜKSEK, K26); bulanık aciliyet **83.87 KRİTİK**; kaynak H001;
   rota ACIL_GIRIS → AMELIYATHANE_B2, **13 dk**, UCS ile optimal.
3. **Ateşlenen kurallar** ve **Açıklama** sekmeleri (koşullar adım adım).
4. **Minimax / Alfa-Beta**: aynı hamle (H001), 6 → 4 düğüm, 2 düğüm budandı (%33.3).
5. **D** tablosunda bir satıra tıklayın (ör. DFS); **Rotayı canlandır**.
6. **E → Mamdani çıkışı** (ağırlık merkezi 83.87) ve **Karşılaştırma** grafikleri.
7. Nabzı 78, göğüs ağrısı ve troponini Hayır yapıp yeniden çalıştırın: 70.06 YÜKSEK,
   karar değişir. Ateşe "otuz" yazın: hata mesajı, hesap çalışmaz.
8. **Rastgele Senaryo Üret** → Çalıştır.
9. **Örnek hasta H009** → aciliyet **HESAPLANAMADI**, kaynak oyunu ATLANDI (bölüm 5).
10. **Tüm Senaryoları Test Et**: "11/12 tamamlandı, 0 çalışma hatası" (tamamlanamayan: H009).

PEAS (Modül 1) panelde gösterilmez; `docs/peas.md` üzerinden anlatın.

## 5. Ekip modüllerinde bulunan kapsam boşlukları (değiştirilmedi, iletilecek)

**Bulanık kural tabanı (Üye 10) — H009.** Ateş 37.9, nabız 84, büyük tansiyon 118, ağrı 3:
üyelikler hafif_ates 0.875, nabiz.normal 0.64, tansiyon.normal 0.85, agri.hafif 0.5; 15
kuralın hiçbiri ateşlenmez. `agirlik_merkezi_hesapla` sıfıra bölme korumasıyla **0.0**
döndürür ve bu DUSUK etiketlenir; bu klinik bir puan değildir (stabil hasta ≈ 13.8).
875 geçerli girdi kombinasyonunun 33'ünde aynı boşluk var. Adaptör `bulanik_triyaj()` bu
durumda `gecerli=False` döndürür; panel "HESAPLANAMADI" gösterir ve Minimax'a uydurma puan
verilmez. Test: `tests/test_uye11.py::test_h009_bulanik_kapsam_boslugu_ekip_fonksiyonunda_yeniden_uretilir`.

**Tıbbi kural tabanı (Üye 8) — nabız 55–59.** Örnek: ateş 35.8, nabız 55, tansiyon 88/64
(rastgele tohum 1021). K09 nabız < 55, K12 nabız ≥ 60, K22 ateş ≤ 35.0 ister; hiçbir kural
ateşlenmez. Panel kural adımını UYARI gösterir ve hedef birim uydurmadan rotayı atlar.

## 6. Sözlü savunma için anahtar fonksiyonlar

- **`is_akisi.acil_senaryo_calistir(senaryo, veri, derinlik)`** — yedi adım (senaryo,
  hasta olguları, kural çıkarımı, bulanık aciliyet, kaynak dağıtımı, rota, açıklama). Her
  adım `TAMAM / UYARI / HATA / ATLANDI` döndürür; başarısız adıma bağlı adımlar sonuç
  uydurmadan **atlanır**. Aciliyet (Modül 5) ve hedef birim (Modül 4) `acil_vaka_olustur()`
  ile Modül 3'e girer; birim haritadaki `birim_dugumleri` ile düğüme çevrilip Modül 2'de aranır.
- **`adaptorler.kural_cikarimi()`** — `_duzlestir` + `ileri_zincirleme` (null = bilinmiyor);
  çakışma çözümü: risk, sonra öncelik, sonra koşul sayısı. Açıklama `karar_aciklamasi`.
- **`adaptorler.bulanik_triyaj()`** — `bulanik_triyaj_hesapla` sonucu; grafik için
  `mamdani_cikarim` eğrisi alınır, ağırlık merkezi yeniden hesaplanarak doğrulanır.
- **`adaptorler.kaynak_dagitimi()`** — `budama_analizi` ile Minimax ve Alfa-Beta aynı durumda;
  statik değerlendirme `OyunDurumu.degerlendir()`.
- **`arkaplan.ArkaplanIsci`** — hesaplar tek işçi iş parçacığında; sonuçlar kuyrukla Tk ana
  döngüsüne taşınır (Tkinter iş parçacığı güvenli değildir).

## 7. Dosyalar

```
src/arayuz/smart_hospital_gui/
├── __main__.py           python -m ile başlatma
├── panel.py              tek pencere, A–F bölümleri
├── adaptorler.py         ekip modüllerine ince adaptörler + tanılama
├── is_akisi.py           uçtan uca yedi adımlı akış ve karar raporu
├── senaryo.py            demo / örnek / rastgele (tohumlu) senaryolar
├── arkaplan.py           arayüzü dondurmayan arka plan işçisi
├── tema.py               renkler, yazı tipleri, ölçekleme
├── bilesenler.py         kart, tablo, form, grafik alanı
├── harita_tuvali.py      çok katlı harita
├── grafikler.py          matplotlib çizimleri
└── requirements-smart-hospital-gui.txt
```

`src/arayuz/app.py` (`arayuz_calistir`) ve `src/arayuz/senaryo_uretici.py`
(`rastgele_senaryo`) Üye 11'in sözleşme fonksiyonlarıdır; bu pakete yönlendirir.
