"""Ana pencere: kenar çubuğu gezintisi, sayfa yönetimi, durum çubuğu, uygulama durumu."""

from __future__ import annotations

import copy
import os
import sys
import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu import senaryo as sn
from src.arayuz.masaustu.arkaplan import ArkaplanIsci
from src.arayuz.masaustu.tema import RENK, YAZI, olcek, stil_kur

PENCERE_BASLIGI = "Akıllı Hastane — Otonom Acil Müdahale Sistemi"


def _sayfa_siniflari():
    from src.arayuz.masaustu.sayfalar.arama import HaritaSayfasi, PerformansSayfasi
    from src.arayuz.masaustu.sayfalar.durum import DurumSayfasi
    from src.arayuz.masaustu.sayfalar.hasta import HastaSayfasi
    from src.arayuz.masaustu.sayfalar.karar import BulanikSayfasi, KuralSayfasi, OyunSayfasi
    from src.arayuz.masaustu.sayfalar.pano import PanoSayfasi
    from src.arayuz.masaustu.sayfalar.peas import PeasSayfasi
    from src.arayuz.masaustu.sayfalar.simulasyon import SimulasyonSayfasi

    return [
        PanoSayfasi, HastaSayfasi, HaritaSayfasi, PerformansSayfasi, PeasSayfasi,
        KuralSayfasi, BulanikSayfasi, OyunSayfasi, SimulasyonSayfasi, DurumSayfasi,
    ]


class Uygulama(tk.Tk):
    def __init__(self, veri: dict | None = None, gizli: bool = False):
        """gizli=True: pencere ekranda gösterilmez (otomatik testler için)."""
        super().__init__()
        if gizli:
            self.withdraw()
        self.title(PENCERE_BASLIGI)
        stil_kur(self)
        self.olcek = olcek(self)
        o = self.olcek
        en = min(int(1440 * o), self.winfo_screenwidth() - 40)
        boy = min(int(900 * o), self.winfo_screenheight() - 80)
        self.geometry(f"{en}x{boy}+10+10")
        self.minsize(min(int(1100 * o), en), min(int(680 * o), boy))
        if sys.platform == "win32" and not gizli:
            self.state("zoomed")
        self.veri = veri if veri is not None else ad.veri_yukle()
        self._abonelikler: dict = {}
        self._aktif_senaryo = sn.demo_senaryosu(self.veri)
        self.son_simulasyon = None
        self.son_tanilama = None
        self.tanilama_suruyor = False
        self.alt_surecler: set = set()  # çalışan pytest süreçleri (kapanışta sonlandırılır)
        self.sayfalar: dict = {}
        self.nav_dugmeleri: dict = {}
        self.aktif_sayfa = None
        self._kur()
        self.isci = ArkaplanIsci(self, self._mesgul_degisti)
        self.protocol("WM_DELETE_WINDOW", self.kapat)
        for i, sinif in enumerate(self.sayfa_siniflari[:10]):
            self.bind(f"<Control-Key-{(i + 1) % 10}>", lambda _e, a=sinif.anahtar: self.git(a))
        self.git("pano")

    # ------------------------------------------------------------- düzen
    def _kur(self):
        self.sayfa_siniflari = _sayfa_siniflari()
        kenar = tk.Frame(self, bg=RENK["lacivert"], width=int(262 * self.olcek))
        kenar.pack(side="left", fill="y")
        kenar.pack_propagate(False)
        logo = tk.Frame(kenar, bg=RENK["lacivert"])
        logo.pack(fill="x", padx=18, pady=(22, 18))
        tk.Label(logo, text="✚", bg=RENK["kirmizi"], fg=RENK["beyaz"], font=(YAZI, 16, "bold"),
                 width=2).pack(side="left")
        metin = tk.Frame(logo, bg=RENK["lacivert"])
        metin.pack(side="left", padx=10)
        tk.Label(metin, text="Akıllı Hastane", bg=RENK["lacivert"], fg=RENK["beyaz"],
                 font=(YAZI, 13, "bold")).pack(anchor="w")
        tk.Label(metin, text="Otonom Acil Müdahale", bg=RENK["lacivert"], fg="#A9B8CF",
                 font=(YAZI, 9)).pack(anchor="w")

        for i, sinif in enumerate(self.sayfa_siniflari):
            dugme = tk.Button(
                kenar, text=f"  {sinif.simge}   {sinif.baslik}", anchor="w", relief="flat", bd=0,
                bg=RENK["lacivert"], fg="#D5DEEA", activebackground=RENK["lacivert_2"],
                activeforeground=RENK["beyaz"], font=(YAZI, 10), padx=14, pady=8, cursor="hand2",
                command=lambda a=sinif.anahtar: self.git(a),
            )
            dugme.pack(fill="x")
            dugme.bind("<Enter>", lambda _e, d=dugme: d.configure(bg=RENK["lacivert_2"]) if d is not self._secili_dugme() else None)
            dugme.bind("<Leave>", lambda _e, d=dugme: d.configure(bg=RENK["lacivert"]) if d is not self._secili_dugme() else None)
            self.nav_dugmeleri[sinif.anahtar] = dugme
        tk.Label(kenar, text="ISE 315 · Yapay Zekâya Giriş\nÜye 11 · Masaüstü demo", bg=RENK["lacivert"],
                 fg="#7F92AE", font=(YAZI, 8), justify="left").pack(side="bottom", anchor="w", padx=18, pady=16)

        sag = ttk.Frame(self)
        sag.pack(side="left", fill="both", expand=True)
        # Durum çubuğu
        cubuk = tk.Frame(sag, bg=RENK["beyaz"], highlightthickness=1, highlightbackground=RENK["kenar"])
        cubuk.pack(side="bottom", fill="x")
        self.durum_etiketi = tk.Label(cubuk, text="Hazır.", bg=RENK["beyaz"], fg=RENK["ikincil"],
                                      font=(YAZI, 9), anchor="w", padx=12, pady=5)
        self.durum_etiketi.pack(side="left", fill="x", expand=True)
        self.ilerleme = ttk.Progressbar(cubuk, mode="indeterminate", length=140)
        self.senaryo_etiketi = tk.Label(cubuk, text="", bg=RENK["beyaz"], fg=RENK["lacivert"],
                                        font=(YAZI, 9, "bold"), padx=12)
        self.senaryo_etiketi.pack(side="right")
        self.ilerleme_kabi = cubuk
        self.alan = ttk.Frame(sag)
        self.alan.pack(fill="both", expand=True)
        self._senaryo_etiketini_guncelle()

    def _secili_dugme(self):
        return self.nav_dugmeleri.get(self.aktif_sayfa)

    # ----------------------------------------------------------- gezinti
    def git(self, anahtar: str):
        if anahtar not in self.sayfalar:
            sinif = next(s for s in self.sayfa_siniflari if s.anahtar == anahtar)
            self.sayfalar[anahtar] = sinif(self.alan, self)
        if self.aktif_sayfa and self.aktif_sayfa in self.sayfalar:
            self.sayfalar[self.aktif_sayfa].pack_forget()
        for a, d in self.nav_dugmeleri.items():
            secili = a == anahtar
            d.configure(bg=RENK["kirmizi"] if secili else RENK["lacivert"],
                        fg=RENK["beyaz"] if secili else "#D5DEEA",
                        font=(YAZI, 10, "bold" if secili else "normal"))
        self.aktif_sayfa = anahtar
        sayfa = self.sayfalar[anahtar]
        sayfa.pack(fill="both", expand=True)
        sayfa.goster()
        return sayfa

    # ------------------------------------------------- durum / olaylar
    @property
    def aktif_senaryo(self) -> dict:
        return self._aktif_senaryo

    @aktif_senaryo.setter
    def aktif_senaryo(self, senaryo: dict):
        self._aktif_senaryo = copy.deepcopy(senaryo)
        self._senaryo_etiketini_guncelle()
        self.yayinla("senaryo")

    def _senaryo_etiketini_guncelle(self):
        s = self._aktif_senaryo
        self.senaryo_etiketi.configure(
            text=f"Aktif senaryo: {s['senaryo_id']} · hasta {s['hasta']['hasta_id']} · {s['harita_adi']} harita")

    def abone(self, olay: str, geri_cagri):
        self._abonelikler.setdefault(olay, []).append(geri_cagri)

    def yayinla(self, olay: str, *args):
        for geri_cagri in self._abonelikler.get(olay, []):
            geri_cagri(*args)

    def bildir(self, metin: str, tur: str = "bilgi"):
        renk = {"bilgi": RENK["ikincil"], "basari": RENK["yesil"], "uyari": RENK["amber"],
                "hata": RENK["kirmizi"]}[tur]
        self.durum_etiketi.configure(text=metin, fg=renk)
        self.son_bildirim = (metin, tur)

    def _mesgul_degisti(self, mesgul: bool):
        if mesgul:
            if not self.ilerleme.winfo_ismapped():
                self.ilerleme.pack(side="right", padx=8, before=self.senaryo_etiketi)
                self.ilerleme.start(12)
            self.configure(cursor="watch")
        else:
            self.ilerleme.stop()
            self.ilerleme.pack_forget()
            self.configure(cursor="")

    def kapat(self):
        for surec in list(self.alt_surecler):
            try:
                surec.kill()
            except OSError:
                pass
        self.isci.kapat()
        self.destroy()


def baslat() -> None:
    """Uygulamayı proje kökünde başlatır (Üye 5'in göreli veri yolları için)."""
    os.chdir(ad.PROJE_KOKU)
    if str(ad.PROJE_KOKU) not in sys.path:
        sys.path.insert(0, str(ad.PROJE_KOKU))
    try:
        veri = ad.veri_yukle()
    except Exception as hata:  # veri bozuksa açıklayıcı pencere göster
        kok = tk.Tk()
        kok.withdraw()
        from tkinter import messagebox

        messagebox.showerror(PENCERE_BASLIGI, f"Veri dosyaları yüklenemedi:\n\n{type(hata).__name__}: {hata}")
        kok.destroy()
        raise SystemExit(1) from hata
    if sys.platform == "win32":
        try:  # Yüksek DPI ekranlarda bulanık yazıyı önle
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    uygulama = Uygulama(veri)
    uygulama.mainloop()
