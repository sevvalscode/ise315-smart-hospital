"""1 — Kontrol paneli."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu.bilesenler import AdimGostergesi, Kart, MetrikKart, Rozet, Tablo
from src.arayuz.masaustu.is_akisi import ADIMLAR
from src.arayuz.masaustu.sayfalar.temel import Sayfa
from src.arayuz.masaustu.tema import RENK, YAZI


class PanoSayfasi(Sayfa):
    anahtar = "pano"
    simge = "▦"
    baslik = "Kontrol Paneli"
    alt_baslik = ("Beş yapay zekâ modülünün tek akışta birleştiği acil müdahale sistemi. "
                  "Tüm değerler ekip modüllerinin gerçek çıktılarıdır.")

    def olustur(self):
        v = self.app.veri
        metrikler = ttk.Frame(self.icerik)
        metrikler.pack(fill="x")
        dugum = sum(len(h["dugumler"]) for h in v["haritalar"].values())
        k = v["kaynaklar"]
        self.metrik_kartlari = [
            MetrikKart(metrikler, "Tıbbi kural", str(len(v["kurallar"])), "IF-THEN kural tabanı (Üye 8)"),
            MetrikKart(metrikler, "Örnek hasta", str(len(v["hastalar"])), "data/hastalar/ornek_hastalar.json"),
            MetrikKart(metrikler, "Hastane haritası", str(len(v["haritalar"])), f"toplam {dugum} düğüm, 3 kat"),
            MetrikKart(metrikler, "Boş kaynak", f"{k['bos_yogun_bakim_yatagi']} · {k['bos_ameliyathane']} · {k['hazir_cerrahi_ekip']}",
                       "yoğun bakım · ameliyathane · cerrahi ekip"),
            MetrikKart(metrikler, "Planlı vaka", str(len(v["planli_vakalar"])), "kaynak için rakip (MIN oyuncusu)"),
        ]
        for i, kart in enumerate(self.metrik_kartlari):
            kart.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            metrikler.columnconfigure(i, weight=1)

        akis = Kart(self.icerik, "Uçtan uca iş akışı",
                    "Senaryo → olgular → kural çıkarımı → bulanık aciliyet → Minimax/Alfa-Beta kaynak kararı → A* rota → açıklama")
        akis.pack(fill="x", pady=(14, 0))
        self.akis = AdimGostergesi(akis.icerik, ADIMLAR)
        self.akis.pack(fill="x")
        dugmeler = tk.Frame(akis.icerik, bg=RENK["beyaz"])
        dugmeler.pack(fill="x", pady=(8, 0))
        self.demo_dugmesi = ttk.Button(dugmeler, text="▶  Demo senaryosunu çalıştır", style="Tehlike.TButton",
                                       command=self.demo_calistir)
        self.demo_dugmesi.pack(side="left")
        self.son_sonuc = tk.Label(dugmeler, text="Henüz simülasyon çalıştırılmadı.", bg=RENK["beyaz"],
                                  fg=RENK["ikincil"], font=(YAZI, 10), anchor="w", justify="left", wraplength=850)
        self.son_sonuc.pack(side="left", padx=16)

        alt = ttk.Frame(self.icerik)
        alt.pack(fill="both", expand=True, pady=(14, 0))
        alt.columnconfigure(0, weight=3)
        alt.columnconfigure(1, weight=2)

        moduller = Kart(alt, "Modül durumu", "Her modül açılışta gerçek verilerle çalıştırılarak denetlenir.")
        moduller.grid(row=0, column=0, sticky="nsew")
        self.modul_tablosu = Tablo(moduller.icerik, [
            ("durum", "Durum", 90, "w"), ("modul", "Modül", 230, "w"), ("uye", "Sorumlu", 70, "w"),
            ("detay", "Ayrıntı", 420, "w")], yukseklik=13, esnek="detay")
        self.modul_tablosu.pack(fill="both", expand=True)
        self.tanilama_rozeti = Rozet(moduller.baslik_sag, "CALISIYOR", "Denetleniyor", )

        hizli = Kart(alt, "Bölümler")
        hizli.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.hizli_dugmeler = {}
        for sinif in self.app.sayfa_siniflari[1:]:
            d = ttk.Button(hizli.icerik, text=f"{sinif.simge}   {sinif.baslik}", style="Ikincil.TButton",
                           command=lambda a=sinif.anahtar: self.app.git(a))
            d.pack(fill="x", pady=3)
            self.hizli_dugmeler[sinif.anahtar] = d
        self.senaryo_bilgisi = tk.Label(hizli.icerik, text="", bg=RENK["beyaz"], fg=RENK["ikincil"],
                                        font=(YAZI, 9), justify="left", anchor="w", wraplength=380)
        self.senaryo_bilgisi.pack(fill="x", pady=(10, 0))
        self.app.abone("senaryo", self._senaryo_guncelle)
        self.app.abone("simulasyon", self._simulasyon_guncelle)
        self.app.abone("tanilama", self._tanilama_goster)
        self._senaryo_guncelle()
        self.tanilamayi_baslat()

    def tanilamayi_baslat(self):
        self.tanilama_rozeti.pack(side="right")
        self.tanilama_rozeti.ayarla("CALISIYOR", "Denetleniyor")
        self.app.tanilama_suruyor = True
        self.app.isci.calistir(ad.sistem_tanilamasi, self.app.veri,
                               basarili=self._tanilama_bitti, hata=self._tanilama_hatasi)

    def _tanilama_bitti(self, satirlar):
        self.app.tanilama_suruyor = False
        self.app.son_tanilama = satirlar
        self.app.yayinla("tanilama", satirlar)

    def _tanilama_goster(self, satirlar):
        self.modul_tablosu.doldur(
            [(f"{s['durum']}", s["modul"], s["uye"], s["detay"]) for s in satirlar],
            etiketler=[s["durum"] for s in satirlar])
        hazir = sum(1 for s in satirlar if s["durum"] == "HAZIR")
        sorunlu = len(satirlar) - hazir
        self.tanilama_rozeti.ayarla("HAZIR" if not sorunlu else "UYARI",
                                    f"{hazir}/{len(satirlar)} hazır" + (f" · {sorunlu} dikkat" if sorunlu else ""))

    def _tanilama_hatasi(self, hata, _iz):
        self.app.tanilama_suruyor = False
        self.tanilama_rozeti.ayarla("HATA", "Tanılama hatası")
        self.app.bildir(f"Tanılama çalıştırılamadı: {hata}", "hata")

    def _senaryo_guncelle(self):
        s = self.app.aktif_senaryo
        h = s["hasta"]
        self.senaryo_bilgisi.configure(text=(
            f"Aktif senaryo: {s['senaryo_id']}\n{s.get('aciklama', '')}\n"
            f"Hasta {h['hasta_id']} · {h.get('yas', '—')} yaş · konum {h['konum']}"))

    def _simulasyon_guncelle(self, sonuc):
        durumlar = {a["ad"]: a["durum"] for a in sonuc["adimlar"]}
        for i, adim in enumerate(ADIMLAR):
            self.akis.ayarla(i, durumlar.get(adim, "BEKLIYOR"))
        k = sonuc.get("kural") or {}
        r = sonuc.get("rota") or {}
        b = sonuc.get("bulanik") or {}
        parcalar = [f"Son simülasyon: {sonuc['senaryo']['senaryo_id']}"]
        if k.get("on_tani"):
            parcalar.append(f"ön tanı {k['on_tani']}")
        if b:
            parcalar.append(f"aciliyet {b['aciliyet_katsayisi']:.1f}")
        if r.get("birincil", {}).get("yol"):
            parcalar.append(f"rota {r['birincil']['maliyet']} dk → {r['hedef']}")
        self.son_sonuc.configure(text=" · ".join(parcalar), fg=RENK["metin"])

    def demo_calistir(self):
        sayfa = self.app.git("simulasyon")
        sayfa.kaynak.set("demo")
        sayfa.baslat()
