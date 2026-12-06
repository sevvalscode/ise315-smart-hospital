"""ISE315 Akıllı Hastane — üniversite demo paneli (tek pencere, Tkinter/ttk).

Bölümler:
  A  Senaryo ve kontroller      D  Arama algoritmaları karşılaştırması
  B  Hasta bilgileri            E  Grafik gösterim (harita/rota, karşılaştırma, Mamdani)
  C  Tıbbi sonuçlar             F  Çalışma günlüğü

Bu dosya algoritma içermez. Akış Üye 11'in `is_akisi.acil_senaryo_calistir()`
adaptörüyle yürür; o da ekip fonksiyonlarını (ileri_zincirleme,
bulanik_triyaj_hesapla, minimax_karar, alfa_beta_karar, budama_analizi,
bfs/dfs/ucs/greedy_best_first/a_yildiz) doğrudan çağırır. main.senaryo_calistir()
henüz boş olduğu için (Üye 1) bu adaptör kullanılır; durum günlükte belirtilir.
"""

from __future__ import annotations

import copy
import os
import random
import sys
import time
import tkinter as tk
from tkinter import ttk

from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui import grafikler
from src.arayuz.smart_hospital_gui import is_akisi as ia
from src.arayuz.smart_hospital_gui import senaryo as sn
from src.arayuz.smart_hospital_gui.arkaplan import ArkaplanIsci
from src.arayuz.smart_hospital_gui.bilesenler import GrafikAlani, HastaFormu, Kart, KaynakGirdisi, Tablo, kaydirilabilir
from src.arayuz.smart_hospital_gui.harita_tuvali import HaritaTuvali
from src.arayuz.smart_hospital_gui.tema import RENK, SABIT_YAZI, YAZI, olcek, stil_kur

PENCERE_BASLIGI = "Akıllı Hastane — ISE315 Demo Paneli"
DERINLIK = 6  # Minimax / Alfa-Beta arama derinliği
GUNLUK_RENK = {"bilgi": RENK["metin"], "basari": RENK["yesil"], "uyari": RENK["amber"], "hata": RENK["kirmizi"],
               "baslik": RENK["lacivert"]}
DURUM_SOZCUK = {ia.TAMAM: "BAŞARILI", ia.UYARI: "UYARI", ia.HATA: "HATA", ia.ATLANDI: "ATLANDI"}
DURUM_TUR = {ia.TAMAM: "basari", ia.UYARI: "uyari", ia.HATA: "hata", ia.ATLANDI: "uyari"}


def kosul_metni(kural: dict) -> str:
    baglac = " VE " if kural["kosul_birlestirme"] == "AND" else " VEYA "
    return baglac.join(f"{k['alan']} {k['operator']} {k['deger']}" for k in kural["kosullar"])


def risk_metni(risk) -> str:
    return {"DUSUK": "DÜŞÜK", "ORTA": "ORTA", "YUKSEK": "YÜKSEK", "KRITIK": "KRİTİK"}.get(risk, risk or "—")


class KucukHaritaTuvali(HaritaTuvali):
    """Dar panellerde (dizüstü ekran) üç katın da sığması için küçük alt sınırlar."""

    EN_AZ_GENISLIK = 360
    EN_AZ_YUKSEKLIK = 210


class UniversitePaneli(tk.Tk):
    def __init__(self, veri: dict | None = None, gizli: bool = False):
        super().__init__()
        if gizli:
            self.withdraw()
        self.title(PENCERE_BASLIGI)
        stil_kur(self)
        self.configure(bg=RENK["zemin"])
        o = olcek(self)
        en = min(int(1366 * o), self.winfo_screenwidth() - 40)
        boy = min(int(800 * o), self.winfo_screenheight() - 80)
        self.geometry(f"{en}x{boy}+10+10")
        self.minsize(min(int(1000 * o), en), min(int(620 * o), boy))
        if sys.platform == "win32" and not gizli:
            self.state("zoomed")

        self.veri = veri or ad.veri_yukle()
        self.isci = ArkaplanIsci(self, self._mesgul_degisti)
        self.senaryolar: dict = {}
        self.sonuc: dict | None = None
        self.toplu_sonuc: list | None = None
        self._rastgele_sayac = 0

        self._senaryolari_hazirla()
        self._arayuzu_kur()
        self.protocol("WM_DELETE_WINDOW", self.kapat)
        self.senaryo_secimi.set(next(iter(self.senaryolar)))
        self.senaryo_yukle()
        self.gunluk("Panel hazır. Veri: "
                    f"{len(self.veri['kurallar'])} kural, {len(self.veri['hastalar'])} örnek hasta, "
                    f"{len(self.veri['haritalar'])} harita, {len(self.veri['planli_vakalar'])} planlı vaka.", "bilgi")
        self.gunluk("Not: main.senaryo_calistir() (Üye 1) henüz boş; akış Üye 11 adaptörüyle "
                    "(is_akisi.acil_senaryo_calistir) ekip fonksiyonları doğrudan çağrılarak yürütülür.", "uyari")

    # ------------------------------------------------------------------ veri
    def _senaryolari_hazirla(self):
        self.senaryolar["Demo — H001, kalp krizi şüphesi (Büyük harita)"] = sn.demo_senaryosu(self.veri)
        for hasta in self.veri["hastalar"]:
            s = sn.ornek_hasta_senaryosu(self.veri, hasta["hasta_id"], ad.VARSAYILAN_HARITA)
            self.senaryolar[f"Örnek hasta {hasta['hasta_id']} — {hasta['yas']} yaş, {hasta['konum']}"] = s

    # ---------------------------------------------------------------- arayüz
    def _arayuzu_kur(self):
        o = olcek(self)
        dis = tk.Frame(self, bg=RENK["zemin"])
        dis.pack(fill="both", expand=True, padx=int(10 * o), pady=(int(8 * o), 0))

        # Başlık şeridi
        ust = tk.Frame(dis, bg=RENK["lacivert"])
        ust.pack(fill="x")
        tk.Label(ust, text="✚", bg=RENK["kirmizi"], fg="white", font=(YAZI, 14, "bold"), width=2).pack(
            side="left", padx=(8, 10), pady=6)
        tk.Label(ust, text="Akıllı Hastane — Otonom Acil Müdahale Sistemi", bg=RENK["lacivert"], fg="white",
                 font=(YAZI, 13, "bold")).pack(side="left")
        tk.Label(ust, text="ISE315 Yapay Zekâya Giriş · Üniversite demo paneli", bg=RENK["lacivert"],
                 fg="#C9D3E3", font=(YAZI, 9)).pack(side="right", padx=10)

        self._kontroller(dis)

        govde = ttk.Panedwindow(dis, orient="horizontal")
        govde.pack(fill="both", expand=True, pady=(int(8 * o), 0))

        # B — sol sütun (kaydırılabilir)
        sol_dis, sol = kaydirilabilir(govde)
        govde.add(sol_dis, weight=0)
        self._hasta_bolumu(sol)

        # C + F — orta sütun
        orta = ttk.Panedwindow(govde, orient="vertical")
        govde.add(orta, weight=1)
        self._sonuc_bolumu(orta)
        self._gunluk_bolumu(orta)

        # E + D — sağ sütun
        sag = ttk.Panedwindow(govde, orient="vertical")
        govde.add(sag, weight=1)
        self._grafik_bolumu(sag)
        self._arama_bolumu(sag)

        # Durum çubuğu
        alt = tk.Frame(self, bg=RENK["beyaz"], highlightthickness=1, highlightbackground=RENK["kenar"])
        alt.pack(fill="x", side="bottom", pady=(int(6 * o), 0))
        self.durum_etiketi = tk.Label(alt, text="Hazır.", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9),
                                      anchor="w")
        self.durum_etiketi.pack(side="left", fill="x", expand=True, padx=10, pady=3)
        self.ilerleme = ttk.Progressbar(alt, mode="indeterminate", length=int(160 * o))
        self.ilerleme.pack(side="right", padx=10, pady=3)
        # Kullanıcı bir ayırıcıyı sürükleyene kadar oranlar pencere boyutuna göre korunur
        self._elle_bolundu = False
        for pw in (govde, orta, sag):
            pw.bind("<ButtonRelease-1>", lambda _e: setattr(self, "_elle_bolundu", True), add="+")
        govde.bind("<Configure>", lambda _e: self.after_idle(self._ilk_bolme, govde, orta, sag), add="+")
        self.after(50, lambda: self._ilk_bolme(govde, orta, sag))

    def _ilk_bolme(self, govde, orta, sag):
        """Panel oranlarını pencere boyuna göre ayarlar (sol ≈ %22, orta ≈ %33, sağ ≈ %45)."""
        if self._elle_bolundu:
            return
        self.update_idletasks()
        en, boy = govde.winfo_width(), orta.winfo_height()
        if en > 300:
            govde.sashpos(0, int(en * 0.215))
            govde.sashpos(1, int(en * 0.545))
        if boy > 200:
            orta.sashpos(0, int(boy * 0.70))
            sag.sashpos(0, int(boy * 0.68))

    def _kontroller(self, ebeveyn):
        kart = Kart(ebeveyn, "A · Senaryo ve Kontroller", dolgu=10)
        kart.pack(fill="x", pady=(8, 0))
        satir = tk.Frame(kart.icerik, bg=RENK["beyaz"])
        satir.pack(fill="x")
        ttk.Label(satir, text="Senaryo", style="KartIkincil.TLabel").pack(side="left")
        self.senaryo_secimi = ttk.Combobox(satir, state="readonly", width=52, values=list(self.senaryolar))
        self.senaryo_secimi.pack(side="left", padx=(6, 14))
        self.senaryo_secimi.bind("<<ComboboxSelected>>", lambda _e: self.senaryo_yukle())
        self.rastgele_dugmesi = ttk.Button(satir, text="Rastgele Senaryo Üret", style="Ikincil.TButton",
                                           command=self.rastgele_uret)
        self.rastgele_dugmesi.pack(side="left", padx=(0, 6))
        self.calistir_dugmesi = ttk.Button(satir, text="▶  Senaryoyu Çalıştır", style="Tehlike.TButton",
                                           command=self.calistir)
        self.calistir_dugmesi.pack(side="left", padx=(0, 6))
        self.toplu_dugmesi = ttk.Button(satir, text="Tüm Senaryoları Test Et", style="Birincil.TButton",
                                        command=self.tumunu_test_et)
        self.toplu_dugmesi.pack(side="left")
        self.hata_etiketi = tk.Label(kart.icerik, text="", bg=RENK["beyaz"], fg=RENK["kirmizi"],
                                     font=(YAZI, 9, "bold"), justify="left", anchor="w")
        kart.icerik.bind("<Configure>", lambda e: self.hata_etiketi.configure(wraplength=max(300, e.width - 20)))

    def _hasta_bolumu(self, ebeveyn):
        kart = Kart(ebeveyn, "B · Hasta Bilgileri", dolgu=10)
        kart.pack(fill="both", expand=True, padx=(0, 6))
        ust = tk.Frame(kart.icerik, bg=RENK["beyaz"])
        ust.pack(fill="x")
        tk.Label(ust, text="Harita", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).pack(side="left")
        self.harita_secimi = ttk.Combobox(ust, state="readonly", width=10, values=list(ad.HARITA_DOSYALARI))
        self.harita_secimi.pack(side="left", padx=6)
        self.harita_secimi.bind("<<ComboboxSelected>>", lambda _e: self._harita_degisti())
        self.form = HastaFormu(kart.icerik)
        self.form.pack(fill="x", pady=(4, 0))
        self._formu_tek_sutuna_diz()
        tk.Label(kart.icerik, text="Boş bırakılan ölçüm 'bilinmiyor' (null) kabul edilir.", bg=RENK["beyaz"],
                 fg=RENK["gri"], font=(YAZI, 8), justify="left", wraplength=260).pack(anchor="w", pady=(4, 0))
        tk.Label(kart.icerik, text="Hastanedeki boş kaynaklar", bg=RENK["beyaz"], fg=RENK["lacivert"],
                 font=(YAZI, 9, "bold")).pack(anchor="w", pady=(12, 2))
        self.kaynak_girdisi = KaynakGirdisi(kart.icerik)
        self.kaynak_girdisi.pack(anchor="w")
        self._kaynaklari_alt_alta_diz()  # dar sütunda sayaçlar alt alta dursun

    def _formu_tek_sutuna_diz(self):
        """HastaFormu iki sütunludur; dar sol panelde her alan tek satıra (etiket · giriş · birim) dizilir."""
        f = self.form
        konum = {(int(w.grid_info()["row"]), int(w.grid_info()["column"])): w for w in f.grid_slaves()}
        n = len(ad.HASTA_ALANLARI)
        for i in range(n):
            sutun, r = (i % 2) * 3, i // 2
            konum[(r * 2, sutun)].grid_configure(row=i, column=0, pady=2, padx=(0, 8))
            konum[(r * 2 + 1, sutun)].grid_configure(row=i, column=1, pady=2, padx=(0, 4))
            konum[(r * 2 + 1, sutun)].configure(width=19 if ad.HASTA_ALANLARI[i][0] == "konum" else 12)
            konum[(r * 2 + 1, sutun + 1)].grid_configure(row=i, column=2, padx=(0, 0))
        r = (n + 1) // 2 * 2
        konum[(r, 0)].grid_configure(row=n, column=0, columnspan=3)
        cerceve = konum[(r + 1, 0)]
        cerceve.grid_configure(row=n + 1, column=0, columnspan=3)
        for w in cerceve.grid_slaves():
            c = int(w.grid_info()["column"])
            w.grid_configure(row=c // 2, column=c % 2, pady=2, sticky="w")
        f.columnconfigure(1, weight=1)

    def _kaynaklari_alt_alta_diz(self):
        widgets = sorted(self.kaynak_girdisi.grid_slaves(), key=lambda w: int(w.grid_info()["column"]))
        for w in widgets:
            sutun = int(w.grid_info()["column"])
            w.grid_configure(row=sutun // 2, column=sutun % 2, pady=2)

    def _sonuc_bolumu(self, ebeveyn):
        kart = Kart(ebeveyn, "C · Tıbbi Sonuçlar", dolgu=10)
        ebeveyn.add(kart, weight=3)
        ozet = tk.Frame(kart.icerik, bg=RENK["beyaz"])
        ozet.pack(fill="x")
        ozet.columnconfigure(1, weight=1)
        self.ozet: dict = {}
        for i, (anahtar, etiket) in enumerate((
                ("bulanik", "Bulanık triyaj (Mamdani)"), ("kural", "Kural tabanlı karar"),
                ("kaynak", "Kaynak dağıtımı"), ("rota", "Rota (A*)"))):
            tk.Label(ozet, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=i, column=0, sticky="nw", padx=(0, 10), pady=2)
            deger = tk.Label(ozet, text="—", bg=RENK["beyaz"], fg=RENK["metin"], font=(YAZI, 9, "bold"),
                             anchor="w", justify="left", wraplength=420)
            deger.grid(row=i, column=1, sticky="we", pady=2)
            self.ozet[anahtar] = deger
        ozet.bind("<Configure>", lambda e: [d.configure(wraplength=max(200, e.width - 190))
                                            for d in self.ozet.values()])

        self.sonuc_sekmeleri = ttk.Notebook(kart.icerik)
        self.sonuc_sekmeleri.pack(fill="both", expand=True, pady=(8, 0))
        s1 = tk.Frame(self.sonuc_sekmeleri, bg=RENK["beyaz"])
        self.kural_tablosu = Tablo(s1, [("sira", "#", 30, "center"), ("kural", "Kural", 52, "w"),
                                        ("oncelik", "Öncelik", 60, "center"), ("kosul", "EĞER (koşullar)", 280, "w"),
                                        ("sonuc", "İSE (ön tanı)", 230, "w"), ("risk", "Risk", 70, "center")],
                                   yukseklik=5, esnek="kosul")
        self.kural_tablosu.pack(fill="both", expand=True)
        self.sonuc_sekmeleri.add(s1, text="Ateşlenen kurallar")
        s2 = tk.Frame(self.sonuc_sekmeleri, bg=RENK["beyaz"])
        self.aciklama_kutusu = tk.Text(s2, height=6, wrap="word", font=(SABIT_YAZI, 9), relief="flat",
                                       bg=RENK["beyaz"], fg=RENK["metin"], padx=8, pady=6)
        kd = ttk.Scrollbar(s2, orient="vertical", command=self.aciklama_kutusu.yview)
        self.aciklama_kutusu.configure(yscrollcommand=kd.set, state="disabled")
        kd.pack(side="right", fill="y")
        self.aciklama_kutusu.pack(fill="both", expand=True)
        self.sonuc_sekmeleri.add(s2, text="Açıklama")
        s3 = tk.Frame(self.sonuc_sekmeleri, bg=RENK["beyaz"])
        self.oyun_tablosu = Tablo(s3, [("alg", "Algoritma", 80, "w"), ("hamle", "Seçilen hamle", 96, "center"),
                                       ("skor", "Kök skoru", 72, "e"), ("dugum", "Genişletilen", 84, "e"),
                                       ("sure", "Süre (ms)", 70, "e")], yukseklik=2)
        self.oyun_tablosu.pack(fill="x")
        self.budama_etiketi = tk.Label(s3, text="", bg=RENK["beyaz"], fg=RENK["metin"], font=(YAZI, 9),
                                       justify="left", anchor="w", wraplength=520)
        self.budama_etiketi.pack(fill="x", pady=(6, 0))
        self.sonuc_sekmeleri.add(s3, text="Minimax / Alfa-Beta")

    def _gunluk_bolumu(self, ebeveyn):
        kart = Kart(ebeveyn, "F · Çalışma Günlüğü", dolgu=8)
        ebeveyn.add(kart, weight=2)
        temizle = ttk.Button(kart.baslik_sag, text="Temizle", style="Ikincil.TButton",
                             command=lambda: self._gunluk_temizle())
        temizle.pack(side="right")
        self.gunluk_kutusu = tk.Text(kart.icerik, height=6, wrap="word", font=(SABIT_YAZI, 9), relief="flat",
                                     bg="#FAFBFC", padx=6, pady=4)
        kd = ttk.Scrollbar(kart.icerik, orient="vertical", command=self.gunluk_kutusu.yview)
        self.gunluk_kutusu.configure(yscrollcommand=kd.set, state="disabled")
        kd.pack(side="right", fill="y")
        self.gunluk_kutusu.pack(fill="both", expand=True)
        for tur, renk in GUNLUK_RENK.items():
            self.gunluk_kutusu.tag_configure(tur, foreground=renk)
        self.gunluk_kutusu.tag_configure("baslik", foreground=GUNLUK_RENK["baslik"], font=(SABIT_YAZI, 9, "bold"))

    def _grafik_bolumu(self, ebeveyn):
        kart = Kart(ebeveyn, "E · Grafik Gösterim", dolgu=8)
        ebeveyn.add(kart, weight=3)
        self.canlandir_dugmesi = ttk.Button(kart.baslik_sag, text="Rotayı canlandır", style="Ikincil.TButton",
                                            command=self.canlandir, state="disabled")
        self.canlandir_dugmesi.pack(side="right")
        self.grafik_sekmeleri = ttk.Notebook(kart.icerik)
        self.grafik_sekmeleri.pack(fill="both", expand=True)
        s1 = tk.Frame(self.grafik_sekmeleri, bg=RENK["beyaz"])
        self.gosterilen_yol_etiketi = tk.Label(s1, text="", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9),
                                               anchor="w")
        self.gosterilen_yol_etiketi.pack(fill="x")
        self.tuval = KucukHaritaTuvali(s1, yukseklik=260)
        self.tuval.pack(fill="both", expand=True)
        self.grafik_sekmeleri.add(s1, text="Harita ve rota")
        s2 = tk.Frame(self.grafik_sekmeleri, bg=RENK["beyaz"])
        self.karsilastirma_grafigi = GrafikAlani(s2, 6, 2.8)
        self.karsilastirma_grafigi.pack(fill="both", expand=True)
        self.grafik_sekmeleri.add(s2, text="Karşılaştırma")
        s3 = tk.Frame(self.grafik_sekmeleri, bg=RENK["beyaz"])
        self.bulanik_grafigi = GrafikAlani(s3, 6, 2.8)
        self.bulanik_grafigi.pack(fill="both", expand=True)
        self.grafik_sekmeleri.add(s3, text="Mamdani çıkışı")

    def _arama_bolumu(self, ebeveyn):
        kart = Kart(ebeveyn, "D · Arama Algoritmaları Karşılaştırması", dolgu=8)
        ebeveyn.add(kart, weight=2)
        self.arama_tablosu = Tablo(kart.icerik, [
            ("alg", "Algoritma", 112, "w"), ("maliyet", "Maliyet (dk)", 84, "e"),
            ("dugum", "Genişletilen", 84, "e"), ("sure", "Süre (ms)", 72, "e"), ("rota", "Rota", 420, "w")],
            yukseklik=5, esnek="rota")
        self.arama_tablosu.pack(fill="both", expand=True)
        self.arama_tablosu.agac.bind("<<TreeviewSelect>>", lambda _e: self._arama_satiri_secildi())

    # --------------------------------------------------------------- günlük
    def gunluk(self, metin: str, tur: str = "bilgi"):
        self.gunluk_kutusu.configure(state="normal")
        self.gunluk_kutusu.insert("end", f"[{time.strftime('%H:%M:%S')}] ", "bilgi")
        self.gunluk_kutusu.insert("end", metin + "\n", tur)
        self.gunluk_kutusu.see("end")
        self.gunluk_kutusu.configure(state="disabled")

    def gunluk_metni(self) -> str:
        return self.gunluk_kutusu.get("1.0", "end-1c")

    def _gunluk_temizle(self):
        self.gunluk_kutusu.configure(state="normal")
        self.gunluk_kutusu.delete("1.0", "end")
        self.gunluk_kutusu.configure(state="disabled")

    def _hata_goster(self, metin: str):
        self.hata_etiketi.configure(text=metin)
        if metin:
            self.hata_etiketi.pack(fill="x", pady=(6, 0))
        else:
            self.hata_etiketi.pack_forget()
        self.durum_etiketi.configure(text=metin.splitlines()[0] if metin else "Hazır.",
                                     fg=RENK["kirmizi"] if metin else RENK["ikincil"])

    # ------------------------------------------------------------- senaryo
    def senaryo_yukle(self):
        senaryo = self.senaryolar[self.senaryo_secimi.get()]
        self._taban = copy.deepcopy(senaryo)
        self.harita_secimi.set(senaryo["harita_adi"])
        self._konumlari_guncelle()
        self.form.yukle(senaryo["hasta"])
        self.kaynak_girdisi.yukle(senaryo["kaynaklar"])
        self._hata_goster("")
        harita = self.veri["haritalar"][senaryo["harita_adi"]]
        self.tuval.harita_ayarla(harita)
        self.tuval.isaretle(senaryo["hasta"]["konum"], None)
        self.tuval.yol_goster([])

    def _konumlari_guncelle(self):
        harita = self.veri["haritalar"][self.harita_secimi.get()]
        self.form.konumlari_ayarla(sn.hasta_konumlari(harita))

    def _harita_degisti(self):
        self._konumlari_guncelle()
        harita = self.veri["haritalar"][self.harita_secimi.get()]
        konum = self.form.alanlar["konum"][0]
        if konum.get() not in harita["dugumler"]:
            konum.set(sn.hasta_konumlari(harita)[0])
            self.gunluk(f"Konum yeni haritada yok; '{konum.get()}' seçildi.", "uyari")
        self.tuval.harita_ayarla(harita)
        self.tuval.isaretle(konum.get(), None)
        self.tuval.yol_goster([])

    def rastgele_uret(self, tohum: int | None = None):
        tohum = random.randrange(1, 10_000) if tohum is None else tohum
        senaryo = sn.rastgele_senaryo_uret(self.veri, tohum=tohum)
        self._rastgele_sayac += 1
        etiket = f"Rastgele #{self._rastgele_sayac} — {senaryo['profil']}, {senaryo['harita_adi']} harita (tohum {tohum})"
        self.senaryolar[etiket] = senaryo
        self.senaryo_secimi.configure(values=list(self.senaryolar))
        self.senaryo_secimi.set(etiket)
        self.senaryo_yukle()
        self.gunluk(f"Rastgele senaryo üretildi: {senaryo['aciklama']} Hasta {senaryo['hasta']['konum']} konumunda.",
                    "bilgi")
        return senaryo

    def formdan_senaryo(self) -> dict:
        """Formu okuyup doğrular; hata varsa anlaşılır ValueError yükseltir."""
        hasta = self.form.oku()
        kaynaklar = self.kaynak_girdisi.oku()
        senaryo = copy.deepcopy(self._taban)
        harita_adi = self.harita_secimi.get()
        degisti = (hasta != senaryo["hasta"] or kaynaklar != senaryo["kaynaklar"]
                   or harita_adi != senaryo["harita_adi"])
        senaryo.update(hasta=hasta, kaynaklar=kaynaklar, harita_adi=harita_adi)
        if degisti:
            senaryo["senaryo_id"] = f"{senaryo['senaryo_id']}-DUZENLENDI"
            senaryo["tur"] = "manuel"
        ad.dogrula_kaynaklar_ve_vakalar(kaynaklar, senaryo["planli_vakalar"])
        senaryo["_uyarilar"] = ad.hasta_dogrula(hasta, self.veri["haritalar"][harita_adi], self.veri)
        return senaryo

    # ----------------------------------------------------------- çalıştır
    def calistir(self):
        if self.isci.mesgul:
            return False
        try:
            senaryo = self.formdan_senaryo()
        except (ValueError, KeyError) as hata:
            mesaj = str(hata).strip("'\"")
            self._hata_goster("Girdi hatası — lütfen düzeltin: " + mesaj.replace("\n", " · "))
            self.gunluk("Girdi hatası, senaryo çalıştırılmadı: " + mesaj.replace("\n", "; "), "hata")
            return False
        self._hata_goster("")
        uyarilar = senaryo.pop("_uyarilar")
        self.gunluk(f"━━ Senaryo başladı: {senaryo['senaryo_id']} · hasta {senaryo['hasta']['hasta_id']} · "
                    f"{senaryo['harita_adi']} harita · derinlik {DERINLIK}", "baslik")
        for u in uyarilar:
            self.gunluk("Uyarı: " + u, "uyari")
        self.tuval.animasyonu_durdur()

        def ilerleme(sira, adim, durum):
            self.isci.ana_dongude(self._adim_bildir, sira, adim, durum)

        self.isci.calistir(ia.acil_senaryo_calistir, senaryo, self.veri, DERINLIK, False, ilerleme,
                           basarili=self._bitti, hata=self._calisma_hatasi)
        return True

    def _adim_bildir(self, sira, adim, durum):
        if durum == "CALISIYOR":
            self.durum_etiketi.configure(text=f"Çalışıyor: {sira + 1}/7 {adim}…", fg=RENK["ikincil"])

    def _calisma_hatasi(self, hata, iz):
        self.gunluk(f"Beklenmeyen hata: {type(hata).__name__}: {hata}", "hata")
        self._hata_goster(f"Beklenmeyen hata: {hata}")
        print(iz, file=sys.stderr)

    def _bitti(self, sonuc: dict):
        self.sonuc = sonuc
        modul = {"Senaryo": "Senaryo", "Hasta olguları": "Hasta olguları (veri sözleşmesi)",
                 "Kural çıkarımı": "Modül 4 · Kural çıkarımı", "Bulanık aciliyet": "Modül 5 · Bulanık triyaj",
                 "Kaynak dağıtımı": "Modül 3 · Minimax / Alfa-Beta", "Rota arama": "Modül 2 · Rota arama",
                 "Açıklama": "Açıklama raporu"}
        for adim in sonuc["adimlar"]:
            self.gunluk(f"{modul.get(adim['ad'], adim['ad'])}: {DURUM_SOZCUK[adim['durum']]} — {adim['ozet']} "
                        f"({adim['sure_ms']:.1f} ms)", DURUM_TUR[adim["durum"]])
        self._sonuclari_goster(sonuc)
        if sonuc["basarili"]:
            k, r = sonuc["kural"], sonuc.get("rota", {}).get("birincil", {})
            self.gunluk(f"━━ Senaryo tamamlandı ({sonuc['toplam_sure_ms']:.0f} ms): {k['on_tani']} → "
                        f"{k['onerilen_birim']}, aciliyet {sonuc['bulanik']['aciliyet_katsayisi']:.2f}, "
                        f"rota {r.get('maliyet', '—')} dk.", "basari")
            self.durum_etiketi.configure(text="Senaryo tamamlandı.", fg=RENK["yesil"])
        else:
            self.gunluk("━━ Senaryo tamamlanamadı: uçtan uca karar verilemedi (ayrıntılar yukarıda).", "hata")
            self.durum_etiketi.configure(text="Senaryo tamamlanamadı — günlüğe bakın.", fg=RENK["kirmizi"])

    # ------------------------------------------------------------ gösterim
    def _sonuclari_goster(self, sonuc: dict):
        b, k, kd, r = sonuc.get("bulanik"), sonuc.get("kural"), sonuc.get("kaynak"), sonuc.get("rota")
        if b and not b["gecerli"]:
            self.ozet["bulanik"].configure(text=f"HESAPLANAMADI — {b['gecersiz_neden']}.", fg=RENK["kirmizi"])
            self.bulanik_grafigi.ciz(grafikler.bulanik_cikis_grafigi, b)
        elif b:
            metin = f"{b['aciliyet_katsayisi']:.2f} / 100 · {risk_metni(b['risk_seviyesi'])}"
            if b["eksik_girdiler"]:
                metin += f"  · bilinmeyen: {', '.join(b['eksik_girdiler'])}"
            self.ozet["bulanik"].configure(text=metin, fg=RENK["metin"])
            self.bulanik_grafigi.ciz(grafikler.bulanik_cikis_grafigi, b)
        else:
            self.ozet["bulanik"].configure(text="hesaplanamadı")
            self.bulanik_grafigi.bos_mesaj("Bulanık triyaj çalışmadı.")
        if k:
            if k["on_tani"]:
                self.ozet["kural"].configure(text=f"{k['on_tani']} → {k['onerilen_birim']} "
                                                  f"(risk {risk_metni(k['risk_seviyesi'])}, kural {k['secilen_kural_id']})")
            else:
                self.ozet["kural"].configure(text="Hiçbir kural ateşlenmedi (yetersiz veya bilinmeyen kanıt).")
            self.kural_tablosu.doldur(
                [(i + 1, kr["kural_id"], kr["oncelik"], kosul_metni(kr), kr["sonuc_on_tani"],
                  risk_metni(kr["risk_seviyesi"])) for i, kr in enumerate(k["ateslenen_detay"])],
                etiketler=["vurgu" if kr["kural_id"] == k["secilen_kural_id"] else None for kr in k["ateslenen_detay"]])
            self._aciklama_yaz(k["aciklama"])
        else:
            self.ozet["kural"].configure(text="hesaplanamadı")
            self.kural_tablosu.doldur([])
            self._aciklama_yaz("")
        if kd:
            an = kd["analiz"]
            self.ozet["kaynak"].configure(text=kd["yorum"])
            self.oyun_tablosu.doldur([
                ("Minimax", an["minimax"]["secilen_hamle"] or "—", f"{an['minimax']['minimax_skoru']:.2f}",
                 an["minimax"]["genisletilen_dugum"], f"{an['minimax']['sure_ms']:.3f}"),
                ("Alfa-Beta", an["alfa_beta"]["secilen_hamle"] or "—", f"{an['alfa_beta']['minimax_skoru']:.2f}",
                 an["alfa_beta"]["genisletilen_dugum"], f"{an['alfa_beta']['sure_ms']:.3f}")])
            self.budama_etiketi.configure(text=(
                f"Derinlik {an['derinlik']}: Alfa-Beta {an['budanan_dugum']} düğümü budadı "
                f"(%{an['tasarruf_yuzdesi']:.1f} tasarruf). Kararlar "
                f"{'aynı ✓' if kd['uyum'] else 'FARKLI ✗'}. Optimal oyun akışı: "
                + (", ".join(f"{o}→{h}" for o, h in kd["oyun"]["atananlar"]) or "atama yok")
                + f" · son fayda {kd['oyun']['son_fayda']:.2f}"))
        else:
            neden = next((a["ozet"] for a in sonuc["adimlar"] if a["ad"] == "Kaynak dağıtımı"), "")
            self.ozet["kaynak"].configure(text=f"hesaplanmadı — {neden}" if neden else "hesaplanamadı")
            self.oyun_tablosu.doldur([])
            self.budama_etiketi.configure(text="")
        hasta = sonuc["senaryo"]["hasta"]
        if "harita" in sonuc:
            self.tuval.harita_ayarla(sonuc["harita"])
        if r:
            bir = r["birincil"]
            self.ozet["rota"].configure(text=(f"{r['baslangic']} → {r['hedef']} · {bir['maliyet']} dk · "
                                              f"{len(bir['yol']) - 1} geçiş"
                                              + (" · UCS ile optimal ✓" if r["optimal_dogrulandi"] else ""))
                                        if bir["yol"] else f"{r['baslangic']} → {r['hedef']}: yol bulunamadı")
            self.arama_tablosu.doldur(
                [(s["algoritma"], s["maliyet"] if s["yol"] else "—", s["genisletilen_dugum"],
                  f"{s['sure'] * 1000:.3f}", " → ".join(s["yol"]) or "yol yok") for s in r["sonuclar"]],
                kimlikler=[s["algoritma"] for s in r["sonuclar"]])
            self.tuval.isaretle(r["baslangic"], r["hedef"])
            self._yolu_goster("A*")
            self.karsilastirma_grafigi.ciz(grafikler.rota_grafigi, r["sonuclar"])
            self.canlandir_dugmesi.state(["!disabled"] if bir["yol"] else ["disabled"])
        else:
            self.ozet["rota"].configure(text="hesaplanmadı (hedef birim belirlenemedi)")
            self.arama_tablosu.doldur([])
            self.tuval.isaretle(hasta.get("konum"), None)
            self.tuval.yol_goster([])
            self.gosterilen_yol_etiketi.configure(text="")
            self.karsilastirma_grafigi.bos_mesaj("Rota hesaplanmadı.")
            self.canlandir_dugmesi.state(["disabled"])

    def _aciklama_yaz(self, metin: str):
        self.aciklama_kutusu.configure(state="normal")
        self.aciklama_kutusu.delete("1.0", "end")
        self.aciklama_kutusu.insert("1.0", metin)
        self.aciklama_kutusu.configure(state="disabled")

    def _yolu_goster(self, algoritma: str):
        if not self.sonuc or "rota" not in self.sonuc:
            return
        s = next((x for x in self.sonuc["rota"]["sonuclar"] if x["algoritma"] == algoritma), None)
        if s is None:
            return
        self.tuval.animasyonu_durdur()
        self.tuval.yol_goster(s["yol"])
        self.gosterilen_yol_etiketi.configure(
            text=f"Gösterilen: {algoritma} · {s['maliyet']} dk · {len(s['yol']) - 1} adım" if s["yol"]
            else f"Gösterilen: {algoritma} · yol yok")

    def _arama_satiri_secildi(self):
        secili = self.arama_tablosu.secili()
        if secili:
            self._yolu_goster(secili)

    def canlandir(self):
        self.grafik_sekmeleri.select(0)
        self.tuval.canlandir()

    # ---------------------------------------------------------- toplu test
    def tumunu_test_et(self):
        if self.isci.mesgul:
            return False
        senaryolar = [(ad_, copy.deepcopy(s)) for ad_, s in self.senaryolar.items()]
        self.gunluk(f"━━ Toplu test başladı: {len(senaryolar)} senaryo, derinlik {DERINLIK}", "baslik")

        def calis():
            satirlar = []
            for i, (ad_, s) in enumerate(senaryolar, 1):
                try:
                    r = ia.acil_senaryo_calistir(s, self.veri, DERINLIK)
                    hata = None
                except Exception as h:  # beklenmeyen hata da raporlanır
                    r, hata = None, f"{type(h).__name__}: {h}"
                satirlar.append((ad_, r, hata))
                self.isci.ana_dongude(self._toplu_satir, i, len(senaryolar), ad_, r, hata)
            return satirlar

        self.isci.calistir(calis, basarili=self._toplu_bitti, hata=self._calisma_hatasi)
        return True

    def _toplu_satir(self, i, n, ad_, r, hata):
        if hata:
            self.gunluk(f"[{i}/{n}] {ad_}: HATA — {hata}", "hata")
            return
        k, b = r.get("kural") or {}, r.get("bulanik") or {}
        rota = (r.get("rota") or {}).get("birincil") or {}
        sorunlu = [a["ad"] for a in r["adimlar"] if a["durum"] != ia.TAMAM]
        tur = "basari" if r["basarili"] and not sorunlu else ("uyari" if r["basarili"] else "hata")
        self.gunluk(
            f"[{i}/{n}] {ad_.split(' — ')[0]}: {k.get('on_tani') or 'kural ateşlenmedi'} · "
            + (f"aciliyet {b['aciliyet_katsayisi']:.2f}" if b.get("gecerli") else "aciliyet HESAPLANAMADI")
            + f" · birim {k.get('onerilen_birim') or '—'} · "
            f"rota {rota.get('maliyet', '—')} dk · {'BAŞARILI' if r['basarili'] else 'TAMAMLANAMADI'}"
            + (f" (uyarı/atlanan: {', '.join(sorunlu)})" if sorunlu else ""), tur)

    def _toplu_bitti(self, satirlar):
        self.toplu_sonuc = satirlar
        basarili = sum(1 for _, r, h in satirlar if r and r["basarili"])
        hatali = sum(1 for _, r, h in satirlar if h or any(a["durum"] == ia.HATA for a in r["adimlar"]))
        self.gunluk(f"━━ Toplu test bitti: {basarili}/{len(satirlar)} senaryo uçtan uca tamamlandı, "
                    f"{hatali} çalışma hatası.", "basari" if hatali == 0 else "hata")
        self.durum_etiketi.configure(text=f"Toplu test: {basarili}/{len(satirlar)} tamamlandı.",
                                     fg=RENK["yesil"] if hatali == 0 else RENK["kirmizi"])

    # --------------------------------------------------------------- diğer
    def _mesgul_degisti(self, mesgul: bool):
        for d in (self.calistir_dugmesi, self.toplu_dugmesi, self.rastgele_dugmesi):
            d.state(["disabled"] if mesgul else ["!disabled"])
        if mesgul:
            self.ilerleme.start(12)
        else:
            self.ilerleme.stop()

    def kapat(self):
        self.tuval.animasyonu_durdur()
        self.isci.kapat()
        self.destroy()


def baslat() -> None:
    """Paneli proje kökünde başlatır."""
    os.chdir(ad.PROJE_KOKU)
    if str(ad.PROJE_KOKU) not in sys.path:
        sys.path.insert(0, str(ad.PROJE_KOKU))
    if sys.platform == "win32":
        try:  # yüksek DPI ekranlarda net yazı
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    try:
        veri = ad.veri_yukle()
    except Exception as hata:
        from tkinter import messagebox

        kok = tk.Tk()
        kok.withdraw()
        messagebox.showerror(PENCERE_BASLIGI, f"Veri dosyaları yüklenemedi:\n\n{type(hata).__name__}: {hata}")
        kok.destroy()
        raise SystemExit(1) from hata
    UniversitePaneli(veri).mainloop()
