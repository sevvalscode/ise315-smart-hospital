"""10 — Sistem durumu ve tanılama."""

from __future__ import annotations

import platform
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu.bilesenler import MATPLOTLIB_VAR, Kart, MetinKutusu, Rozet, Tablo
from src.arayuz.masaustu.sayfalar.temel import Sayfa, bant_ayarla, uyari_bandi
from src.arayuz.masaustu.tema import RENK, YAZI

TEST_DOSYALARI = {  # üye -> beklenen test dosyası
    "Üye 1": "test_ortak.py", **{f"Üye {n}": f"test_uye{n}.py" for n in range(2, 12)},
}


def test_kapsami() -> list:
    klasor = ad.PROJE_KOKU / "tests"
    return [(uye, dosya, (klasor / dosya).exists()) for uye, dosya in TEST_DOSYALARI.items()]


def testleri_baslat(hedef: str = "tests") -> subprocess.Popen:
    """pytest'i ayrı süreçte başlatır; çıktı bitince communicate() ile alınır."""
    bayraklar = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    return subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", hedef],
                            cwd=ad.PROJE_KOKU, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", creationflags=bayraklar)


def testleri_calistir(hedef: str = "tests", zaman_asimi: float = 600) -> tuple:
    """pytest'i çalıştırıp (dönüş kodu, çıktı) döndürür (bloklayan sürüm)."""
    surec = testleri_baslat(hedef)
    try:
        cikti, _ = surec.communicate(timeout=zaman_asimi)
    except subprocess.TimeoutExpired:
        surec.kill()
        cikti, _ = surec.communicate()
    return surec.returncode, (cikti or "").strip()


class DurumSayfasi(Sayfa):
    anahtar = "durum"
    simge = "⚙"
    baslik = "Sistem Durumu ve Tanılama"
    alt_baslik = ("Her modül gerçek verilerle çalıştırılarak denetlenir. Eksik veya hatalı işlevler sorumlu üyeyle "
                  "birlikte listelenir. Test paketi arayüz donmadan ayrı süreçte çalışır.")

    def olustur(self):
        ust = ttk.Frame(self.icerik)
        ust.pack(fill="x")
        ust.columnconfigure(0, weight=1)
        ust.columnconfigure(1, weight=1)
        ortam = Kart(ust, "Çalışma ortamı")
        ortam.grid(row=0, column=0, sticky="nsew")
        bilgiler = (
            ("Python", f"{platform.python_version()} ({sys.executable})"),
            ("Tk", str(self.tk.call("info", "patchlevel"))),
            ("matplotlib", "yüklü" if MATPLOTLIB_VAR else "YOK — grafikler devre dışı"),
            ("İşletim sistemi", platform.platform()),
            ("Proje kökü", str(ad.PROJE_KOKU)),
            ("Veri", f"{len(self.app.veri['kurallar'])} kural · {len(self.app.veri['hastalar'])} hasta · "
                     f"{len(self.app.veri['haritalar'])} harita · {len(self.app.veri['planli_vakalar'])} planlı vaka"),
        )
        for i, (a, d) in enumerate(bilgiler):
            tk.Label(ortam.icerik, text=a, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=i, column=0, sticky="nw", pady=2, padx=(0, 12))
            tk.Label(ortam.icerik, text=d, bg=RENK["beyaz"], fg=RENK["metin"], font=(YAZI, 9), wraplength=520,
                     justify="left", anchor="w").grid(row=i, column=1, sticky="w", pady=2)
        kapsam = Kart(ust, "Test kapsamı (üye başına test dosyası)")
        kapsam.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.kapsam_tablosu = Tablo(kapsam.icerik, [("uye", "Üye", 70, "w"), ("dosya", "Dosya", 160, "w"),
                                                     ("durum", "Durum", 90, "w")], yukseklik=6)
        self.kapsam_tablosu.pack(fill="x")
        satirlar = test_kapsami()
        self.kapsam_tablosu.doldur([(u, d, "HAZIR" if var else "EKSİK") for u, d, var in satirlar],
                                   etiketler=["HAZIR" if var else "UYARI" for *_, var in satirlar])

        tani = Kart(self.icerik, "Modül tanılaması")
        tani.pack(fill="x", pady=(14, 0))
        self.tani_rozeti = Rozet(tani.baslik_sag, "BEKLIYOR", "Bekliyor")
        self.tani_rozeti.pack(side="right", padx=(8, 0))
        self.tani_dugmesi = ttk.Button(tani.baslik_sag, text="Tanılamayı yeniden çalıştır", style="Ikincil.TButton",
                                       command=self.tanilama)
        self.tani_dugmesi.pack(side="right")
        self.tani_tablosu = Tablo(tani.icerik, [
            ("durum", "Durum", 80, "w"), ("modul", "Modül", 230, "w"), ("uye", "Sorumlu", 70, "w"),
            ("kontrol", "Denetlenen", 230, "w"), ("sure", "ms", 60, "e"), ("detay", "Ayrıntı", 520, "w")],
            yukseklik=13, esnek="detay")
        self.tani_tablosu.pack(fill="x")

        eksik = Kart(self.icerik, "Eksik veya tamamlanması gereken işlevler",
                     "Tanılamadan otomatik üretilir; ekip üyelerine iletilecek liste.")
        eksik.pack(fill="x", pady=(14, 0))
        self.eksik_metni = MetinKutusu(eksik.icerik, yukseklik=8, sabit=False)
        self.eksik_metni.pack(fill="x")

        test = Kart(self.icerik, "Test paketi (pytest)")
        test.pack(fill="x", pady=(14, 0))
        self.test_dugmesi = ttk.Button(test.baslik_sag, text="Testleri çalıştır", style="Birincil.TButton",
                                       command=self.testler)
        self.test_dugmesi.pack(side="right")
        self.test_bandi = uyari_bandi(test.icerik)
        self.test_bandi.pack(fill="x")
        self.test_ciktisi = MetinKutusu(test.icerik, yukseklik=12)
        self.test_ciktisi.pack(fill="x", pady=(8, 0))
        self.app.abone("tanilama", self._tanilama_goster)
        if self.app.son_tanilama:
            self._tanilama_goster(self.app.son_tanilama)
        elif self.app.tanilama_suruyor:
            # Panonun başlangıç tanılaması sürüyor: ikinci kez çalıştırma, sonucu 'tanilama' olayıyla al
            self.tani_rozeti.ayarla("CALISIYOR", "Çalışıyor")
            self.tani_dugmesi.state(["disabled"])
        else:
            self.tanilama()

    def tanilama(self):
        self.tani_rozeti.ayarla("CALISIYOR", "Çalışıyor")
        self.tani_dugmesi.state(["disabled"])

        self.app.tanilama_suruyor = True

        def bitti(satirlar):
            self.app.tanilama_suruyor = False
            self.app.son_tanilama = satirlar
            self.app.yayinla("tanilama", satirlar)

        def hata(h, _iz):
            self.app.tanilama_suruyor = False
            self.tani_dugmesi.state(["!disabled"])
            self.tani_rozeti.ayarla("HATA", f"Hata: {h}")

        self.app.isci.calistir(ad.sistem_tanilamasi, self.app.veri, basarili=bitti, hata=hata)

    def _tanilama_goster(self, satirlar):
        self.tani_dugmesi.state(["!disabled"])
        self.tani_tablosu.doldur([(s["durum"], s["modul"], s["uye"], s["kontrol"], f"{s['sure_ms']:.1f}", s["detay"])
                                  for s in satirlar], etiketler=[s["durum"] for s in satirlar])
        hazir = sum(s["durum"] == "HAZIR" for s in satirlar)
        self.tani_rozeti.ayarla("HAZIR" if hazir == len(satirlar) else "UYARI", f"{hazir}/{len(satirlar)} hazır")
        maddeler = [f"• {s['uye']} — {s['modul']} [{s['durum']}]: {s['detay']}" for s in satirlar if s["durum"] != "HAZIR"]
        eksik_test = [f"{u} ({d})" for u, d, var in test_kapsami() if not var]
        if eksik_test:
            maddeler.append("• Ayrı test dosyası olmayan üyeler: " + ", ".join(eksik_test) +
                            " (bazı modüller dolaylı olarak diğer testlerde çalıştırılıyor).")
        self.eksik_metni.yaz("\n".join(maddeler) if maddeler else "Eksik işlev bulunmadı.")

    def testler(self, hedef: str = "tests"):
        self.test_dugmesi.state(["disabled"])
        bant_ayarla(self.test_bandi, f"pytest çalışıyor ({hedef})…", "bilgi")

        def bitti(deger):
            kod, cikti = deger
            self.test_dugmesi.state(["!disabled"])
            self.test_ciktisi.yaz(cikti)
            son = cikti.splitlines()[-1] if cikti else ""
            bant_ayarla(self.test_bandi, f"{'Başarılı' if kod == 0 else 'BAŞARISIZ'} — {son}", "basari" if kod == 0 else "hata")
            self.son_test = deger

        def hata(h, _iz):
            self.test_dugmesi.state(["!disabled"])
            bant_ayarla(self.test_bandi, f"pytest çalıştırılamadı: {h}. Kurulum: pip install pytest", "hata")
            self.son_test = (None, str(h))

        try:
            surec = testleri_baslat(hedef)
        except OSError as h:
            hata(h, "")
            return
        # Paylaşılan hesap işçisini meşgul etmemek için ayrı (daemon) bekleyici iş parçacığı
        self.app.alt_surecler.add(surec)

        def bekle():
            try:
                cikti, _ = surec.communicate(timeout=600)
            except subprocess.TimeoutExpired:
                surec.kill()
                cikti, _ = surec.communicate()
            self.app.alt_surecler.discard(surec)
            self.app.isci.ana_dongude(bitti, (surec.returncode, (cikti or "").strip()))

        threading.Thread(target=bekle, name="pytest", daemon=True).start()
