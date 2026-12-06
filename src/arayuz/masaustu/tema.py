"""Tıbbi tasarım sistemi: lacivert, kırmızı, beyaz ve açık gri."""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

RENK = {
    "lacivert": "#0B2545",
    "lacivert_2": "#13315C",
    "lacivert_3": "#1F4E89",
    "lacivert_acik": "#E8EEF6",
    "kirmizi": "#C8102E",
    "kirmizi_koyu": "#9E0C24",
    "kirmizi_acik": "#FBE9EC",
    "beyaz": "#FFFFFF",
    "zemin": "#F2F4F7",
    "kenar": "#D9DEE5",
    "gri": "#8A94A6",
    "gri_acik": "#E4E8EE",
    "metin": "#1B2430",
    "ikincil": "#5B6472",
    # Yalnızca durum anlamı için (her zaman metin etiketiyle birlikte)
    "yesil": "#1E7B4F",
    "yesil_acik": "#E6F4EC",
    "amber": "#9A6206",
    "amber_acik": "#FDF3E1",
}

# Grafik serileri: doğrulanmış kategorik palet, sabit sırada (algoritma kimliği).
SERI = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]
ALGORITMA_RENGI = dict(zip(["BFS", "DFS", "UCS", "Greedy Best-First", "A*"], SERI))

DURUM_RENKLERI = {
    "HAZIR": ("yesil", "yesil_acik"),
    "TAMAM": ("yesil", "yesil_acik"),
    "UYARI": ("amber", "amber_acik"),
    "EKSİK": ("kirmizi", "kirmizi_acik"),
    "HATA": ("kirmizi", "kirmizi_acik"),
    "ATLANDI": ("ikincil", "gri_acik"),
    "CALISIYOR": ("lacivert_3", "lacivert_acik"),
    "BEKLIYOR": ("gri", "zemin"),
}
DURUM_SIMGESI = {
    "HAZIR": "✓", "TAMAM": "✓", "UYARI": "!", "EKSİK": "✕", "HATA": "✕",
    "ATLANDI": "–", "CALISIYOR": "…", "BEKLIYOR": "○",
}

YAZI = "Segoe UI"
SABIT_YAZI = "Consolas"


def olcek(widget) -> float:
    """Ekran DPI ölçeği (96 DPI = 1.0). Piksel ölçüleri bununla çarpılır."""
    try:
        return max(1.0, widget.winfo_fpixels("1i") / 96.0)
    except Exception:
        return 1.0


def durum_renkleri(durum: str) -> tuple:
    on, arka = DURUM_RENKLERI.get(durum, ("ikincil", "zemin"))
    return RENK[on], RENK[arka]


def stil_kur(kok) -> ttk.Style:
    stil = ttk.Style(kok)
    stil.theme_use("clam")
    R = RENK
    kok.configure(bg=R["zemin"])
    # Varsayılan adlandırılmış yazı tiplerini değiştir (option_add("*Font") ttk stil yazılarını ezdiği için kullanılmaz)
    for ad in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        try:
            tkfont.nametofont(ad).configure(family=YAZI, size=10)
        except tk.TclError:
            pass
    kok.option_add("*TCombobox*Listbox.font", (YAZI, 10))

    stil.configure(".", background=R["zemin"], foreground=R["metin"], font=(YAZI, 10),
                   bordercolor=R["kenar"], lightcolor=R["kenar"], darkcolor=R["kenar"],
                   troughcolor=R["gri_acik"], focuscolor=R["lacivert_3"])
    stil.configure("TFrame", background=R["zemin"])
    stil.configure("Kart.TFrame", background=R["beyaz"])
    stil.configure("TLabel", background=R["zemin"], foreground=R["metin"])
    stil.configure("Kart.TLabel", background=R["beyaz"])
    stil.configure("KartIkincil.TLabel", background=R["beyaz"], foreground=R["ikincil"], font=(YAZI, 9))
    stil.configure("KartBaslik.TLabel", background=R["beyaz"], foreground=R["lacivert"], font=(YAZI, 11, "bold"))
    stil.configure("SayfaBaslik.TLabel", font=(YAZI, 18, "bold"), foreground=R["lacivert"])
    stil.configure("SayfaAlt.TLabel", font=(YAZI, 10), foreground=R["ikincil"])
    stil.configure("MetrikDeger.TLabel", background=R["beyaz"], foreground=R["lacivert"], font=(YAZI, 20, "bold"))
    stil.configure("MetrikEtiket.TLabel", background=R["beyaz"], foreground=R["ikincil"], font=(YAZI, 9, "bold"))

    for ad, arka, on, aktif in (
        ("Birincil", R["lacivert"], R["beyaz"], R["lacivert_3"]),
        ("Tehlike", R["kirmizi"], R["beyaz"], R["kirmizi_koyu"]),
    ):
        stil.configure(f"{ad}.TButton", background=arka, foreground=on, borderwidth=0,
                       focusthickness=0, padding=(14, 7), font=(YAZI, 10, "bold"))
        stil.map(f"{ad}.TButton",
                 background=[("disabled", R["gri"]), ("pressed", aktif), ("active", aktif)],
                 foreground=[("disabled", R["gri_acik"])])
    stil.configure("Ikincil.TButton", background=R["beyaz"], foreground=R["lacivert"],
                   bordercolor=R["kenar"], padding=(12, 6), font=(YAZI, 10))
    stil.map("Ikincil.TButton", background=[("active", R["lacivert_acik"]), ("disabled", R["zemin"])],
             foreground=[("disabled", R["gri"])])

    stil.configure("TCheckbutton", background=R["zemin"])
    stil.configure("Kart.TCheckbutton", background=R["beyaz"])
    stil.configure("Kart.TRadiobutton", background=R["beyaz"])
    stil.configure("TEntry", fieldbackground=R["beyaz"], padding=4)
    stil.configure("TCombobox", fieldbackground=R["beyaz"], padding=3)
    stil.configure("TSpinbox", fieldbackground=R["beyaz"], padding=3)
    stil.configure("Hatali.TEntry", fieldbackground=R["kirmizi_acik"], bordercolor=R["kirmizi"])

    stil.configure("Treeview", background=R["beyaz"], fieldbackground=R["beyaz"], rowheight=int(26 * olcek(kok)),
                   bordercolor=R["kenar"], font=(YAZI, 10))
    stil.configure("Treeview.Heading", background=R["lacivert_acik"], foreground=R["lacivert"],
                   font=(YAZI, 9, "bold"), relief="flat", padding=(6, 5))
    stil.map("Treeview", background=[("selected", R["lacivert_3"])], foreground=[("selected", R["beyaz"])])
    stil.map("Treeview.Heading", background=[("active", R["gri_acik"])])

    stil.configure("TNotebook", background=R["zemin"], borderwidth=0, tabmargins=(0, 4, 0, 0))
    stil.configure("TNotebook.Tab", background=R["gri_acik"], foreground=R["ikincil"], padding=(14, 6),
                   font=(YAZI, 10))
    stil.map("TNotebook.Tab", background=[("selected", R["beyaz"])], foreground=[("selected", R["lacivert"])])

    stil.configure("Horizontal.TProgressbar", background=R["kirmizi"], troughcolor=R["gri_acik"],
                   bordercolor=R["gri_acik"], lightcolor=R["kirmizi"], darkcolor=R["kirmizi"])
    stil.configure("TScale", background=R["beyaz"])
    stil.configure("TLabelframe", background=R["beyaz"])
    return stil
