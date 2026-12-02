
import pytest

from src.modul2_arama.hastane_grafi import graf_yukle
from src.modul2_arama.karsilastirma import (
    algoritmalari_karsilastir,
    performans_olc,
    tum_senaryolari_calistir
)


@pytest.fixture
def graf():
    return graf_yukle("data/graflar/ornek_harita.json")


def test_algoritma_sayisi(graf):
    sonuclar = algoritmalari_karsilastir(
        graf, "ACIL_GIRIS", "AMELIYATHANE_B2"
    )

    assert len(sonuclar) == 5


def test_algoritma_isimleri(graf):
    sonuclar = algoritmalari_karsilastir(
        graf, "ACIL_GIRIS", "AMELIYATHANE_B2"
    )

    isimler = [sonuc["algoritma"] for sonuc in sonuclar]

    assert isimler == [
        "BFS", "DFS", "UCS", "Greedy Best-First", "A*"
    ]


def test_yol_maliyeti(graf):
    sonuclar = algoritmalari_karsilastir(
        graf, "ACIL_GIRIS", "AMELIYATHANE_B2"
    )

    for sonuc in sonuclar:
        assert sonuc["maliyet"] == 13


def test_yol_baslangic_ve_hedef(graf):
    sonuclar = algoritmalari_karsilastir(
        graf, "ACIL_GIRIS", "AMELIYATHANE_B2"
    )

    for sonuc in sonuclar:
        assert sonuc["yol"][0] == "ACIL_GIRIS"
        assert sonuc["yol"][-1] == "AMELIYATHANE_B2"


def test_performans_olcumu(graf):
    sonuclar = performans_olc(
        graf, "ACIL_GIRIS", "AMELIYATHANE_B2", 10
    )

    assert len(sonuclar) == 5

    for sonuc in sonuclar:
        assert sonuc["tekrar"] == 10
        assert sonuc["ortalama_sure"] >= 0
        assert sonuc["ortalama_sure_ms"] == pytest.approx(
            sonuc["ortalama_sure"] * 1000
        )
        assert sonuc["genisletilen_dugum"] > 0


def test_gecersiz_tekrar(graf):
    with pytest.raises(ValueError):
        performans_olc(
            graf, "ACIL_GIRIS", "AMELIYATHANE_B2", 0
        )


def test_tum_senaryolar():
    sonuclar = tum_senaryolari_calistir(tekrar=2)

    assert len(sonuclar) == 45

    for sonuc in sonuclar:
        assert sonuc["harita"] in ["Kucuk", "Orta", "Buyuk"]
        assert sonuc["tekrar"] == 2
        assert sonuc["maliyet"] is not None
        assert sonuc["yol"][0] == sonuc["baslangic"]
        assert sonuc["yol"][-1] == sonuc["hedef"]
