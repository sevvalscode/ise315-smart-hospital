"""5 — PEAS ajan mimarisi."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu.bilesenler import Kart, Tablo
from src.arayuz.masaustu.sayfalar.temel import Sayfa
from src.arayuz.masaustu.tema import RENK, YAZI

BOLUMLER = (
    ("P", "Performans ölçütü", "Ajanın başarısı neyle ölçülür?"),
    ("E", "Ortam", "Ajan hangi dünyada çalışır?"),
    ("A", "Eyleyiciler", "Ajan ortamı nasıl etkiler?"),
    ("S", "Algılayıcılar", "Ajan ortamı nasıl algılar?"),
)

MODUL_ESLEMESI = (
    ("Acil Müdahale Koordinatörü", "Algıla: hasta bulguları", "Modül 4 — kural tabanı + ileri zincirleme"),
    ("Acil Müdahale Koordinatörü", "Algıla: aciliyet derecesi", "Modül 5 — bulanık triyaj"),
    ("Acil Müdahale Koordinatörü", "Eyle: kaynak ayır", "Modül 3 — Minimax / Alfa-Beta"),
    ("Sedye/İlaç Robotu", "Eyle: hastayı taşı", "Modül 2 — A* rota (robot modunda merdiven kapalı)"),
)


class PeasSayfasi(Sayfa):
    anahtar = "peas"
    simge = "◈"
    baslik = "PEAS Ajan Mimarisi"
    alt_baslik = "Üye 2'nin peas.py fonksiyonlarından okunan iki ajanın PEAS tabloları ve ortam karakterizasyonu."

    def olustur(self):
        veri = ad.peas_verisi()
        self.ajan_kartlari = []
        for ajan in veri["ajanlar"]:
            kart = Kart(self.icerik, ajan["ajan_adi"])
            kart.pack(fill="x", pady=(0, 14))
            izgara = kart.icerik
            for i, (harf, ad_, soru) in enumerate(BOLUMLER):
                hucre = tk.Frame(izgara, bg=RENK["zemin"], highlightthickness=1, highlightbackground=RENK["kenar"])
                hucre.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
                izgara.columnconfigure(i, weight=1, uniform="peas")
                ust = tk.Frame(hucre, bg=RENK["zemin"])
                ust.pack(fill="x", padx=10, pady=(10, 4))
                tk.Label(ust, text=harf, bg=RENK["kirmizi"] if harf == "P" else RENK["lacivert"], fg=RENK["beyaz"],
                         font=(YAZI, 12, "bold"), width=2).pack(side="left")
                tk.Label(ust, text=ad_, bg=RENK["zemin"], fg=RENK["lacivert"], font=(YAZI, 10, "bold")).pack(
                    side="left", padx=8)
                tk.Label(hucre, text=soru, bg=RENK["zemin"], fg=RENK["ikincil"], font=(YAZI, 8, "italic"),
                         anchor="w").pack(fill="x", padx=10)
                for madde in ajan[harf]:
                    tk.Label(hucre, text=f"•  {madde}", bg=RENK["zemin"], fg=RENK["metin"], font=(YAZI, 9),
                             anchor="w", justify="left", wraplength=250).pack(fill="x", padx=10, pady=2)
                tk.Frame(hucre, bg=RENK["zemin"], height=8).pack()
            self.ajan_kartlari.append(kart)

        alt = ttk.Frame(self.icerik)
        alt.pack(fill="x")
        alt.columnconfigure(0, weight=1)
        alt.columnconfigure(1, weight=1)
        ortam = Kart(alt, "Ortam karakterizasyonu", "ortam_ozellikleri()")
        ortam.grid(row=0, column=0, sticky="nsew")
        self.ortam_tablosu = Tablo(ortam.icerik, [("ozellik", "Özellik", 200, "w"), ("deger", "Değer", 220, "w"),
                                                  ("ham", "Kod değeri", 180, "w")], yukseklik=5)
        self.ortam_tablosu.pack(fill="x")
        self.ortam_tablosu.doldur([
            (ad.ORTAM_ETIKETLERI.get(k, k), ad.ORTAM_DEGERLERI.get(v, v), v) for k, v in veri["ortam"].items()])
        esleme = Kart(alt, "Ajan eylemlerinin modüllere eşlenmesi", "Masaüstü iş akışında her ajan yeteneğini hangi modül sağlar?")
        esleme.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        tablo = Tablo(esleme.icerik, [("ajan", "Ajan", 190, "w"), ("islev", "İşlev", 170, "w"),
                                      ("modul", "Modül", 300, "w")], yukseklik=5, esnek="modul")
        tablo.pack(fill="x")
        tablo.doldur(MODUL_ESLEMESI)
