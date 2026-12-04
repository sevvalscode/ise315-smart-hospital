"""Minimax ile Alfa-Beta'nın genişletme/budama farkını ölçer."""

from threading import Lock
from time import perf_counter

from src.modul3_rekabetci.alfa_beta import alfa_beta_karar
from src.modul3_rekabetci.minimax import minimax_karar

_minimax_olcum_kilidi = Lock()


def budama_analizi(durum, derinlik: int) -> dict:
    """Aynı durum ve derinlik için bir budama tablosu satırı üretir."""
    # Eşzamanlı analizler Minimax'ın paylaşılan düğüm sayacını bozmasın.
    with _minimax_olcum_kilidi:
        baslangic = perf_counter()
        minimax_sonuc = minimax_karar(durum, derinlik)
        minimax_sure_ms = (perf_counter() - baslangic) * 1000

    baslangic = perf_counter()
    alfa_beta_sonuc = alfa_beta_karar(durum, derinlik)
    alfa_beta_sure_ms = (perf_counter() - baslangic) * 1000

    minimax_dugum = minimax_sonuc["genisletilen_dugum"]
    budanan_dugum = minimax_dugum - alfa_beta_sonuc["genisletilen_dugum"]
    return {
        "derinlik": derinlik,
        "minimax": {**minimax_sonuc, "sure_ms": minimax_sure_ms},
        "alfa_beta": {**alfa_beta_sonuc, "sure_ms": alfa_beta_sure_ms},
        "budanan_dugum": budanan_dugum,
        "tasarruf_yuzdesi": 100 * budanan_dugum / minimax_dugum,
    }
