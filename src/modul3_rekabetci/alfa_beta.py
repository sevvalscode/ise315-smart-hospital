"""Alfa-Beta budamalı Minimax algoritması."""

from math import inf
from operator import gt, lt

from src.modul3_rekabetci.oyun_durumu import BEKLE, MAX


def _ara(durum, derinlik: int, alfa: float, beta: float, maksimize_eden: bool):
    """Pencere içinde arar ve skor, hamle ve ziyaret sayısını döndürür."""
    if durum.terminal_mi():
        return durum.fayda(), None, 1
    if derinlik <= 0:
        return durum.degerlendir(), None, 1

    en_iyi_skor = -inf if maksimize_eden else inf
    daha_iyi = gt if maksimize_eden else lt
    en_iyi_hamle = None
    ziyaret_sayisi = 1

    for hamle in durum.hamleler():
        skor, _, alt_ziyaretler = _ara(
            durum.uygula(hamle), derinlik - 1, alfa, beta, not maksimize_eden
        )
        ziyaret_sayisi += alt_ziyaretler

        # Eşit skorda ilk hamleyi koru. Budanan bir dal yalnızca sınır döndürebilir.
        if en_iyi_hamle is None or daha_iyi(skor, en_iyi_skor):
            en_iyi_skor = skor
            en_iyi_hamle = hamle

        if maksimize_eden:
            alfa = max(alfa, en_iyi_skor)
        else:
            beta = min(beta, en_iyi_skor)
        if alfa >= beta:
            break

    return en_iyi_skor, en_iyi_hamle, ziyaret_sayisi


def alfa_beta(durum, derinlik: int, alfa: float, beta: float, maksimize_eden: bool) -> float:
    """Verilen pencerede Alfa-Beta skorunu veya skor sınırını döndürür."""
    skor, _, _ = _ara(durum, derinlik, alfa, beta, maksimize_eden)
    return skor


def alfa_beta_karar(durum, derinlik: int) -> dict:
    """En iyi hamleyi, kaynaklarını, kesin kök skorunu ve ziyaret sayısını döndürür.

    Minimax karar fonksiyonu gibi, oyun sürüyorsa en az bir hamleyi inceler.
    Ziyaret sayısına kök ve yapraklar dahildir.
    """
    skor, hamle, ziyaret_sayisi = _ara(
        durum, max(1, derinlik), -inf, inf, durum.sira == MAX
    )

    kaynaklar = {}
    hedef_birim = None
    if hamle is not None and hamle != BEKLE:
        vaka = durum._vaka_bul(hamle)
        kaynaklar = dict(vaka["kaynak_ihtiyaci"])
        hedef_birim = vaka.get("onerilen_birim")

    return {
        "secilen_hamle": hamle,
        "secilen_kaynak": kaynaklar,
        "secilen_hedef_birim": hedef_birim,
        "minimax_skoru": skor,
        "genisletilen_dugum": ziyaret_sayisi,
    }
