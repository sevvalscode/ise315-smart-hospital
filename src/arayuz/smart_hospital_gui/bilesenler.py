"""Tekrar kullanılan arayüz bileşenleri."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui.tema import RENK, YAZI, durum_renkleri, olcek

try:  # Grafikler isteğe bağlıdır; matplotlib yoksa arayüz yine çalışır.
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    MATPLOTLIB_VAR = True
except ImportError:  # pragma: no cover - ortam bağımlı
    MATPLOTLIB_VAR = False


class Kart(tk.Frame):
    """Beyaz, ince kenarlıklı içerik kartı. İçerik `self.icerik` içine yerleşir."""

    def __init__(self, ebeveyn, baslik: str | None = None, alt: str | None = None, dolgu: int = 14):
        super().__init__(ebeveyn, bg=RENK["beyaz"], highlightthickness=1,
                         highlightbackground=RENK["kenar"], highlightcolor=RENK["kenar"])
        if baslik:
            ust = tk.Frame(self, bg=RENK["beyaz"])
            ust.pack(fill="x", padx=dolgu, pady=(dolgu - 2, 0))
            ttk.Label(ust, text=baslik, style="KartBaslik.TLabel").pack(side="left")
            self.baslik_sag = tk.Frame(ust, bg=RENK["beyaz"])
            self.baslik_sag.pack(side="right")
            if alt:
                ttk.Label(self, text=alt, style="KartIkincil.TLabel", wraplength=900,
                          justify="left").pack(fill="x", padx=dolgu, pady=(2, 0))
        self.icerik = tk.Frame(self, bg=RENK["beyaz"])
        self.icerik.pack(fill="both", expand=True, padx=dolgu, pady=dolgu)


class Tablo(ttk.Frame):
    """Kaydırılabilir Treeview. sutunlar: [(kimlik, başlık, genişlik, hizalama)]."""

    def __init__(self, ebeveyn, sutunlar, yukseklik: int = 8, esnek: str | None = None):
        super().__init__(ebeveyn, style="Kart.TFrame")
        o = olcek(ebeveyn)
        self.agac = ttk.Treeview(self, columns=[s[0] for s in sutunlar], show="headings", height=yukseklik)
        for kimlik, baslik, genislik, hiza in sutunlar:
            self.agac.heading(kimlik, text=baslik, anchor=hiza)
            self.agac.column(kimlik, width=int(genislik * o), anchor=hiza, stretch=(kimlik == esnek) or esnek is None)
        kaydirma = ttk.Scrollbar(self, orient="vertical", command=self.agac.yview)
        self.agac.configure(yscrollcommand=kaydirma.set)
        self.agac.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")
        for durum in ("HAZIR", "TAMAM", "UYARI", "EKSİK", "HATA", "ATLANDI"):
            on, arka = durum_renkleri(durum)
            self.agac.tag_configure(durum, foreground=on, background=arka)
        self.agac.tag_configure("vurgu", background=RENK["kirmizi_acik"], foreground=RENK["kirmizi_koyu"])
        self.agac.tag_configure("secili", background=RENK["lacivert_acik"])

    def doldur(self, satirlar, etiketler=None, kimlikler=None):
        self.agac.delete(*self.agac.get_children())
        for i, satir in enumerate(satirlar):
            etiket = (etiketler[i],) if etiketler and etiketler[i] else ()
            iid = kimlikler[i] if kimlikler else None
            self.agac.insert("", "end", iid=iid, values=[("—" if d is None else d) for d in satir], tags=etiket)

    def secili(self):
        secim = self.agac.selection()
        return secim[0] if secim else None

    def satir_sayisi(self) -> int:
        return len(self.agac.get_children())


class GrafikAlani(tk.Frame):
    """matplotlib çizimi için çerçeve; kütüphane yoksa açıklayıcı mesaj gösterir."""

    def __init__(self, ebeveyn, genislik: float = 8, yukseklik: float = 4):
        super().__init__(ebeveyn, bg=RENK["beyaz"])
        self.figur = None
        self.tuval = None
        if MATPLOTLIB_VAR:
            self.figur = Figure(figsize=(genislik, yukseklik), dpi=96, facecolor=RENK["beyaz"])
            self.tuval = FigureCanvasTkAgg(self.figur, master=self)
            self.tuval.get_tk_widget().configure(bg=RENK["beyaz"], highlightthickness=0)
            self.tuval.get_tk_widget().pack(fill="both", expand=True)
            self.bos_mesaj("Grafik için hesaplamayı çalıştırın.")
        else:
            tk.Label(self, text="Grafikler için matplotlib gerekli:\npip install matplotlib",
                     bg=RENK["beyaz"], fg=RENK["ikincil"]).pack(expand=True, pady=40)

    def ciz(self, cizici, *args) -> bool:
        if not MATPLOTLIB_VAR:
            return False
        self.figur.clear()
        cizici(self.figur, *args)
        self.tuval.draw_idle()
        return True

    def bos_mesaj(self, metin: str):
        if not MATPLOTLIB_VAR:
            return
        self.figur.clear()
        self.figur.text(0.5, 0.5, metin, ha="center", va="center", color=RENK["ikincil"], fontsize=10)
        self.tuval.draw_idle()


def _bool_metni(deger) -> str:
    return {True: "Evet", False: "Hayır", None: "Bilinmiyor"}[deger]


BOOL_SECENEKLERI = ("Evet", "Hayır", "Bilinmiyor")


class HastaFormu(tk.Frame):
    """Veri sözleşmesine uygun hasta düzenleyici. Boş alan = bilinmeyen (null)."""

    def __init__(self, ebeveyn):
        super().__init__(ebeveyn, bg=RENK["beyaz"])
        self.alanlar: dict = {}
        self.girdiler: dict = {}
        satir = 0
        for anahtar, etiket, tip, birim in ad.HASTA_ALANLARI:
            sutun = (satir % 2) * 3
            r = satir // 2
            tk.Label(self, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=r * 2, column=sutun, sticky="w", padx=(0, 6), pady=(6, 0))
            degisken = tk.StringVar()
            if tip == "bool":
                giris = ttk.Combobox(self, textvariable=degisken, values=BOOL_SECENEKLERI, state="readonly", width=16)
            elif anahtar == "konum":
                giris = ttk.Combobox(self, textvariable=degisken, state="readonly", width=22)
            else:
                giris = ttk.Entry(self, textvariable=degisken, width=18)
            giris.grid(row=r * 2 + 1, column=sutun, sticky="we", padx=(0, 6))
            tk.Label(self, text=birim, bg=RENK["beyaz"], fg=RENK["gri"], font=(YAZI, 8)).grid(
                row=r * 2 + 1, column=sutun + 1, sticky="w", padx=(0, 18))
            self.alanlar[anahtar] = (degisken, tip)
            self.girdiler[anahtar] = giris
            satir += 1
        r = (satir + 1) // 2 * 2
        tk.Label(self, text="Kaynak ihtiyacı", bg=RENK["beyaz"], fg=RENK["lacivert"],
                 font=(YAZI, 9, "bold")).grid(row=r, column=0, sticky="w", pady=(12, 0))
        self.ihtiyac: dict = {}
        cerceve = tk.Frame(self, bg=RENK["beyaz"])
        cerceve.grid(row=r + 1, column=0, columnspan=6, sticky="w")
        for i, (alan, etiket) in enumerate((("yogun_bakim_yatagi", "Yoğun bakım yatağı"),
                                           ("ameliyathane", "Ameliyathane"), ("cerrahi_ekip", "Cerrahi ekip"))):
            tk.Label(cerceve, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=0, column=i * 2, padx=(0, 4), sticky="w")
            degisken = tk.StringVar(value="0")
            ttk.Spinbox(cerceve, from_=0, to=5, textvariable=degisken, width=4).grid(row=0, column=i * 2 + 1, padx=(0, 16))
            self.ihtiyac[alan] = degisken
        self._ek_alanlar: dict = {}

    def konumlari_ayarla(self, dugumler):
        self.girdiler["konum"].configure(values=list(dugumler))

    def yukle(self, hasta: dict):
        for anahtar, (degisken, tip) in self.alanlar.items():
            deger = ad.hasta_alan_degeri(hasta, anahtar)
            degisken.set(_bool_metni(deger) if tip == "bool" else ("" if deger is None else str(deger)))
            if tip not in ("bool",) and anahtar != "konum":
                self.girdiler[anahtar].configure(style="TEntry")
        for alan, degisken in self.ihtiyac.items():
            degisken.set(str(hasta.get("kaynak_ihtiyaci", {}).get(alan, 0)))
        self._ek_alanlar = {k: v for k, v in hasta.items()
                            if k not in {a.split(".")[0] for a, *_ in ad.HASTA_ALANLARI} | {"kaynak_ihtiyaci"}}

    def oku(self) -> dict:
        """Formu hasta sözlüğüne çevirir. Geçersiz alan ValueError yükseltir (alan vurgulanır)."""
        hasta = dict(self._ek_alanlar)
        hasta.setdefault("vaka_turu", "acil")
        hasta["tahlil"] = {}
        hatalar = []
        for anahtar, (degisken, tip) in self.alanlar.items():
            ham = degisken.get().strip().replace(",", ".")
            giris = self.girdiler[anahtar]
            try:
                if tip == "bool":
                    deger = {"Evet": True, "Hayır": False}.get(ham)
                elif tip == "metin":
                    deger = ham
                    if not ham:
                        raise ValueError("boş olamaz")
                elif ham == "":
                    deger = None
                elif tip == "tam":
                    sayi = float(ham)
                    if not sayi.is_integer():
                        raise ValueError("tam sayı olmalı")
                    deger = int(sayi)
                else:
                    deger = float(ham)
                if isinstance(giris, ttk.Entry) and not isinstance(giris, ttk.Combobox):
                    giris.configure(style="TEntry")
            except ValueError as h:
                if isinstance(giris, ttk.Entry) and not isinstance(giris, ttk.Combobox):
                    giris.configure(style="Hatali.TEntry")
                etiket = next(e for a, e, *_ in ad.HASTA_ALANLARI if a == anahtar)
                hatalar.append(f"{etiket}: '{ham}' geçersiz ({h})" if str(h) in ("boş olamaz", "tam sayı olmalı")
                               else f"{etiket}: '{ham}' sayı değil")
                continue
            if anahtar.startswith("tahlil."):
                hasta["tahlil"][anahtar.split(".", 1)[1]] = deger
            else:
                hasta[anahtar] = deger
        ihtiyac = {}
        for alan, degisken in self.ihtiyac.items():
            try:
                deger = int(degisken.get())
                if deger < 0:
                    raise ValueError
                ihtiyac[alan] = deger
            except ValueError:
                hatalar.append(f"Kaynak ihtiyacı {alan}: sıfır veya pozitif tam sayı olmalı")
        hasta["kaynak_ihtiyaci"] = ihtiyac
        if hatalar:
            raise ValueError("\n".join(hatalar))
        return hasta


class KaynakGirdisi(tk.Frame):
    """Boş kaynak sayıları için üç sayaç."""

    ETIKETLER = (("bos_yogun_bakim_yatagi", "Boş yoğun bakım yatağı"),
                 ("bos_ameliyathane", "Boş ameliyathane"), ("hazir_cerrahi_ekip", "Hazır cerrahi ekip"))

    def __init__(self, ebeveyn):
        super().__init__(ebeveyn, bg=RENK["beyaz"])
        self.degiskenler = {}
        for i, (anahtar, etiket) in enumerate(self.ETIKETLER):
            tk.Label(self, text=etiket, bg=RENK["beyaz"], fg=RENK["ikincil"], font=(YAZI, 9)).grid(
                row=0, column=i * 2, sticky="w", padx=(0, 4))
            degisken = tk.StringVar(value="0")
            ttk.Spinbox(self, from_=0, to=9, textvariable=degisken, width=4).grid(row=0, column=i * 2 + 1, padx=(0, 16))
            self.degiskenler[anahtar] = degisken

    def yukle(self, kaynaklar: dict):
        for anahtar, degisken in self.degiskenler.items():
            degisken.set(str(kaynaklar.get(anahtar, 0)))

    def oku(self) -> dict:
        sonuc = {}
        for anahtar, degisken in self.degiskenler.items():
            try:
                deger = int(degisken.get())
            except ValueError:
                raise ValueError(f"{anahtar}: tam sayı olmalı") from None
            if deger < 0:
                raise ValueError(f"{anahtar}: negatif olamaz")
            sonuc[anahtar] = deger
        return sonuc


def kaydirilabilir(ebeveyn) -> tuple:
    """Dikey kaydırılabilir alan döndürür: (dış çerçeve, iç çerçeve)."""
    dis = ttk.Frame(ebeveyn)
    tuval = tk.Canvas(dis, bg=RENK["zemin"], highlightthickness=0)
    kaydirma = ttk.Scrollbar(dis, orient="vertical", command=tuval.yview)
    ic = ttk.Frame(tuval)
    pencere = tuval.create_window((0, 0), window=ic, anchor="nw")
    ic.bind("<Configure>", lambda _e: tuval.configure(scrollregion=tuval.bbox("all")))
    tuval.bind("<Configure>", lambda e: tuval.itemconfigure(pencere, width=e.width))
    tuval.configure(yscrollcommand=kaydirma.set)
    tuval.pack(side="left", fill="both", expand=True)
    kaydirma.pack(side="right", fill="y")

    def tekerlek(olay):
        # Tablo ve metin kutuları kendi içeriklerini kaydırsın
        if isinstance(olay.widget, (ttk.Treeview, tk.Text, tk.Listbox)):
            return
        if not (tuval.winfo_exists() and ic.winfo_height() > tuval.winfo_height()):
            return
        if olay.num == 4:  # X11 yukarı
            adim = -1
        elif olay.num == 5:  # X11 aşağı
            adim = 1
        elif sys.platform == "darwin":  # macOS: delta küçük tam sayılardır
            adim = -olay.delta
        else:  # Windows: 120'nin katları
            adim = int(-olay.delta / 120) or (-1 if olay.delta > 0 else 1)
        tuval.yview_scroll(adim, "units")

    olaylar = ("<MouseWheel>", "<Button-4>", "<Button-5>")

    def bagla(_e):
        for o in olaylar:
            tuval.bind_all(o, tekerlek)

    def coz(_e):
        for o in olaylar:
            tuval.unbind_all(o)

    dis.bind("<Enter>", bagla)
    dis.bind("<Leave>", coz)
    return dis, ic
