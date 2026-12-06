"""Tüm sayfaların ortak tabanı."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.arayuz.masaustu.bilesenler import SayfaBasligi, kaydirilabilir
from src.arayuz.masaustu.tema import RENK, YAZI


class Sayfa(ttk.Frame):
    anahtar = ""
    baslik = ""
    alt_baslik = ""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn)
        self.app = app
        dis, self.govde = kaydirilabilir(self)
        dis.pack(fill="both", expand=True)
        self.ust = SayfaBasligi(self.govde, self.baslik, self.alt_baslik)
        self.ust.pack(fill="x", padx=24, pady=(20, 12))
        self.icerik = ttk.Frame(self.govde)
        self.icerik.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        self.olustur()

    def olustur(self):  # alt sınıflar doldurur
        raise NotImplementedError

    def goster(self):
        """Sayfa her açıldığında çağrılır."""


def uyari_bandi(ebeveyn) -> tk.Label:
    """Sayfa içi bilgi/hata bandı (modal pencere kullanılmaz)."""
    return tk.Label(ebeveyn, text="", anchor="w", justify="left", font=(YAZI, 10), padx=12, pady=6,
                    bg=RENK["zemin"], fg=RENK["metin"], wraplength=1000)


def bant_ayarla(bant: tk.Label, metin: str, tur: str = "bilgi"):
    renkler = {
        "bilgi": (RENK["lacivert"], RENK["lacivert_acik"]),
        "basari": (RENK["yesil"], RENK["yesil_acik"]),
        "uyari": (RENK["amber"], RENK["amber_acik"]),
        "hata": (RENK["kirmizi_koyu"], RENK["kirmizi_acik"]),
    }
    on, arka = renkler[tur]
    bant.configure(text=metin, fg=on, bg=arka)
    bant.tur = tur
