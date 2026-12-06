"""6 — Kural tabanlı karar destek · 7 — Bulanık triyaj · 8 — Minimax/Alfa-Beta kaynak dağıtımı."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu import grafikler
from src.arayuz.masaustu.bilesenler import GrafikAlani, Kart, KaynakGirdisi, MetinKutusu, MetrikKart, Tablo
from src.arayuz.masaustu.sayfalar.temel import Sayfa, bant_ayarla, uyari_bandi
from src.arayuz.masaustu.tema import RENK, YAZI


def hasta_ozeti(h: dict) -> str:
    def d(v, birim=""):
        if v is None:
            return "bilinmiyor"
        if isinstance(v, bool):
            return "evet" if v else "hayır"
        return f"{v}{birim}"

    t = h.get("tahlil", {})
    return (f"{h['hasta_id']} · {d(h.get('yas'))} yaş · ateş {d(h.get('ates'), ' °C')} · nabız {d(h.get('nabiz'))} · "
            f"TA {d(h.get('tansiyon_buyuk'))}/{d(h.get('tansiyon_kucuk'))} · göğüs ağrısı {d(h.get('gogus_agrisi'))} · "
            f"ağrı {d(h.get('agri_seviyesi'))}/10 · troponin yüksek {d(t.get('troponin_yuksek'))} · "
            f"lökosit {d(t.get('lokosit'))}")


class _HastaliSayfa(Sayfa):
    """Aktif senaryodaki hasta üzerinde çalışan sayfalar için ortak üst kart."""

    calistir_metni = "Hesapla"

    def hasta_karti(self):
        kart = Kart(self.icerik, "Aktif hasta")
        kart.pack(fill="x")
        self.hasta_etiketi = tk.Label(kart.icerik, text="", bg=RENK["beyaz"], fg=RENK["metin"], font=(YAZI, 10),
                                      anchor="w", justify="left", wraplength=1000)
        self.hasta_etiketi.pack(fill="x")
        satir = tk.Frame(kart.icerik, bg=RENK["beyaz"])
        satir.pack(fill="x", pady=(10, 0))
        self.calistir_dugmesi = ttk.Button(satir, text=self.calistir_metni, style="Birincil.TButton",
                                           command=self.calistir)
        self.calistir_dugmesi.pack(side="left")
        self.duzenle_dugmesi = ttk.Button(satir, text="Hastayı düzenle / değiştir", style="Ikincil.TButton",
                                          command=lambda: self.app.git("hasta"))
        self.duzenle_dugmesi.pack(side="left", padx=8)
        self.bant = uyari_bandi(kart.icerik)
        self.bant.pack(fill="x", pady=(10, 0))
        self._son_senaryo = None
        self.app.abone("senaryo", self._hasta_guncelle)
        self._hasta_guncelle()

    def _hasta_guncelle(self):
        self.hasta_etiketi.configure(text=hasta_ozeti(self.app.aktif_senaryo["hasta"]))

    def goster(self):
        if self._son_senaryo != self.app.aktif_senaryo["senaryo_id"] or self._son_hasta() != self.app.aktif_senaryo["hasta"]:
            self.calistir()

    def _son_hasta(self):
        return getattr(self, "_hesaplanan_hasta", None)

    def _basla(self):
        self._son_senaryo = self.app.aktif_senaryo["senaryo_id"]
        self._hesaplanan_hasta = self.app.aktif_senaryo["hasta"]
        self.calistir_dugmesi.state(["disabled"])

    def _hata(self, hata, _iz):
        self.calistir_dugmesi.state(["!disabled"])
        bant_ayarla(self.bant, f"Hata: {type(hata).__name__}: {hata}", "hata")
        self.app.bildir(f"Hata: {hata}", "hata")


# ===========================================================================
class KuralSayfasi(_HastaliSayfa):
    anahtar = "kural"
    simge = "⚖"
    baslik = "Kural Tabanlı Karar Destek"
    alt_baslik = ("Üye 8'in IF-THEN kural tabanı ve Üye 9'un üç değerli (doğru/yanlış/bilinmiyor) ileri zincirleme "
                  "motoru. 'Neden bu karar?' açıklaması doğrudan karar_aciklamasi() çıktısıdır.")
    calistir_metni = "Çıkarımı çalıştır"

    def olustur(self):
        self.hasta_karti()
        metrikler = ttk.Frame(self.icerik)
        metrikler.pack(fill="x", pady=(14, 0))
        self.m_tani = MetrikKart(metrikler, "Ön tanı")
        self.m_risk = MetrikKart(metrikler, "Risk seviyesi")
        self.m_birim = MetrikKart(metrikler, "Önerilen birim")
        self.m_kural = MetrikKart(metrikler, "Ateşlenen kural")
        for i, m in enumerate((self.m_tani, self.m_risk, self.m_birim, self.m_kural)):
            m.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            metrikler.columnconfigure(i, weight=3 if i == 0 else 1)
        self.m_tani.deger.configure(font=(YAZI, 13, "bold"), wraplength=420)

        defter = ttk.Notebook(self.icerik)
        defter.pack(fill="both", expand=True, pady=(14, 0))
        self.defter = defter
        sekmeler = {}
        for ad_ in ("Ateşlenen kurallar", "Açıklama (neden?)", "Eksik kanıt", "Kural tabanı"):
            c = ttk.Frame(defter, style="Kart.TFrame", padding=10)
            defter.add(c, text=ad_)
            sekmeler[ad_] = c
        self.ateslenen_tablosu = Tablo(sekmeler["Ateşlenen kurallar"], [
            ("sira", "#", 35, "e"), ("kural", "Kural", 55, "w"), ("onc", "Öncelik", 60, "e"),
            ("birl", "Bağlaç", 55, "w"), ("kosul", "Koşullar", 380, "w"), ("sonuc", "Sonuç (türetilen olgu)", 290, "w"),
            ("risk", "Risk", 70, "w"), ("birim", "Birim", 110, "w")], yukseklik=10, esnek="kosul")
        self.ateslenen_tablosu.pack(fill="both", expand=True)
        tk.Label(sekmeler["Ateşlenen kurallar"], text="Kırmızı satır: ana karar olarak seçilen kural (en yüksek risk → "
                 "en küçük öncelik → en fazla koşul).", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).pack(
            anchor="w", pady=(6, 0))
        self.aciklama = MetinKutusu(sekmeler["Açıklama (neden?)"], yukseklik=22)
        self.aciklama.pack(fill="both", expand=True)
        self.eksik_tablosu = Tablo(sekmeler["Eksik kanıt"], [
            ("alan", "Bilinmeyen alan", 160, "w"), ("kural", "Kural", 70, "w"), ("tani", "Bilinseydi olası ön tanı", 380, "w"),
            ("risk", "Risk", 80, "w")], yukseklik=10, esnek="tani")
        self.eksik_tablosu.pack(fill="both", expand=True)
        self.taban_tablosu = Tablo(sekmeler["Kural tabanı"], [
            ("kural", "Kural", 55, "w"), ("onc", "Öncelik", 60, "e"), ("birl", "Bağlaç", 55, "w"),
            ("kosul", "Koşullar", 420, "w"), ("sonuc", "Sonuç", 300, "w"), ("risk", "Risk", 70, "w"),
            ("birim", "Birim", 110, "w")], yukseklik=16, esnek="kosul")
        self.taban_tablosu.pack(fill="both", expand=True)
        self._taban_doldur(set())

    @staticmethod
    def _kosul_metni(kural):
        return f" {kural['kosul_birlestirme']} ".join(
            f"{k['alan']} {k['operator']} {k['deger']!r}" for k in kural["kosullar"])

    def _taban_doldur(self, ateslenen: set):
        kurallar = self.app.veri["kurallar"]
        self.taban_tablosu.doldur(
            [(k["kural_id"], k["oncelik"], k["kosul_birlestirme"], self._kosul_metni(k), k["sonuc_on_tani"],
              k["risk_seviyesi"], k["onerilen_birim"]) for k in kurallar],
            etiketler=["secili" if k["kural_id"] in ateslenen else None for k in kurallar])

    def calistir(self):
        self._basla()
        hasta = self.app.aktif_senaryo["hasta"]
        self.app.isci.calistir(ad.kural_cikarimi, hasta, self.app.veri["kurallar"], basarili=self._bitti,
                               hata=self._hata)

    def _bitti(self, k):
        self.sonuc = k
        self.calistir_dugmesi.state(["!disabled"])
        risk_rengi = {"YUKSEK": RENK["kirmizi"], "ORTA": RENK["amber"]}.get(k["risk_seviyesi"], RENK["lacivert"])
        self.m_tani.ayarla(k["on_tani"] or "Belirlenemedi", f"Seçilen kural: {k['secilen_kural_id'] or '—'}")
        self.m_risk.ayarla(k["risk_seviyesi"] or "—", "kural tabanı risk etiketi", risk_rengi)
        self.m_birim.ayarla(k["onerilen_birim"] or "—", "rota hedefi")
        self.m_kural.ayarla(len(k["ateslenen_kurallar"]), f"{k['sure_ms']:.2f} ms · {len(k['eksik_kanit'])} eksik kanıt")
        detay = k["ateslenen_detay"]
        self.ateslenen_tablosu.doldur(
            [(i + 1, r["kural_id"], r["oncelik"], r["kosul_birlestirme"], self._kosul_metni(r), r["sonuc_on_tani"],
              r["risk_seviyesi"], r["onerilen_birim"]) for i, r in enumerate(detay)],
            etiketler=["vurgu" if r["kural_id"] == k["secilen_kural_id"] else None for r in detay])
        self.aciklama.yaz(k["aciklama"])
        kurallar = {r["kural_id"]: r for r in self.app.veri["kurallar"]}
        self.eksik_tablosu.doldur([(e["alan"], e["kural_id"], kurallar[e["kural_id"]]["sonuc_on_tani"],
                                    kurallar[e["kural_id"]]["risk_seviyesi"]) for e in k["eksik_kanit"]])
        self._taban_doldur(set(k["ateslenen_kurallar"]))
        if k["on_tani"] is None:
            bant_ayarla(self.bant, "Hiç kural ateşlenmedi: bu bulgular kural tabanındaki hiçbir koşul setini "
                                   "karşılamıyor. Rota hedefi belirlenemez.", "uyari")
        else:
            ek = f" {len({e['alan'] for e in k['eksik_kanit']})} alan bilinmediği için bazı kurallar karara bağlanamadı." \
                if k["eksik_kanit"] else ""
            bant_ayarla(self.bant, f"İleri zincirleme {len(k['ateslenen_kurallar'])} kural ateşledi: "
                                   f"{' → '.join(k['ateslenen_kurallar'])}.{ek}", "basari")
        self.app.bildir("Kural çıkarımı tamamlandı.", "basari")


# ===========================================================================
class BulanikSayfasi(_HastaliSayfa):
    anahtar = "bulanik"
    simge = "≈"
    baslik = "Bulanık Triyaj"
    alt_baslik = ("Üye 10'un Mamdani denetleyicisi: üçgen/yamuk üyelik → kural ateşleme gücü (min) → kırpma (min) → "
                  "birleştirme (max) → ağırlık merkezi ile 0–100 aciliyet katsayısı.")
    calistir_metni = "Triyajı hesapla"

    def olustur(self):
        self.hasta_karti()
        metrikler = ttk.Frame(self.icerik)
        metrikler.pack(fill="x", pady=(14, 0))
        self.m_aciliyet = MetrikKart(metrikler, "Aciliyet katsayısı")
        self.m_risk = MetrikKart(metrikler, "Bulanık risk etiketi")
        self.m_kural = MetrikKart(metrikler, "Ateşlenen bulanık kural")
        self.m_eksik = MetrikKart(metrikler, "Eksik girdi")
        for i, m in enumerate((self.m_aciliyet, self.m_risk, self.m_kural, self.m_eksik)):
            m.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            metrikler.columnconfigure(i, weight=1)

        defter = ttk.Notebook(self.icerik)
        defter.pack(fill="both", expand=True, pady=(14, 0))
        self.defter = defter
        s = {}
        for ad_ in ("Çıkış ve durulaştırma", "Giriş üyelikleri", "Ateşlenen kurallar", "Bulanık kural tabanı"):
            c = ttk.Frame(defter, style="Kart.TFrame", padding=10)
            defter.add(c, text=ad_)
            s[ad_] = c
        self.cikis_grafigi = GrafikAlani(s["Çıkış ve durulaştırma"], 11, 3.8)
        self.cikis_grafigi.pack(fill="both", expand=True)
        self.girdi_grafigi = GrafikAlani(s["Giriş üyelikleri"], 11, 5.2)
        self.girdi_grafigi.pack(fill="both", expand=True)
        self.uyelik_tablosu = Tablo(s["Giriş üyelikleri"], [
            ("degisken", "Değişken", 160, "w"), ("deger", "Hasta değeri", 110, "e"), ("kumeler", "Üyelik dereceleri μ", 600, "w")],
            yukseklik=4, esnek="kumeler")
        self.uyelik_tablosu.pack(fill="x", pady=(8, 0))
        self.kural_tablosu = Tablo(s["Ateşlenen kurallar"], [
            ("kural", "Kural", 90, "w"), ("kosul", "Öncül", 480, "w"), ("sonuc", "Sonuç kümesi", 110, "w"),
            ("guc", "Ateşleme gücü w", 120, "e")], yukseklik=12, esnek="kosul")
        self.kural_tablosu.pack(fill="both", expand=True)
        self.taban_tablosu = Tablo(s["Bulanık kural tabanı"], [
            ("kural", "Kural", 90, "w"), ("kosul", "Öncül", 600, "w"), ("sonuc", "Sonuç kümesi", 120, "w")],
            yukseklik=15, esnek="kosul")
        self.taban_tablosu.pack(fill="both", expand=True)
        self.bulanik_kurallari = ad.bulanik_kural_tablosu()
        self.taban_tablosu.doldur([(k["kural_id"], k["kosul"], k["sonuc"]) for k in self.bulanik_kurallari])

    def calistir(self):
        self._basla()
        hasta = self.app.aktif_senaryo["hasta"]
        self.app.isci.calistir(ad.bulanik_triyaj, hasta, basarili=lambda b: self._bitti(b, hasta), hata=self._hata)

    def _bitti(self, b, hasta):
        self.sonuc = b
        self.calistir_dugmesi.state(["!disabled"])
        renk = {"KRITIK": RENK["kirmizi"], "YUKSEK": RENK["kirmizi"], "ORTA": RENK["amber"]}.get(b["risk_seviyesi"], RENK["lacivert"])
        if b["gecerli"]:
            self.m_aciliyet.ayarla(f"{b['aciliyet_katsayisi']:.2f}", "0 (düşük) – 100 (kritik)", renk)
            self.m_risk.ayarla(b["risk_seviyesi"], "≥80 KRİTİK · ≥60 YÜKSEK · ≥35 ORTA", renk)
        else:
            self.m_aciliyet.ayarla("—", "hesaplanamadı (kural kapsamı yok)", RENK["kirmizi"])
            self.m_risk.ayarla("—", "geçerli aciliyet yok", RENK["kirmizi"])
        self.m_kural.ayarla(f"{len(b['tetiklenen_kurallar'])} / {len(self.bulanik_kurallari)}",
                            f"{b['sure_ms']:.2f} ms")
        self.m_eksik.ayarla(len(b["eksik_girdiler"]), ", ".join(b["eksik_girdiler"]) or "tüm girdiler mevcut",
                            RENK["amber"] if b["eksik_girdiler"] else None)
        self.cikis_grafigi.ciz(grafikler.bulanik_cikis_grafigi, b)
        self.girdi_grafigi.ciz(grafikler.bulanik_girdi_grafikleri, hasta)
        self.uyelik_tablosu.doldur([
            (ad.BULANIK_DEGISKENLER[d][0], hasta.get(d) if hasta.get(d) is not None else "bilinmiyor",
             "   ".join(f"{k}: {mu:.2f}" for k, mu in kumeler.items()))
            for d, kumeler in b["uyelik_dereceleri"].items()])
        tablo = {k["kural_id"]: k for k in self.bulanik_kurallari}
        kurallar = sorted(b["tetiklenen_kurallar"], key=lambda r: -r["atesleme_gucu"])
        self.kural_tablosu.doldur([(r["kural_id"], tablo[r["kural_id"]]["kosul"], r["sonuc"], f"{r['atesleme_gucu']:.4f}")
                                   for r in kurallar])
        if not b["gecerli"]:
            bant_ayarla(self.bant, f"Aciliyet HESAPLANAMADI: {b['gecersiz_neden']}.", "hata")
        else:
            tutarlilik = "doğrulandı" if b["tutarlilik"] else "UYUŞMAZLIK"
            bant_ayarla(self.bant, f"Aciliyet {b['aciliyet_katsayisi']:.2f} ({b['risk_seviyesi']}). "
                                   f"Ağırlık merkezi bağımsız yeniden hesaplamayla {tutarlilik}.", "basari")
        self.app.bildir("Bulanık triyaj tamamlandı.", "basari")


# ===========================================================================
class OyunSayfasi(Sayfa):
    anahtar = "oyun"
    simge = "♟"
    baslik = "Minimax ve Alfa-Beta Kaynak Dağıtımı"
    alt_baslik = ("Üye 6'nın iki oyunculu sıfır toplamlı kaynak oyunu: MAX = acil vaka koordinatörü, MIN = planlı "
                  "operasyon yönetimi. Üye 7'nin Alfa-Beta budaması aynı kararı daha az düğümle bulur.")

    def olustur(self):
        ust = ttk.Frame(self.icerik)
        ust.pack(fill="x")
        ust.columnconfigure(0, weight=1)
        ust.columnconfigure(1, weight=1)
        acil = Kart(ust, "Acil vaka (MAX)", "Aciliyet puanı bulanık triyajdan, hedef birim kural çıkarımından gelir.")
        acil.grid(row=0, column=0, sticky="nsew")
        f = acil.icerik
        self.vaka_id = tk.StringVar()
        self.aciliyet = tk.StringVar()
        self.birim = tk.StringVar()
        self.ihtiyac_etiketi = tk.Label(f, text="", bg=RENK["beyaz"], fg=RENK["metin"], font=(YAZI, 9), anchor="w")
        for i, (etiket, giris) in enumerate((
            ("Vaka", ttk.Entry(f, textvariable=self.vaka_id, width=12, state="readonly")),
            ("Aciliyet puanı (0–100)", ttk.Entry(f, textvariable=self.aciliyet, width=12)),
            ("Önerilen birim", ttk.Entry(f, textvariable=self.birim, width=18, state="readonly")),
        )):
            tk.Label(f, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(row=i, column=0, sticky="w", pady=3)
            giris.grid(row=i, column=1, sticky="w", pady=3, padx=8)
        tk.Label(f, text="Kaynak ihtiyacı", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(row=3, column=0, sticky="w")
        self.ihtiyac_etiketi.grid(row=3, column=1, sticky="w", padx=8)
        self.aktiften_dugmesi = ttk.Button(f, text="Aktif hastadan al (kural + bulanık)", style="Ikincil.TButton",
                                           command=self.aktif_hastadan)
        self.aktiften_dugmesi.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        kaynak = Kart(ust, "Kaynaklar ve planlı vakalar (MIN)")
        kaynak.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.kaynak_girdisi = KaynakGirdisi(kaynak.icerik)
        self.kaynak_girdisi.pack(anchor="w")
        self.planli_tablosu = Tablo(kaynak.icerik, [
            ("id", "Planlı vaka", 90, "w"), ("puan", "Öncelik puanı", 100, "e"), ("yb", "Yoğun bakım", 90, "e"),
            ("am", "Ameliyathane", 95, "e"), ("ce", "Cerrahi ekip", 90, "e")], yukseklik=3)
        self.planli_tablosu.pack(fill="x", pady=(10, 0))
        satir = tk.Frame(kaynak.icerik, bg=RENK["beyaz"])
        satir.pack(fill="x", pady=(10, 0))
        tk.Label(satir, text="Arama derinliği", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).pack(side="left")
        self.derinlik = tk.StringVar(value="6")
        ttk.Spinbox(satir, from_=1, to=12, textvariable=self.derinlik, width=5).pack(side="left", padx=8)
        self.hesapla_dugmesi = ttk.Button(satir, text="Kararı hesapla", style="Birincil.TButton", command=self.hesapla)
        self.hesapla_dugmesi.pack(side="left", padx=8)

        self.bant = uyari_bandi(self.icerik)
        self.bant.pack(fill="x", pady=(10, 0))

        metrikler = ttk.Frame(self.icerik)
        metrikler.pack(fill="x", pady=(10, 0))
        self.m_minimax = MetrikKart(metrikler, "Minimax kararı")
        self.m_alfabeta = MetrikKart(metrikler, "Alfa-Beta kararı")
        self.m_budama = MetrikKart(metrikler, "Budanan düğüm")
        self.m_oyun = MetrikKart(metrikler, "Oyun sonu fayda")
        for i, m in enumerate((self.m_minimax, self.m_alfabeta, self.m_budama, self.m_oyun)):
            m.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            metrikler.columnconfigure(i, weight=1)

        alt = ttk.Frame(self.icerik)
        alt.pack(fill="both", expand=True, pady=(14, 0))
        alt.columnconfigure(0, weight=1)
        alt.columnconfigure(1, weight=1)
        hamle_kart = Kart(alt, "Kökteki hamle değerleri (Minimax)")
        hamle_kart.grid(row=0, column=0, sticky="nsew")
        self.hamle_tablosu = Tablo(hamle_kart.icerik, [("hamle", "Hamle", 120, "w"), ("deger", "Minimax değeri", 140, "e"),
                                                        ("anlam", "Anlamı", 300, "w")], yukseklik=4, esnek="anlam")
        self.hamle_tablosu.pack(fill="x")
        tk.Label(hamle_kart.icerik, text="Optimal oyun akışı (iki oyuncu da Alfa-Beta ile oynar)", bg=RENK["beyaz"],
                 fg=RENK["lacivert"], font=(YAZI, 10, "bold"), wraplength=500, justify="left").pack(anchor="w", pady=(12, 4))
        self.akis_tablosu = Tablo(hamle_kart.icerik, [("sira", "#", 35, "e"), ("oyuncu", "Oyuncu", 70, "w"),
                                                       ("hamle", "Hamle", 90, "w"), ("skor", "Değer", 80, "e"),
                                                       ("kalan", "Kalan kaynak (YB · AM · CE)", 220, "w")], yukseklik=5)
        self.akis_tablosu.pack(fill="x")
        grafik_kart = Kart(alt, "Derinliğe göre budama analizi", "budama_analizi() her derinlik için ayrı çalıştırılır.")
        grafik_kart.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.grafik = GrafikAlani(grafik_kart.icerik, 6, 3.2)
        self.grafik.pack(fill="both", expand=True)
        self.seri_tablosu = Tablo(grafik_kart.icerik, [
            ("d", "Derinlik", 70, "e"), ("mm", "Minimax düğüm", 110, "e"), ("ab", "Alfa-Beta düğüm", 120, "e"),
            ("bud", "Budanan", 80, "e"), ("yuzde", "Tasarruf %", 90, "e"), ("hamle", "Karar", 90, "w")], yukseklik=4)
        self.seri_tablosu.pack(fill="x", pady=(8, 0))
        self._son_senaryo = None
        self.acil = None

    def goster(self):
        if self._son_senaryo != self.app.aktif_senaryo["senaryo_id"]:
            self.aktif_hastadan()

    def aktif_hastadan(self):
        s = self.app.aktif_senaryo
        self._son_senaryo = s["senaryo_id"]
        self.kaynak_girdisi.yukle(s["kaynaklar"])
        self.planli = s["planli_vakalar"]
        self.planli_tablosu.doldur([(v["vaka_id"], v["oncelik_puani"], v["kaynak_ihtiyaci"]["yogun_bakim_yatagi"],
                                     v["kaynak_ihtiyaci"]["ameliyathane"], v["kaynak_ihtiyaci"]["cerrahi_ekip"])
                                    for v in self.planli])
        hasta = s["hasta"]
        veri = self.app.veri

        def hesap():
            k = ad.kural_cikarimi(hasta, veri["kurallar"])
            b = ad.bulanik_triyaj(hasta)
            return k, b

        self.aktiften_dugmesi.state(["disabled"])
        self.app.isci.calistir(hesap, basarili=lambda d: self._aktif_geldi(hasta, *d), hata=self._hata)

    def _aktif_geldi(self, hasta, k, b):
        self.aktiften_dugmesi.state(["!disabled"])
        self.hasta = hasta
        self.vaka_id.set(hasta["hasta_id"])
        if not b["gecerli"]:
            self.aciliyet.set("")
            self.birim.set(k["onerilen_birim"] or "—")
            bant_ayarla(self.bant, f"Aktif hasta için bulanık aciliyet hesaplanamadı ({b['gecersiz_neden']}). "
                                   "Uydurma puanla oyun kurulmadı; aciliyeti elle girip 'Kararı hesapla'yı kullanabilirsiniz.",
                        "hata")
            return
        self.aciliyet.set(f"{b['aciliyet_katsayisi']:.2f}")
        self.birim.set(k["onerilen_birim"] or "—")
        i = hasta["kaynak_ihtiyaci"]
        self.ihtiyac_etiketi.configure(text=f"yoğun bakım {i['yogun_bakim_yatagi']} · ameliyathane {i['ameliyathane']} · "
                                            f"cerrahi ekip {i['cerrahi_ekip']}")
        self.hesapla()

    def hesapla(self):
        if not getattr(self, "hasta", None):
            bant_ayarla(self.bant, "Önce 'Aktif hastadan al' ile acil vakayı oluşturun.", "uyari")
            return
        try:
            aciliyet = float(self.aciliyet.get().replace(",", "."))
            if not 0 <= aciliyet <= 100:
                raise ValueError("aciliyet 0–100 arasında olmalı")
            derinlik = int(self.derinlik.get())
            if not 1 <= derinlik <= 12:
                raise ValueError("derinlik 1–12 arasında olmalı")
            kaynaklar = self.kaynak_girdisi.oku()
        except ValueError as h:
            bant_ayarla(self.bant, f"Girdi hatası: {h}", "hata")
            return
        birim = self.birim.get() if self.birim.get() != "—" else None
        acil = ad.acil_vaka(self.hasta, aciliyet, birim)
        planli = self.planli

        def hesap():
            sonuc = ad.kaynak_dagitimi(acil, kaynaklar, planli, derinlik)
            seri = ad.budama_serisi(acil, kaynaklar, planli, range(1, max(8, derinlik) + 1))
            return sonuc, seri

        self.hesapla_dugmesi.state(["disabled"])
        self.app.isci.calistir(hesap, basarili=lambda d: self._bitti(*d), hata=self._hata)

    def _bitti(self, sonuc, seri):
        self.sonuc, self.seri = sonuc, seri
        self.hesapla_dugmesi.state(["!disabled"])
        an = sonuc["analiz"]
        mm, ab = an["minimax"], an["alfa_beta"]
        self.m_minimax.ayarla(mm["secilen_hamle"] or "—", f"skor {mm['minimax_skoru']:.2f} · {mm['genisletilen_dugum']} düğüm · "
                                                          f"{mm['sure_ms']:.2f} ms")
        self.m_alfabeta.ayarla(ab["secilen_hamle"] or "—", f"skor {ab['minimax_skoru']:.2f} · {ab['genisletilen_dugum']} düğüm · "
                                                           f"{ab['sure_ms']:.2f} ms")
        self.m_budama.ayarla(an["budanan_dugum"], f"%{an['tasarruf_yuzdesi']:.1f} tasarruf (derinlik {an['derinlik']})")
        self.m_oyun.ayarla(f"{sonuc['oyun']['son_fayda']:.2f}",
                           "atamalar: " + (", ".join(f"{o}→{v}" for o, v in sonuc["oyun"]["atananlar"]) or "yok"))
        acil_id = sonuc["acil_vaka"]["vaka_id"]
        anlamlar = {acil_id: "Acil vakaya kaynak ayır", "BEKLE": "Bu tur pas geç"}
        self.hamle_tablosu.doldur(
            [(h, f"{d:.2f}", anlamlar.get(h, "Planlı vakaya kaynak ayır")) for h, d in mm["hamle_degerleri"].items()],
            etiketler=["vurgu" if h == mm["secilen_hamle"] else None for h in mm["hamle_degerleri"]])
        self.akis_tablosu.doldur([
            (i + 1, a["oyuncu"], a["hamle"], f"{a['skor']:.2f}",
             f"{a['kalan']['bos_yogun_bakim_yatagi']} · {a['kalan']['bos_ameliyathane']} · {a['kalan']['hazir_cerrahi_ekip']}")
            for i, a in enumerate(sonuc["oyun"]["adimlar"])])
        self.grafik.ciz(grafikler.budama_grafigi, seri)
        self.seri_tablosu.doldur([(s["derinlik"], s["minimax"]["genisletilen_dugum"], s["alfa_beta"]["genisletilen_dugum"],
                                   s["budanan_dugum"], f"{s['tasarruf_yuzdesi']:.1f}", s["alfa_beta"]["secilen_hamle"])
                                  for s in seri])
        uyum = "Minimax ve Alfa-Beta aynı hamle ve skoru buldu." if sonuc["uyum"] else "UYARI: Minimax ve Alfa-Beta farklı karar verdi!"
        bant_ayarla(self.bant, f"{sonuc['yorum']} {uyum}", "basari" if sonuc["uyum"] and sonuc["acil_kaynak_aldi"] else "uyari")
        self.app.bildir("Kaynak dağıtımı hesaplandı.", "basari")

    def _hata(self, hata, _iz):
        self.hesapla_dugmesi.state(["!disabled"])
        self.aktiften_dugmesi.state(["!disabled"])
        bant_ayarla(self.bant, f"Hata: {type(hata).__name__}: {hata}", "hata")
