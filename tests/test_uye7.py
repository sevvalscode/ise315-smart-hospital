"""Statik değerlendirme, Alfa-Beta kararı ve budama ölçümleri."""

from math import inf

import pytest

from src.modul3_rekabetci.alfa_beta import alfa_beta, alfa_beta_karar
from src.modul3_rekabetci.budama_analizi import budama_analizi
from src.modul3_rekabetci.minimax import minimax_karar
from src.modul3_rekabetci.oyun_durumu import (
    BEKLE,
    MAX,
    MIN,
    acil_vaka_olustur,
    baslangic_durumu,
    dosyadan_baslangic_durumu,
)


def _ornek_durum():
    acil_vaka = acil_vaka_olustur(
        "H001",
        85,
        {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1},
        "AMELIYATHANE",
    )
    return dosyadan_baslangic_durumu(acil_vaka)


def _iki_ameliyathaneli_durum():
    durum = _ornek_durum()
    kaynaklar = {**durum.kaynaklar, "bos_ameliyathane": 2}
    return baslangic_durumu(kaynaklar, durum.acil_vaka, durum.planli_vakalar)


def test_derinlik_siniri_uygun_firsatlari_puanlar():
    durum = _iki_ameliyathaneli_durum()
    assert durum.degerlendir() == 12.5
    assert alfa_beta(durum, 0, -inf, inf, True) == 12.5

    # Acil vaka zaten atandı; yalnızca planlı tahsis fırsatı kaldı.
    assert durum.uygula("H001").degerlendir() == 55

    # P001 hem boş yatağa hem salona ihtiyaç duyar. Yatak yoksa fırsat P002'dir.
    yataksiz = baslangic_durumu(
        {**durum.kaynaklar, "bos_yogun_bakim_yatagi": 0},
        durum.acil_vaka,
        durum.planli_vakalar,
    )
    assert yataksiz.degerlendir() == -22.5


def test_terminal_durum_derinlik_sinirindan_once_puanlanir():
    durum = _ornek_durum().uygula(BEKLE).uygula(BEKLE)
    assert durum.degerlendir() == 12.5
    assert alfa_beta(durum, 0, -inf, inf, True) == 0
    assert alfa_beta_karar(durum, 2) == {
        "secilen_hamle": None,
        "secilen_kaynak": {},
        "secilen_hedef_birim": None,
        "minimax_skoru": 0,
        "genisletilen_dugum": 1,
    }


@pytest.mark.parametrize("ilk_oyuncu", (MAX, MIN))
@pytest.mark.parametrize("derinlik", (0, 1, 2, 3, 4, 8))
def test_alfa_beta_karari_minimax_ile_uyusur(ilk_oyuncu, derinlik):
    durum = _iki_ameliyathaneli_durum()
    if ilk_oyuncu == MIN:
        durum = durum.uygula(BEKLE)

    minimax = minimax_karar(durum, derinlik)
    alfa_beta = alfa_beta_karar(durum, derinlik)
    for alan in (
        "secilen_hamle", "secilen_kaynak", "secilen_hedef_birim", "minimax_skoru"
    ):
        assert alfa_beta[alan] == minimax[alan]
    assert alfa_beta["genisletilen_dugum"] <= minimax["genisletilen_dugum"]


def test_budanan_dalin_esit_siniri_ilk_hamleyi_degistirmez():
    ornek = _ornek_durum()
    acil = {**ornek.acil_vaka, "aciliyet_puani": 0}
    birinci, ikinci = ornek.planli_vakalar
    planli = [{**birinci, "oncelik_puani": 0}, ikinci]
    durum = baslangic_durumu(ornek.kaynaklar, acil, planli)

    # BEKLE dalının ilk cevabı 0, gerçek Minimax değeri ise -45'tir.
    assert minimax_karar(durum, 2)["hamle_degerleri"] == {"H001": 0, BEKLE: -45}
    sonuc = alfa_beta_karar(durum, 2)
    assert sonuc["secilen_hamle"] == "H001"
    assert sonuc["minimax_skoru"] == 0


def test_budama_tablosu_elle_cozulen_senaryoyu_dogrular():
    durum = _iki_ameliyathaneli_durum()
    satir = budama_analizi(durum, 2)

    assert satir["derinlik"] == 2
    assert satir["minimax"]["genisletilen_dugum"] == 9
    assert satir["alfa_beta"]["genisletilen_dugum"] == 7
    assert satir["alfa_beta"]["secilen_hamle"] == "H001"
    assert satir["alfa_beta"]["minimax_skoru"] == 25
    assert satir["budanan_dugum"] == 2
    assert satir["tasarruf_yuzdesi"] == pytest.approx(100 * 2 / 9)
    assert satir["minimax"]["sure_ms"] >= 0
    assert satir["alfa_beta"]["sure_ms"] >= 0
