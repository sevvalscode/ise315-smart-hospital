"""2 — Hasta verileri ve senaryo üretimi."""

from __future__ import annotations

import copy
import itertools
import json
import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu import senaryo as sn
from src.arayuz.masaustu.bilesenler import HastaFormu, Kart, KaynakGirdisi, MetinKutusu, Tablo
from src.arayuz.masaustu.sayfalar.temel import Sayfa, bant_ayarla, uyari_bandi
from src.arayuz.masaustu.tema import RENK, YAZI

_MANUEL_SAYAC = itertools.count(1)


def _g(deger):
    return {True: "Evet", False: "Hayır"}.get(deger, deger) if isinstance(deger, bool) else deger


class HastaSayfasi(Sayfa):
    anahtar = "hasta"
    simge = "✎"
    baslik = "Hasta Verileri ve Senaryo"
    alt_baslik = ("Örnek hastayı seçin, rastgele senaryo üretin veya bulguları düzenleyin. Boş bırakılan ölçüm "
                  "'bilinmiyor' (null) kabul edilir. 'Aktif senaryo yap' tüm bölümlerin kullandığı senaryoyu değiştirir.")

    def olustur(self):
        ust = ttk.Frame(self.icerik)
        ust.pack(fill="x")
        ust.columnconfigure(0, weight=3)
        ust.columnconfigure(1, weight=2)

        liste = Kart(ust, "Örnek hastalar", "data/hastalar/ornek_hastalar.json — Üye 8")
        liste.grid(row=0, column=0, sticky="nsew")
        self.hasta_tablosu = Tablo(liste.icerik, [
            ("id", "No", 48, "w"), ("konum", "Konum", 98, "w"), ("yas", "Yaş", 38, "e"),
            ("ates", "Ateş", 44, "e"), ("nabiz", "Nabız", 46, "e"), ("ta", "Tansiyon", 66, "e"),
            ("gogus", "Göğüs ağrısı", 84, "center"), ("agri", "Ağrı", 38, "e"),
            ("trop", "Troponin", 70, "center"), ("lok", "Lökosit", 66, "e")], yukseklik=10)
        self.hasta_tablosu.pack(fill="both", expand=True)
        hastalar = self.app.veri["hastalar"]
        self.hasta_tablosu.doldur([
            (h["hasta_id"], h["konum"], h["yas"], h["ates"], h["nabiz"],
             f"{h['tansiyon_buyuk']}/{h['tansiyon_kucuk']}", _g(h["gogus_agrisi"]), h["agri_seviyesi"],
             _g(h["tahlil"]["troponin_yuksek"]) if h["tahlil"]["troponin_yuksek"] is not None else "bilinmiyor",
             h["tahlil"]["lokosit"] if h["tahlil"]["lokosit"] is not None else "bilinmiyor")
            for h in hastalar], kimlikler=[h["hasta_id"] for h in hastalar])
        self.hasta_tablosu.agac.bind("<Double-1>", lambda _e: self.secili_hastayi_yukle())
        satir = tk.Frame(liste.icerik, bg=RENK["beyaz"])
        satir.pack(fill="x", pady=(10, 0))
        self.yukle_dugmesi = ttk.Button(satir, text="Seçili hastayı forma yükle", style="Ikincil.TButton",
                                        command=self.secili_hastayi_yukle)
        self.yukle_dugmesi.pack(side="left")
        self.demo_dugmesi = ttk.Button(satir, text="Demo senaryosu (H001)", style="Ikincil.TButton",
                                       command=self.demo_yukle)
        self.demo_dugmesi.pack(side="left", padx=8)

        uret = Kart(ust, "Rastgele senaryo üretici", "Aynı tohum her zaman aynı senaryoyu üretir (tekrarlanabilir demo).")
        uret.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        f = uret.icerik
        self.tohum = tk.StringVar(value="33")
        self.profil = tk.StringVar(value="Rastgele")
        self.uretim_haritasi = tk.StringVar(value="Rastgele")
        self.eksik_olasiligi = tk.StringVar(value="0.2")
        for i, (etiket, giris) in enumerate((
            ("Tohum (boş = rastgele)", ttk.Entry(f, textvariable=self.tohum, width=14)),
            ("Profil", ttk.Combobox(f, textvariable=self.profil, state="readonly", width=24,
                                    values=["Rastgele", *sn.PROFILLER])),
            ("Harita", ttk.Combobox(f, textvariable=self.uretim_haritasi, state="readonly", width=24,
                                    values=["Rastgele", *self.app.veri["haritalar"]])),
            ("Eksik tahlil olasılığı (0–1)", ttk.Entry(f, textvariable=self.eksik_olasiligi, width=14)),
        )):
            tk.Label(f, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=i, column=0, sticky="w", pady=4, padx=(0, 10))
            giris.grid(row=i, column=1, sticky="w", pady=4)
        self.uret_dugmesi = ttk.Button(f, text="⟳  Rastgele senaryo üret", style="Birincil.TButton",
                                       command=self.rastgele_uret)
        self.uret_dugmesi.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        orta = ttk.Frame(self.icerik)
        orta.pack(fill="x", pady=(14, 0))
        orta.columnconfigure(0, weight=3)
        orta.columnconfigure(1, weight=2)
        form_kart = Kart(orta, "Hasta bulguları ve senaryo düzenleyici")
        form_kart.grid(row=0, column=0, sticky="nsew")
        hrow = tk.Frame(form_kart.icerik, bg=RENK["beyaz"])
        hrow.pack(fill="x", pady=(0, 6))
        tk.Label(hrow, text="Harita", bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).pack(side="left")
        self.form_haritasi = tk.StringVar()
        self.harita_secimi = ttk.Combobox(hrow, textvariable=self.form_haritasi, state="readonly", width=12,
                                          values=list(self.app.veri["haritalar"]))
        self.harita_secimi.pack(side="left", padx=8)
        self.harita_secimi.bind("<<ComboboxSelected>>", lambda _e: self._konumlari_guncelle())
        self.form = HastaFormu(form_kart.icerik)
        self.form.pack(fill="x")
        tk.Label(form_kart.icerik, text="Boştaki kaynaklar", bg=RENK["beyaz"], fg=RENK["lacivert"],
                 font=(YAZI, 9, "bold")).pack(anchor="w", pady=(12, 2))
        self.kaynak_girdisi = KaynakGirdisi(form_kart.icerik)
        self.kaynak_girdisi.pack(anchor="w")
        dugmeler = tk.Frame(form_kart.icerik, bg=RENK["beyaz"])
        dugmeler.pack(fill="x", pady=(14, 0))
        self.dogrula_dugmesi = ttk.Button(dugmeler, text="Doğrula", style="Ikincil.TButton", command=self.dogrula)
        self.dogrula_dugmesi.pack(side="left")
        self.aktif_dugmesi = ttk.Button(dugmeler, text="✓  Aktif senaryo yap", style="Birincil.TButton",
                                        command=self.aktif_yap)
        self.aktif_dugmesi.pack(side="left", padx=8)
        self.simule_dugmesi = ttk.Button(dugmeler, text="▶  Aktif yap ve simüle et", style="Tehlike.TButton",
                                         command=self.aktif_yap_ve_simule_et)
        self.simule_dugmesi.pack(side="left")
        self.bant = uyari_bandi(form_kart.icerik)
        self.bant.pack(fill="x", pady=(10, 0))

        onizleme = Kart(orta, "Senaryo (JSON)", "Bu sözlük iş akışına girdi olarak verilir.")
        onizleme.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        self.json_kutusu = MetinKutusu(onizleme.icerik, yukseklik=24)
        self.json_kutusu.pack(fill="both", expand=True)

        self._taslak = copy.deepcopy(self.app.aktif_senaryo)
        self._forma_yukle(self._taslak)
        self.app.abone("senaryo", self._aktif_degisti)

    # ---------------------------------------------------------------
    def _konumlari_guncelle(self):
        harita = self.app.veri["haritalar"][self.form_haritasi.get()]
        self.form.konumlari_ayarla(sorted(harita["dugumler"]))

    def _forma_yukle(self, senaryo: dict):
        self._taslak = copy.deepcopy(senaryo)
        self.form_haritasi.set(senaryo["harita_adi"])
        self._konumlari_guncelle()
        self.form.yukle(senaryo["hasta"])
        self.kaynak_girdisi.yukle(senaryo["kaynaklar"])
        self.json_kutusu.yaz(json.dumps(senaryo, ensure_ascii=False, indent=2))

    def _aktif_degisti(self):
        if self.kaydedilmemis_degisiklik_var():
            # Kullanıcının uygulanmamış düzenlemelerini sessizce silme
            bant_ayarla(self.bant, f"Aktif senaryo değişti ({self.app.aktif_senaryo['senaryo_id']}). Formdaki "
                        "uygulanmamış düzenlemeler korundu; 'Aktif senaryo yap' ile uygulayın veya bir senaryo yükleyin.",
                        "uyari")
            return
        self._forma_yukle(self.app.aktif_senaryo)

    def secili_hastayi_yukle(self):
        hid = self.hasta_tablosu.secili()
        if not hid:
            bant_ayarla(self.bant, "Önce tablodan bir hasta seçin.", "uyari")
            return False
        harita = self.form_haritasi.get() or ad.VARSAYILAN_HARITA
        self._forma_yukle(sn.ornek_hasta_senaryosu(self.app.veri, hid, harita))
        bant_ayarla(self.bant, f"{hid} forma yüklendi. 'Aktif senaryo yap' ile uygulayın.", "bilgi")
        return True

    def demo_yukle(self):
        self._forma_yukle(sn.demo_senaryosu(self.app.veri))
        bant_ayarla(self.bant, "Demo senaryosu (H001, büyük harita) forma yüklendi.", "bilgi")

    def rastgele_uret(self):
        try:
            tohum = int(self.tohum.get()) if self.tohum.get().strip() else None
            olasilik = float(self.eksik_olasiligi.get().replace(",", "."))
            if not 0 <= olasilik <= 1:
                raise ValueError
        except ValueError:
            bant_ayarla(self.bant, "Tohum tam sayı, eksik olasılığı 0–1 arasında olmalıdır.", "hata")
            return None
        senaryo = sn.rastgele_senaryo_uret(
            self.app.veri, tohum=tohum,
            harita_adi=None if self.uretim_haritasi.get() == "Rastgele" else self.uretim_haritasi.get(),
            profil=None if self.profil.get() == "Rastgele" else self.profil.get(),
            eksik_olasiligi=olasilik)
        self._forma_yukle(senaryo)
        bant_ayarla(self.bant, f"Üretildi: {senaryo['aciklama']} 'Aktif senaryo yap' ile uygulayın.", "bilgi")
        return senaryo

    def formdan_senaryo(self) -> dict:
        hasta = self.form.oku()
        kaynaklar = self.kaynak_girdisi.oku()
        senaryo = copy.deepcopy(self._taslak)
        degisti = hasta != senaryo["hasta"] or kaynaklar != senaryo["kaynaklar"] \
            or self.form_haritasi.get() != senaryo["harita_adi"]
        senaryo["hasta"] = hasta
        senaryo["kaynaklar"] = kaynaklar
        senaryo["harita_adi"] = self.form_haritasi.get()
        if degisti:
            # Her düzenleme yeni bir kimlik alır; sayfalar eski sonuçları yeni senaryo sanmasın
            senaryo["tur"] = "manuel"
            senaryo["senaryo_id"] = f"MANUEL-{hasta['hasta_id']}-{next(_MANUEL_SAYAC)}"
            senaryo["aciklama"] = f"Elle düzenlenmiş senaryo ({hasta['hasta_id']}, {senaryo['harita_adi']} harita)."
        return senaryo

    def kaydedilmemis_degisiklik_var(self) -> bool:
        """Formda henüz aktif senaryoya uygulanmamış düzenleme var mı?"""
        try:
            return (self.form.oku() != self._taslak["hasta"]
                    or self.kaynak_girdisi.oku() != self._taslak["kaynaklar"]
                    or self.form_haritasi.get() != self._taslak["harita_adi"])
        except ValueError:
            return True  # geçersiz (yarım kalmış) girdi de bir düzenlemedir

    def dogrula(self):
        try:
            senaryo = self.formdan_senaryo()
            ad.dogrula_kaynaklar_ve_vakalar(senaryo["kaynaklar"], senaryo["planli_vakalar"])
            uyarilar = ad.hasta_dogrula(senaryo["hasta"], self.app.veri["haritalar"][senaryo["harita_adi"]],
                                        self.app.veri)
        except (ValueError, KeyError) as hata:
            bant_ayarla(self.bant, f"Doğrulama hatası:\n{hata}", "hata")
            return None
        self.json_kutusu.yaz(json.dumps(senaryo, ensure_ascii=False, indent=2))
        if uyarilar:
            bant_ayarla(self.bant, "Sözleşmeye uygun, uyarılar:\n• " + "\n• ".join(uyarilar), "uyari")
        else:
            bant_ayarla(self.bant, "Senaryo veri sözleşmesine ve haritaya uygun.", "basari")
        return senaryo

    def aktif_yap(self):
        senaryo = self.dogrula()
        if senaryo is None:
            return False
        self.app.aktif_senaryo = senaryo
        self.app.bildir(f"Aktif senaryo: {senaryo['senaryo_id']}", "basari")
        return True

    def aktif_yap_ve_simule_et(self):
        if self.aktif_yap():
            sayfa = self.app.git("simulasyon")
            sayfa.kaynak.set("aktif")
            sayfa.baslat()
