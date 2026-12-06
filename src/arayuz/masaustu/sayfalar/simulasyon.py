"""9 — Uçtan uca acil durum simülasyonu."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import senaryo as sn
from src.arayuz.masaustu.bilesenler import AdimGostergesi, Kart, MetinKutusu, MetrikKart, Tablo
from src.arayuz.masaustu.harita_tuvali import HaritaTuvali
from src.arayuz.masaustu.is_akisi import ADIMLAR, acil_senaryo_calistir
from src.arayuz.masaustu.sayfalar.temel import Sayfa, bant_ayarla, uyari_bandi
from src.arayuz.masaustu.tema import RENK, YAZI


class SimulasyonSayfasi(Sayfa):
    anahtar = "simulasyon"
    simge = "▶"
    baslik = "Acil Durum Simülasyonu"
    alt_baslik = ("Senaryo → hasta olguları → kural çıkarımı → bulanık aciliyet → kaynak dağıtımı → rota → açıklama. "
                  "Her adım ilgili ekip modülünü gerçek girdilerle çağırır; arayüz hesap sırasında donmaz.")

    def olustur(self):
        kontrol = Kart(self.icerik)
        kontrol.pack(fill="x")
        f = kontrol.icerik
        self.kaynak = tk.StringVar(value="aktif")
        tk.Label(f, text="Senaryo", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(row=0, column=0, sticky="w")
        secenekler = tk.Frame(f, bg=RENK["beyaz"])
        secenekler.grid(row=1, column=0, sticky="w", padx=(0, 18))
        for deger, metin in (("aktif", "Aktif senaryo"), ("demo", "Demo (H001)"), ("rastgele", "Rastgele, tohum:")):
            ttk.Radiobutton(secenekler, text=metin, value=deger, variable=self.kaynak,
                            style="Kart.TRadiobutton").pack(side="left", padx=(0, 8))
        self.tohum = tk.StringVar(value="33")
        ttk.Entry(secenekler, textvariable=self.tohum, width=8).pack(side="left")
        tk.Label(f, text="Derinlik", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(row=0, column=1, sticky="w")
        self.derinlik = tk.StringVar(value="6")
        ttk.Spinbox(f, from_=1, to=12, textvariable=self.derinlik, width=5).grid(row=1, column=1, sticky="w", padx=(0, 18))
        self.robot = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text="Sedye robotu modu", variable=self.robot, style="Kart.TCheckbutton").grid(
            row=1, column=2, padx=(0, 18))
        self.baslat_dugmesi = ttk.Button(f, text="▶  Simülasyonu başlat", style="Tehlike.TButton", command=self.baslat)
        self.baslat_dugmesi.grid(row=1, column=3, padx=(0, 8))
        self.canlandir_dugmesi = ttk.Button(f, text="Rotayı canlandır", style="Ikincil.TButton", command=self.canlandir)
        self.canlandir_dugmesi.grid(row=1, column=4)

        adim_kart = Kart(self.icerik)
        adim_kart.pack(fill="x", pady=(14, 0))
        self.adimlar = AdimGostergesi(adim_kart.icerik, ADIMLAR)
        self.adimlar.pack(fill="x")
        self.bant = uyari_bandi(adim_kart.icerik)
        self.bant.pack(fill="x", pady=(6, 0))

        metrikler = ttk.Frame(self.icerik)
        metrikler.pack(fill="x", pady=(14, 0))
        self.m_tani = MetrikKart(metrikler, "Ön tanı (kural)")
        self.m_aciliyet = MetrikKart(metrikler, "Aciliyet (bulanık)")
        self.m_kaynak = MetrikKart(metrikler, "Kaynak kararı")
        self.m_rota = MetrikKart(metrikler, "Rota (A*)")
        for i, m in enumerate((self.m_tani, self.m_aciliyet, self.m_kaynak, self.m_rota)):
            m.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            metrikler.columnconfigure(i, weight=2 if i == 0 else 1)
        self.m_tani.deger.configure(font=(YAZI, 12, "bold"), wraplength=380)
        self.m_kaynak.deger.configure(font=(YAZI, 14, "bold"))

        harita_kart = Kart(self.icerik, "Hastanın rotası")
        harita_kart.pack(fill="x", pady=(14, 0))
        self.tuval = HaritaTuvali(harita_kart.icerik, yukseklik=460)
        self.tuval.pack(fill="x")

        defter = ttk.Notebook(self.icerik)
        defter.pack(fill="both", expand=True, pady=(14, 0))
        rapor = ttk.Frame(defter, style="Kart.TFrame", padding=10)
        adim_sekmesi = ttk.Frame(defter, style="Kart.TFrame", padding=10)
        defter.add(rapor, text="Karar raporu")
        defter.add(adim_sekmesi, text="Adım ayrıntıları")
        self.rapor = MetinKutusu(rapor, yukseklik=24)
        self.rapor.pack(fill="both", expand=True)
        self.adim_tablosu = Tablo(adim_sekmesi, [("sira", "#", 35, "e"), ("adim", "Adım", 150, "w"),
                                                 ("durum", "Durum", 90, "w"), ("sure", "Süre (ms)", 80, "e"),
                                                 ("ozet", "Özet", 650, "w")], yukseklik=8, esnek="ozet")
        self.adim_tablosu.pack(fill="both", expand=True)
        self.sonuc = None
        self.tuval.harita_ayarla(self.app.veri["haritalar"][self.app.aktif_senaryo["harita_adi"]])

    def _senaryo_sec(self):
        tur = self.kaynak.get()
        if tur == "demo":
            return sn.demo_senaryosu(self.app.veri)
        if tur == "rastgele":
            tohum = int(self.tohum.get()) if self.tohum.get().strip() else None
            return sn.rastgele_senaryo_uret(self.app.veri, tohum=tohum)
        return self.app.aktif_senaryo

    def baslat(self):
        if self.app.isci.mesgul and str(self.baslat_dugmesi["state"]) == "disabled":
            return
        try:
            senaryo = self._senaryo_sec()
            derinlik = int(self.derinlik.get())
            if not 1 <= derinlik <= 12:
                raise ValueError("derinlik 1–12 arasında olmalı")
        except ValueError as h:
            bant_ayarla(self.bant, f"Girdi hatası: {h}", "hata")
            return
        if senaryo is not self.app.aktif_senaryo:
            self.app.aktif_senaryo = senaryo
            senaryo = self.app.aktif_senaryo
        self.adimlar.sifirla()
        self.adim_tablosu.doldur([])
        self.rapor.yaz("")
        for m in (self.m_tani, self.m_aciliyet, self.m_kaynak, self.m_rota):
            m.ayarla("…", "")
        self.tuval.harita_ayarla(self.app.veri["haritalar"][senaryo["harita_adi"]], self.robot.get())
        self.tuval.isaretle(senaryo["hasta"]["konum"], None)
        bant_ayarla(self.bant, f"Çalışıyor: {senaryo['aciklama']}", "bilgi")
        self.baslat_dugmesi.state(["disabled"])
        isci = self.app.isci

        def ilerleme(sira, _ad, durum):
            isci.ana_dongude(self.adimlar.ayarla, sira, durum)

        isci.calistir(acil_senaryo_calistir, senaryo, self.app.veri, derinlik, self.robot.get(), ilerleme,
                      basarili=self._bitti, hata=self._hata)

    def _bitti(self, sonuc):
        self.sonuc = sonuc
        self.app.son_simulasyon = sonuc
        self.baslat_dugmesi.state(["!disabled"])
        for i, a in enumerate(sonuc["adimlar"]):
            self.adimlar.ayarla(i, a["durum"])
        self.adim_tablosu.doldur([(i + 1, a["ad"], a["durum"], f"{a['sure_ms']:.2f}", a["ozet"])
                                  for i, a in enumerate(sonuc["adimlar"])],
                                 etiketler=[a["durum"] for a in sonuc["adimlar"]])
        k, b, kd, r = (sonuc.get(x) for x in ("kural", "bulanik", "kaynak", "rota"))
        if k:
            self.m_tani.ayarla(k["on_tani"] or "Belirlenemedi",
                               f"risk {k['risk_seviyesi'] or '—'} · birim {k['onerilen_birim'] or '—'}",
                               RENK["kirmizi"] if k["risk_seviyesi"] == "YUKSEK" else None)
        if b and not b["gecerli"]:
            self.m_aciliyet.ayarla("—", "hesaplanamadı (kural kapsamı yok)", RENK["kirmizi"])
        elif b:
            self.m_aciliyet.ayarla(f"{b['aciliyet_katsayisi']:.2f}", f"{b['risk_seviyesi']} · {len(b['tetiklenen_kurallar'])} kural",
                                   RENK["kirmizi"] if b["aciliyet_katsayisi"] >= 60 else None)
        if kd:
            ab = kd["analiz"]["alfa_beta"]
            self.m_kaynak.ayarla("Ayrıldı" if kd["acil_kaynak_aldi"] else "Ayrılamadı",
                                 f"ilk hamle {ab['secilen_hamle'] or '—'} · %{kd['analiz']['tasarruf_yuzdesi']:.0f} budama",
                                 RENK["yesil"] if kd["acil_kaynak_aldi"] else RENK["amber"])
        else:
            self.m_kaynak.ayarla("—", "hesaplanmadı")
        if r and r["birincil"]["yol"]:
            self.m_rota.ayarla(f"{r['birincil']['maliyet']} dk", f"{r['baslangic']} → {r['hedef']}")
            self.tuval.isaretle(r["baslangic"], r["hedef"])
            self.tuval.yol_goster(r["birincil"]["yol"])
            self.tuval.canlandir()
        else:
            self.m_rota.ayarla("—", "rota yok" if r else "hesaplanmadı")
            self.tuval.yol_goster([])
        self.rapor.yaz(sonuc.get("aciklama", ""))
        sorunlu = [a for a in sonuc["adimlar"] if a["durum"] not in ("TAMAM",)]
        if sonuc["basarili"] and not sorunlu:
            bant_ayarla(self.bant, f"Simülasyon tamamlandı ({sonuc['toplam_sure_ms']:.1f} ms). Tüm adımlar başarılı.", "basari")
        elif sonuc["basarili"]:
            bant_ayarla(self.bant, "Simülasyon tamamlandı, dikkat gerektiren adımlar: " +
                        "; ".join(f"{a['ad']}: {a['ozet']}" for a in sorunlu), "uyari")
        else:
            bant_ayarla(self.bant, "Simülasyon uçtan uca tamamlanamadı: " +
                        "; ".join(f"{a['ad']} ({a['durum']}): {a['ozet']}" for a in sorunlu), "hata")
        self.app.yayinla("simulasyon", sonuc)
        self.app.bildir("Simülasyon tamamlandı.", "basari" if sonuc["basarili"] else "uyari")

    def _hata(self, hata, _iz):
        self.baslat_dugmesi.state(["!disabled"])
        bant_ayarla(self.bant, f"Simülasyon hatası: {type(hata).__name__}: {hata}", "hata")
        self.app.bildir(f"Simülasyon hatası: {hata}", "hata")

    def canlandir(self):
        if not self.tuval.canlandir():
            bant_ayarla(self.bant, "Canlandırılacak rota yok; önce simülasyonu çalıştırın.", "uyari")
