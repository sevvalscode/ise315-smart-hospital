"""Etkileşimli, çok katlı hastane haritası (Tk Canvas) — bina kesiti görünümü.

Katlar alt alta yatay bantlar olarak çizilir (en üst kat en üstte). Düğüm
konumları Üye 2'nin harita JSON'undaki x/y koordinatlarından gelir ve tüm
katlarda aynı x ölçeği kullanılır; böylece aynı konumdaki asansör/merdiven
durakları dikey olarak hizalanır ve katlar arası geçişler kısa kesikli
bağlantılarla gösterilir.

Etkileşim: sol tık = başlangıç, sağ tık = hedef, fareyle üzerine gelince
düğüm bilgisi. Rota kırmızı kalın çizgiyle vurgulanır ve canlandırılabilir.
"""

from __future__ import annotations

import tkinter as tk

from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui.tema import RENK, YAZI, olcek

BIRIM_STILI = {
    # birim (sadeleştirilmiş) -> (dolgu, kenar, yarıçap, şekil)
    "acil servis": (RENK["kirmizi"], RENK["kirmizi_koyu"], 10, "daire"),
    "ameliyathane": (RENK["lacivert"], RENK["lacivert"], 10, "daire"),
    "yogun bakim": (RENK["lacivert_3"], RENK["lacivert"], 10, "daire"),
    "asansor": (RENK["gri"], RENK["ikincil"], 7, "kare"),
    "merdiven": (RENK["beyaz"], RENK["ikincil"], 7, "kare"),
    "koridor": (RENK["gri_acik"], RENK["gri"], 5, "daire"),
}
DIGER_STIL = ("#7C93B8", RENK["lacivert_3"], 8, "daire")
LEJANT = (
    ("Acil servis", "acil servis"), ("Ameliyathane", "ameliyathane"), ("Yoğun bakım", "yogun bakim"),
    ("Diğer birim", None), ("Asansör", "asansor"), ("Merdiven", "merdiven"), ("Koridor", "koridor"),
)


def _sade(metin: str) -> str:
    return metin.casefold().replace("ö", "o").replace("ı", "i").replace("ü", "u")


def _stil(birim: str):
    return BIRIM_STILI.get(_sade(birim), DIGER_STIL)


class HaritaTuvali(tk.Canvas):
    EN_AZ_GENISLIK = 600  # çizim alanı bundan küçükse taşar (alt sınıflar küçültebilir)
    EN_AZ_YUKSEKLIK = 300

    def __init__(self, ebeveyn, tiklama=None, yukseklik: int = 470):
        self.o = olcek(ebeveyn)
        super().__init__(ebeveyn, bg=RENK["beyaz"], highlightthickness=0, height=int(yukseklik * self.o))
        self.harita = None
        self.konumlar: dict = {}
        self.yol: list = []
        self.baslangic = None
        self.hedef = None
        self.kapali_kenarlar: set = set()
        self.tiklama = tiklama
        self._animasyon = None
        self._animasyon_adim = 0
        self.bind("<Configure>", lambda _e: self.ciz())
        self.bind("<Motion>", self._hareket)
        self.bind("<Leave>", lambda _e: self.delete("ipucu"))

    def p(self, deger: float) -> float:
        """Mantıksal pikseli ekran pikseline çevirir."""
        return deger * self.o

    # ----------------------------------------------------------------- API
    def harita_ayarla(self, harita: dict, robot_modu: bool = False):
        self.animasyonu_durdur()
        self.harita = harita
        self.yol = []
        self.baslangic = self.hedef = None
        self.robot_modu_ayarla(robot_modu)

    def robot_modu_ayarla(self, robot_modu: bool):
        self.kapali_kenarlar = set()
        if self.harita and robot_modu:
            for k in self.harita["kenarlar"]:
                if ad.merdiven_gecisi_mi(k, self.harita["dugumler"]):
                    self.kapali_kenarlar.add((k["kaynak"], k["hedef"]))
        self.ciz()

    def isaretle(self, baslangic=None, hedef=None):
        self.baslangic, self.hedef = baslangic, hedef
        self.ciz()

    def yol_goster(self, yol: list):
        self.animasyonu_durdur()
        self.yol = list(yol or [])
        self.ciz()

    def canlandir(self, adim_ms: int = 450):
        """Rotayı düğüm düğüm izleyen bir işaretçiyle canlandırır."""
        self.animasyonu_durdur()
        if len(self.yol) < 2:
            return False
        self._animasyon_adim = 0
        self._animasyon_kare(adim_ms)
        return True

    def animasyonu_durdur(self):
        if self._animasyon is not None:
            self.after_cancel(self._animasyon)
            self._animasyon = None
        self.delete("animasyon")

    # ---------------------------------------------------------- yerleşim
    def _yerlesim(self):
        p = self.p
        genislik = max(self.winfo_width(), p(self.EN_AZ_GENISLIK))
        yukseklik = max(self.winfo_height(), p(self.EN_AZ_YUKSEKLIK))
        dugumler = self.harita["dugumler"]
        katlar = sorted({b["kat"] for b in dugumler.values()}, reverse=True)  # üst kat üstte
        xs = [b["x"] for b in dugumler.values()]
        ys = [b["y"] for b in dugumler.values()]
        xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
        sol, sag, ust, lejant = p(92), p(70), p(6), p(34)
        aralik = p(10)
        bant_y = (yukseklik - ust - lejant - aralik * (len(katlar) - 1)) / len(katlar)
        self.bantlar = {}
        self.konumlar = {}
        for i, kat in enumerate(katlar):
            y0 = ust + i * (bant_y + aralik)
            self.bantlar[kat] = (p(8), y0, genislik - p(8), y0 + bant_y)
            ic_ust, ic_alt = p(16), p(30)  # alt boşluk düğüm etiketleri için
            for d, b in dugumler.items():
                if b["kat"] != kat:
                    continue
                fx = 0.5 if xmax == xmin else (b["x"] - xmin) / (xmax - xmin)
                fy = 0.5 if ymax == ymin else (ymax - b["y"]) / (ymax - ymin)  # y yukarı
                self.konumlar[d] = (sol + fx * (genislik - sol - sag),
                                    y0 + ic_ust + fy * (bant_y - ic_ust - ic_alt))

    # -------------------------------------------------------------- çizim
    def ciz(self):
        self.delete("all")
        if not self.harita:
            self.create_text(self.winfo_width() / 2, self.p(60), text="Harita yüklenmedi.", fill=RENK["ikincil"])
            return
        self._yerlesim()
        dugumler = self.harita["dugumler"]
        # Başka haritaya ait yol/işaret kalmışsa yok say (savunmacı çizim)
        if any(d not in dugumler for d in self.yol):
            self.yol = []
        if self.baslangic not in dugumler:
            self.baslangic = None
        if self.hedef not in dugumler:
            self.hedef = None
        for kat, (x0, y0, x1, y1) in self.bantlar.items():
            self.create_rectangle(x0, y0, x1, y1, fill=RENK["zemin"], outline=RENK["kenar"])
            self.create_rectangle(x0, y0, x0 + self.p(70), y1, fill=RENK["lacivert_acik"], outline=RENK["kenar"])
            bloklar = sorted({b["blok"] for b in dugumler.values() if b["kat"] == kat})
            orta = (y0 + y1) / 2 - self.p(6) * (len(bloklar) - 1)
            self.create_text(x0 + self.p(35), orta, text=f"Kat {kat}", fill=RENK["lacivert"],
                             font=(YAZI, 10, "bold"), anchor="s")
            self.create_text(x0 + self.p(35), orta + self.p(2), text="\n".join(bloklar),
                             fill=RENK["ikincil"], font=(YAZI, 7), justify="center", anchor="n")

        for k in self.harita["kenarlar"]:
            a, b = k["kaynak"], k["hedef"]
            kapali = (a, b) in self.kapali_kenarlar
            self._kenar_ciz(a, b, k["maliyet"], k["yonlu"], kapali, vurgulu=False)
        for a, b in zip(self.yol, self.yol[1:]):
            self._kenar_ciz(a, b, None, False, False, vurgulu=True)
        self.tag_raise("maliyet_arka")  # maliyet etiketleri rota çizgisinin üstünde kalsın
        self.tag_raise("maliyet")

        yol_kumesi = set(self.yol)
        for d, bilgi in dugumler.items():
            self._dugum_ciz(d, bilgi, d in yol_kumesi)
        self._lejant()

    def _nokta_listesi(self, a, b):
        (x1, y1), (x2, y2) = self.konumlar[a], self.konumlar[b]
        dugumler = self.harita["dugumler"]
        if dugumler[a]["kat"] == dugumler[b]["kat"]:
            return [x1, y1, x2, y2], False
        # Katlar arası: hafif yana kıvrılan bağlantı (aynı kattaki dikey kenarlardan ayırt edilsin)
        kayma = self.p(22)
        return [x1, y1, (x1 + x2) / 2 + kayma, (y1 + y2) / 2, x2, y2], True

    def _kenar_ciz(self, a, b, maliyet, yonlu, kapali, vurgulu):
        noktalar, katlar_arasi = self._nokta_listesi(a, b)
        if vurgulu:
            self.create_line(*noktalar, fill=RENK["kirmizi"], width=self.p(4.5), smooth=katlar_arasi,
                             capstyle="round", tags=("yol",))
            return
        renk = RENK["kirmizi"] if kapali else (RENK["ikincil"] if katlar_arasi else "#AEB7C4")
        self.create_line(*noktalar, fill=renk, width=self.p(1.4), dash=(5, 4) if katlar_arasi else None,
                         smooth=katlar_arasi, arrow="last" if yonlu else None)
        if katlar_arasi:
            mx, my = noktalar[2] + self.p(4), noktalar[3]
            anchor = "w"
        elif abs(noktalar[3] - noktalar[1]) > abs(noktalar[2] - noktalar[0]):
            # Dikey kenar: etiketi çizginin sağına, alt düğüme yakın koy (düğüm adlarıyla çakışmasın)
            ust_y, alt_y = sorted((noktalar[1], noktalar[3]))
            mx, my = noktalar[0] + self.p(5), ust_y + (alt_y - ust_y) * 0.62
            anchor = "w"
        else:
            mx, my = (noktalar[0] + noktalar[2]) / 2, (noktalar[1] + noktalar[3]) / 2
            anchor = "center"
        metin = "✕ merdiven" if kapali else f"{maliyet} dk"
        t = self.create_text(mx, my, text=metin, fill=RENK["kirmizi"] if kapali else RENK["ikincil"],
                             font=(YAZI, 7), anchor=anchor, tags=("maliyet",))
        kutu = self.bbox(t)
        if kutu:
            arka = self.create_rectangle(kutu[0] - 2, kutu[1], kutu[2] + 2, kutu[3], fill=RENK["zemin"], outline="",
                                         tags=("maliyet_arka",))
            self.tag_lower(arka, t)

    def _dugum_ciz(self, d, bilgi, yolda):
        x, y = self.konumlar[d]
        dolgu, kenar, r, sekil = _stil(bilgi["birim"])
        r = self.p(r)
        etiket = f"dugum:{d}"
        if d in (self.baslangic, self.hedef):
            renk = RENK["lacivert"] if d == self.baslangic else RENK["kirmizi"]
            halka = r + self.p(5)
            self.create_oval(x - halka, y - halka, x + halka, y + halka, outline=renk, width=self.p(2.5), tags=(etiket,))
        cizgi = RENK["kirmizi"] if yolda else kenar
        kalinlik = self.p(2.2 if yolda else 1.1)
        sekil_fn = self.create_rectangle if sekil == "kare" else self.create_oval
        sekil_fn(x - r, y - r, x + r, y + r, fill=dolgu, outline=cizgi, width=kalinlik, tags=(etiket, "dugum"))
        vurgulu = yolda or d in (self.baslangic, self.hedef)
        t = self.create_text(x, y + r + self.p(3), text=d, anchor="n",
                             fill=RENK["kirmizi_koyu"] if yolda else RENK["metin"],
                             font=(YAZI, 7, "bold" if vurgulu else "normal"), tags=(etiket,))
        kutu = self.bbox(t)
        if kutu:
            arka = self.create_rectangle(kutu[0] - 2, kutu[1], kutu[2] + 2, kutu[3], fill=RENK["zemin"], outline="",
                                         tags=(etiket,))
            self.tag_lower(arka, t)
        self.tag_bind(etiket, "<Button-1>", lambda _e, dd=d: self._tikla(dd, "sol"))
        self.tag_bind(etiket, "<Button-3>", lambda _e, dd=d: self._tikla(dd, "sag"))
        self.tag_bind(etiket, "<Enter>", lambda _e: self.configure(cursor="hand2"))
        self.tag_bind(etiket, "<Leave>", lambda _e: self.configure(cursor=""))

    def _lejant(self):
        p = self.p
        y = max(self.winfo_height(), p(300)) - p(15)
        x = p(12)
        for ad_, anahtar in LEJANT:
            dolgu, kenar, _, sekil = BIRIM_STILI[anahtar] if anahtar else DIGER_STIL
            fn = self.create_rectangle if sekil == "kare" else self.create_oval
            fn(x, y - p(5), x + p(10), y + p(5), fill=dolgu, outline=kenar)
            t = self.create_text(x + p(14), y, text=ad_, anchor="w", fill=RENK["ikincil"], font=(YAZI, 8))
            x = self.bbox(t)[2] + p(14)
        self.create_line(x, y, x + p(24), y, fill=RENK["kirmizi"], width=p(4))
        x = self.bbox(self.create_text(x + p(29), y, text="Rota", anchor="w", fill=RENK["ikincil"],
                                       font=(YAZI, 8)))[2] + p(14)
        self.create_line(x, y, x + p(24), y, fill=RENK["ikincil"], dash=(5, 4))
        self.create_text(x + p(29), y, text="Katlar arası  ·  Sol tık: başlangıç  ·  Sağ tık: hedef",
                         anchor="w", fill=RENK["ikincil"], font=(YAZI, 8))

    # --------------------------------------------------------- etkileşim
    def _tikla(self, dugum, tus):
        if self.tiklama:
            self.tiklama(dugum, tus)

    def _hareket(self, olay):
        self.delete("ipucu")
        if not self.harita:
            return
        for d, (x, y) in self.konumlar.items():
            if (x - olay.x) ** 2 + (y - olay.y) ** 2 <= self.p(13) ** 2:
                b = self.harita["dugumler"][d]
                komsu = sum(1 for k in self.harita["kenarlar"] if d in (k["kaynak"], k["hedef"]))
                metin = f"{d}\n{b['birim']} · {b['blok']} · Kat {b['kat']}\n(x={b['x']}, y={b['y']}) · {komsu} bağlantı"
                t = self.create_text(0, 0, text=metin, anchor="nw", fill=RENK["beyaz"], font=(YAZI, 9), tags=("ipucu",))
                k = self.bbox(t)
                gen, yuk = k[2] - k[0], k[3] - k[1]
                tx = min(x + self.p(16), self.winfo_width() - gen - self.p(12))
                ty = y + self.p(14) if y + self.p(14) + yuk < self.winfo_height() else y - yuk - self.p(14)
                self.coords(t, tx, ty)
                k = self.bbox(t)
                arka = self.create_rectangle(k[0] - 8, k[1] - 6, k[2] + 8, k[3] + 6, fill=RENK["lacivert"],
                                             outline="", tags=("ipucu",))
                self.tag_lower(arka, t)
                return

    def _animasyon_kare(self, adim_ms):
        self.delete("animasyon")
        if self._animasyon_adim >= len(self.yol) or not self.winfo_exists():
            self._animasyon = None
            return
        d = self.yol[self._animasyon_adim]
        x, y = self.konumlar[d]
        r = self.p(8)
        self.create_oval(x - r, y - r, x + r, y + r, fill=RENK["kirmizi"], outline=RENK["beyaz"], width=self.p(3),
                         tags=("animasyon",))
        self.create_text(x, y - self.p(20), text=f"{self._animasyon_adim}. adım", fill=RENK["kirmizi_koyu"],
                         font=(YAZI, 9, "bold"), tags=("animasyon",))
        self._animasyon_adim += 1
        self._animasyon = self.after(adim_ms, lambda: self._animasyon_kare(adim_ms))
