"""3 — Hastane haritası ve arama algoritmaları · 4 — Algoritma performans karşılaştırması."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu import grafikler
from src.arayuz.masaustu.bilesenler import GrafikAlani, Kart, Tablo
from src.arayuz.masaustu.harita_tuvali import HaritaTuvali
from src.arayuz.masaustu.sayfalar.temel import Sayfa, bant_ayarla, uyari_bandi
from src.arayuz.masaustu.tema import RENK, YAZI

TUMU = "Tümü (karşılaştır)"


class HaritaSayfasi(Sayfa):
    anahtar = "harita"
    simge = "⌖"
    baslik = "Hastane Haritası ve Arama"
    alt_baslik = ("Üye 2'nin çok katlı hastane grafı üzerinde Üye 3 (BFS, DFS, UCS) ve Üye 4 (Greedy, A*) "
                  "algoritmaları. Haritada sol tık başlangıcı, sağ tık hedefi seçer.")

    def olustur(self):
        kontrol = Kart(self.icerik)
        kontrol.pack(fill="x")
        f = kontrol.icerik
        self.harita_adi = tk.StringVar(value=self.app.aktif_senaryo["harita_adi"])
        self.baslangic = tk.StringVar()
        self.hedef = tk.StringVar()
        self.algoritma = tk.StringVar(value=TUMU)
        self.robot = tk.BooleanVar(value=False)
        alanlar = (
            ("Harita", ttk.Combobox(f, textvariable=self.harita_adi, state="readonly", width=10,
                                    values=list(self.app.veri["haritalar"]))),
            ("Başlangıç", ttk.Combobox(f, textvariable=self.baslangic, state="readonly", width=20)),
            ("Hedef", ttk.Combobox(f, textvariable=self.hedef, state="readonly", width=20)),
            ("Algoritma", ttk.Combobox(f, textvariable=self.algoritma, state="readonly", width=20,
                                       values=[TUMU, *ad.ALGORITMA_SIRASI])),
        )
        for i, (etiket, giris) in enumerate(alanlar):
            tk.Label(f, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=0, column=i, sticky="w", padx=(0, 12))
            giris.grid(row=1, column=i, sticky="w", padx=(0, 12))
        self.harita_kutusu, self.baslangic_kutusu, self.hedef_kutusu, _ = (g for _, g in alanlar)
        self.harita_kutusu.bind("<<ComboboxSelected>>", lambda _e: self.harita_degisti())
        self.robot_kutusu = ttk.Checkbutton(f, text="Sedye robotu modu (merdiven kapalı)", variable=self.robot,
                                            style="Kart.TCheckbutton", command=self._robot_degisti)
        self.robot_kutusu.grid(row=1, column=4, padx=(0, 12))
        self.bul_dugmesi = ttk.Button(f, text="Rotayı bul", style="Birincil.TButton", command=self.rota_bul)
        self.bul_dugmesi.grid(row=1, column=5, padx=(0, 8))
        self.canlandir_dugmesi = ttk.Button(f, text="▶ Canlandır", style="Ikincil.TButton", command=self.canlandir)
        self.canlandir_dugmesi.grid(row=1, column=6, padx=(0, 8))
        self.hasta_dugmesi = ttk.Button(f, text="Aktif hastanın konumu", style="Ikincil.TButton",
                                        command=self.aktif_hastadan)
        self.hasta_dugmesi.grid(row=1, column=7)

        harita_kart = Kart(self.icerik, "Kat planı")
        harita_kart.pack(fill="x", pady=(14, 0))
        self.tuval = HaritaTuvali(harita_kart.icerik, tiklama=self._tiklandi, yukseklik=500)
        self.tuval.pack(fill="x")
        self.bant = uyari_bandi(harita_kart.icerik)
        self.bant.pack(fill="x", pady=(8, 0))

        alt = ttk.Frame(self.icerik)
        alt.pack(fill="x", pady=(14, 0))
        alt.columnconfigure(0, weight=3)
        alt.columnconfigure(1, weight=2)
        sonuc_kart = Kart(alt, "Arama sonuçları")
        sonuc_kart.grid(row=0, column=0, sticky="nsew")
        self.tablo = Tablo(sonuc_kart.icerik, [
            ("alg", "Algoritma", 130, "w"), ("maliyet", "Maliyet (dk)", 90, "e"),
            ("dugum", "Genişletilen", 90, "e"), ("sure", "Süre (ms)", 80, "e"),
            ("adim", "Geçiş", 50, "e"), ("yol", "Yol", 420, "w")], yukseklik=6, esnek="yol")
        self.tablo.pack(fill="both", expand=True)
        self.tablo.agac.bind("<<TreeviewSelect>>", lambda _e: self._satir_secildi())
        grafik_kart = Kart(alt, "Karşılaştırma")
        grafik_kart.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.grafik = GrafikAlani(grafik_kart.icerik, 5.4, 2.6)
        self.grafik.pack(fill="both", expand=True)
        self.sonuclar = []
        self.harita_degisti()
        self.aktif_hastadan(hesapla=False)

    def goster(self):
        if not self.sonuclar and not self.app.isci.mesgul:
            self.rota_bul()

    # ---------------------------------------------------------------
    def _harita(self):
        return self.app.veri["haritalar"][self.harita_adi.get()]

    def harita_degisti(self):
        harita = self._harita()
        dugumler = sorted(harita["dugumler"])
        self.baslangic_kutusu.configure(values=dugumler)
        self.hedef_kutusu.configure(values=dugumler)
        if self.baslangic.get() not in harita["dugumler"]:
            self.baslangic.set(harita["birim_dugumleri"].get("ACIL_SERVIS", dugumler[0]))
        if self.hedef.get() not in harita["dugumler"]:
            self.hedef.set(harita["birim_dugumleri"].get("AMELIYATHANE", dugumler[-1]))
        self.tuval.harita_ayarla(harita, self.robot.get())
        self.tuval.isaretle(self.baslangic.get(), self.hedef.get())
        self.sonuclar = []
        self.tablo.doldur([])

    def _robot_degisti(self):
        self.tuval.robot_modu_ayarla(self.robot.get())

    def _tiklandi(self, dugum, tus):
        (self.baslangic if tus == "sol" else self.hedef).set(dugum)
        self.tuval.isaretle(self.baslangic.get(), self.hedef.get())
        bant_ayarla(self.bant, f"{'Başlangıç' if tus == 'sol' else 'Hedef'}: {dugum}", "bilgi")

    def aktif_hastadan(self, hesapla: bool = True):
        s = self.app.aktif_senaryo
        self.harita_adi.set(s["harita_adi"])
        self.harita_degisti()
        self.baslangic.set(s["hasta"]["konum"])
        if self.app.son_simulasyon and self.app.son_simulasyon.get("rota") and \
                self.app.son_simulasyon["senaryo"]["senaryo_id"] == s["senaryo_id"]:
            self.hedef.set(self.app.son_simulasyon["rota"]["hedef"])
        self.tuval.isaretle(self.baslangic.get(), self.hedef.get())
        if hesapla:
            self.rota_bul()

    def rota_bul(self):
        baslangic, hedef = self.baslangic.get(), self.hedef.get()
        if not baslangic or not hedef:
            bant_ayarla(self.bant, "Başlangıç ve hedef seçin.", "uyari")
            return
        algoritmalar = None if self.algoritma.get() == TUMU else [self.algoritma.get()]
        harita, robot = self._harita(), self.robot.get()

        def hesap():
            graf = ad.graf_olustur(harita, robot)
            return graf, ad.rota_ara(graf, baslangic, hedef, algoritmalar)

        self.bul_dugmesi.state(["disabled"])
        self.app.bildir(f"Aranıyor: {baslangic} → {hedef}")
        istek = (self.harita_adi.get(), baslangic, hedef, robot)
        self._son_istek = istek
        self.app.isci.calistir(hesap, basarili=lambda d: self._sonuc_geldi(d, istek), hata=self._hata)

    def _sonuc_geldi(self, deger, istek=None):
        self.bul_dugmesi.state(["!disabled"])
        guncel = (self.harita_adi.get(), self.baslangic.get(), self.hedef.get(), self.robot.get())
        if istek is not None and (istek != getattr(self, "_son_istek", istek) or istek != guncel):
            # Arama sürerken harita/başlangıç/hedef değişti: eski sonucu gösterme
            bant_ayarla(self.bant, "Seçim değiştiği için önceki arama sonucu gösterilmedi; 'Rotayı bul' ile yeniden arayın.",
                        "uyari")
            return
        graf, sonuclar = deger
        self.sonuclar = sonuclar
        self.tablo.doldur([
            (s["algoritma"], s["maliyet"], s["genisletilen_dugum"], f"{s['sure'] * 1000:.3f}",
             max(len(s["yol"]) - 1, 0) if s["yol"] else None, " → ".join(s["yol"]) or "yol yok")
            for s in sonuclar], kimlikler=[s["algoritma"] for s in sonuclar])
        birincil = next((s for s in sonuclar if s["algoritma"] == "A*"), sonuclar[0])
        self.tuval.yol_goster(birincil["yol"])
        self.grafik.ciz(grafikler.rota_grafigi, sonuclar)
        if not birincil["yol"]:
            neden = " Robot modunda merdiven geçişleri kapalı." if self.robot.get() else ""
            bant_ayarla(self.bant, f"{self.baslangic.get()} → {self.hedef.get()}: erişilebilir yol yok.{neden}", "uyari")
        else:
            optimum = min((s["maliyet"] for s in sonuclar if s["maliyet"] is not None), default=None)
            optimal_olmayan = [s["algoritma"] for s in sonuclar if s["maliyet"] not in (None, optimum)]
            ek = f" Optimal olmayan: {', '.join(optimal_olmayan)}." if optimal_olmayan else " Tüm algoritmalar aynı maliyeti buldu."
            bant_ayarla(self.bant, f"Haritada {birincil['algoritma']} yolu gösteriliyor: {birincil['maliyet']} dk, "
                                   f"{len(birincil['yol']) - 1} geçiş.{ek} Tablodan satır seçerek diğer yolları görün.", "basari")
        self.app.bildir("Arama tamamlandı.", "basari")

    def _satir_secildi(self):
        alg = self.tablo.secili()
        s = next((x for x in self.sonuclar if x["algoritma"] == alg), None)
        if s:
            self.tuval.yol_goster(s["yol"])

    def canlandir(self):
        if not self.tuval.canlandir():
            bant_ayarla(self.bant, "Canlandırmak için önce bir rota bulun.", "uyari")

    def _hata(self, hata, _iz):
        self.bul_dugmesi.state(["!disabled"])
        bant_ayarla(self.bant, f"Arama hatası: {hata}", "hata")
        self.app.bildir(f"Arama hatası: {hata}", "hata")


class PerformansSayfasi(Sayfa):
    anahtar = "performans"
    simge = "▤"
    baslik = "Algoritma Performans Karşılaştırması"
    alt_baslik = ("Üye 5'in tum_senaryolari_calistir() fonksiyonu: 3 harita × 3 başlangıç–hedef × 5 algoritma, "
                  "her biri N kez tekrarlanıp ortalama süre alınır. Değerler canlı ölçülür.")

    def olustur(self):
        kontrol = Kart(self.icerik)
        kontrol.pack(fill="x")
        f = kontrol.icerik
        tk.Label(f, text="Tekrar sayısı", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).pack(side="left")
        self.tekrar = tk.StringVar(value="20")
        ttk.Spinbox(f, from_=1, to=500, textvariable=self.tekrar, width=6).pack(side="left", padx=8)
        self.calistir_dugmesi = ttk.Button(f, text="Karşılaştırmayı çalıştır", style="Birincil.TButton",
                                           command=self.calistir)
        self.calistir_dugmesi.pack(side="left", padx=8)
        self.bant = uyari_bandi(f)
        self.bant.configure(bg=RENK["beyaz"])
        self.bant.pack(side="left", fill="x", expand=True, padx=8)

        grafik_kart = Kart(self.icerik, "Harita büyüklüğüne göre ortalamalar",
                           "Üç ölçü farklı birimlerde olduğundan ayrı panellerde gösterilir. Aynı veriler aşağıdaki tablodadır.")
        grafik_kart.pack(fill="x", pady=(14, 0))
        self.grafik = GrafikAlani(grafik_kart.icerik, 12, 3.6)
        self.grafik.pack(fill="x")

        tablolar = ttk.Notebook(self.icerik)
        tablolar.pack(fill="both", expand=True, pady=(14, 0))
        ozet_cerceve = ttk.Frame(tablolar, style="Kart.TFrame", padding=10)
        detay_cerceve = ttk.Frame(tablolar, style="Kart.TFrame", padding=10)
        tablolar.add(ozet_cerceve, text="Özet tablo")
        tablolar.add(detay_cerceve, text="Ayrıntılı sonuçlar")
        self.ozet_tablosu = Tablo(ozet_cerceve, [
            ("harita", "Harita", 80, "w"), ("alg", "Algoritma", 150, "w"), ("maliyet", "Ort. maliyet (dk)", 120, "e"),
            ("dugum", "Ort. düğüm", 100, "e"), ("sure", "Ort. süre (ms)", 110, "e"), ("n", "Senaryo", 70, "e")],
            yukseklik=15)
        self.ozet_tablosu.pack(fill="both", expand=True)
        self.detay_tablosu = Tablo(detay_cerceve, [
            ("harita", "Harita", 70, "w"), ("bas", "Başlangıç", 130, "w"), ("hedef", "Hedef", 130, "w"),
            ("alg", "Algoritma", 130, "w"), ("maliyet", "Maliyet", 70, "e"), ("dugum", "Düğüm", 60, "e"),
            ("sure", "Süre (ms)", 80, "e"), ("yol", "Yol", 400, "w")], yukseklik=15, esnek="yol")
        self.detay_tablosu.pack(fill="both", expand=True)
        self.ozet = []
        self.sonuclar = []

    def goster(self):
        if not self.sonuclar and not self.app.isci.mesgul:
            self.calistir()

    def calistir(self):
        try:
            tekrar = int(self.tekrar.get())
            if not 1 <= tekrar <= 500:
                raise ValueError
        except ValueError:
            bant_ayarla(self.bant, "Tekrar sayısı 1–500 arası tam sayı olmalıdır.", "hata")
            return
        self.calistir_dugmesi.state(["disabled"])
        bant_ayarla(self.bant, f"Ölçülüyor: 45 çalıştırma × {tekrar} tekrar…", "bilgi")
        self.app.isci.calistir(ad.performans_karsilastirmasi, tekrar, basarili=self._bitti, hata=self._hata)

    def _bitti(self, sonuclar):
        self.calistir_dugmesi.state(["!disabled"])
        self.sonuclar = sonuclar
        self.ozet = ad.performans_ozeti(sonuclar)
        self.ozet_tablosu.doldur([
            (grafikler.HARITA_ETIKETI[s["harita"]], s["algoritma"], f"{s['ortalama_maliyet']:.2f}",
             f"{s['ortalama_dugum']:.2f}", f"{s['ortalama_sure_ms']:.4f}", s["senaryo_sayisi"]) for s in self.ozet])
        self.detay_tablosu.doldur([
            (grafikler.HARITA_ETIKETI[s["harita"]], s["baslangic"], s["hedef"], s["algoritma"], s["maliyet"],
             s["genisletilen_dugum"], f"{s['ortalama_sure_ms']:.4f}", " → ".join(s["yol"])) for s in sonuclar])
        self.grafik.ciz(grafikler.performans_grafikleri, self.ozet)
        en_az = min(self.ozet, key=lambda s: (s["ortalama_dugum"], s["ortalama_maliyet"]))
        optimal_degil = sorted({s["algoritma"] for s in sonuclar
                                if s["maliyet"] != min(x["maliyet"] for x in sonuclar
                                                       if x["harita"] == s["harita"] and x["baslangic"] == s["baslangic"]
                                                       and x["hedef"] == s["hedef"])})
        bant_ayarla(self.bant, (
            f"{len(sonuclar)} sonuç, {len(sonuclar) * sonuclar[0]['tekrar']} çalıştırma. "
            f"En az düğüm: {en_az['algoritma']} ({grafikler.HARITA_ETIKETI[en_az['harita']]}). "
            + (f"Bazı senaryolarda optimal olmayan: {', '.join(optimal_degil)}." if optimal_degil
               else "Tüm algoritmalar tüm senaryolarda optimum maliyeti buldu.")), "basari")

    def _hata(self, hata, _iz):
        self.calistir_dugmesi.state(["!disabled"])
        bant_ayarla(self.bant, f"Karşılaştırma hatası: {hata}", "hata")
