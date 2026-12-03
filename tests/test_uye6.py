"""Üye 6: Kaynak paylaşımı oyunu ve Minimax testleri."""

from src.modul3_rekabetci.minimax import minimax, minimax_karar
from src.modul3_rekabetci.oyun_durumu import (
    BEKLE,
    MAX,
    MIN,
    OyunDurumu,
    acil_vaka_olustur,
    baslangic_durumu,
    dosyadan_baslangic_durumu,
)

KAYNAKLAR = {"bos_yogun_bakim_yatagi": 2, "bos_ameliyathane": 1, "hazir_cerrahi_ekip": 2}
TAM_IHTIYAC = {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1}
P001 = {"vaka_id": "P001", "oncelik_puani": 60.0, "kaynak_ihtiyaci": dict(TAM_IHTIYAC)}
P002 = {
    "vaka_id": "P002",
    "oncelik_puani": 45.0,
    "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 0, "ameliyathane": 1, "cerrahi_ekip": 1},
}


def _acil(puan=30):
    return acil_vaka_olustur("H001", puan, TAM_IHTIYAC, "AMELIYATHANE")


def test_baslangic_hamleleri():
    durum = baslangic_durumu(KAYNAKLAR, _acil(), [P001, P002])
    assert durum.sira == MAX
    assert durum.hamleler() == ["H001", BEKLE]


def test_uygula_orijinali_degistirmez():
    durum = baslangic_durumu(KAYNAKLAR, _acil(), [P001])
    yeni = durum.uygula("H001")
    assert durum.kaynaklar["bos_ameliyathane"] == 1
    assert yeni.kaynaklar["bos_ameliyathane"] == 0
    assert yeni.sira == MIN


def test_ameliyathane_bitince_terminal():
    durum = baslangic_durumu(KAYNAKLAR, _acil(), [P001, P002])
    yeni = durum.uygula("H001")
    assert yeni.terminal_mi()
    assert yeni.fayda() == 30


def test_iki_bekle_terminal():
    durum = baslangic_durumu(KAYNAKLAR, _acil(), [P001])
    assert durum.uygula(BEKLE).uygula(BEKLE).terminal_mi()


def test_max_once_oynarsa_acil_vakayi_secer():
    durum = baslangic_durumu(KAYNAKLAR, _acil(30), [P001, P002])
    karar = minimax_karar(durum, derinlik=10)
    # Elle hesap: H001 -> +30 ; BEKLE -> MIN P001 seçer -> -60. MAX +30'u seçer.
    assert karar["secilen_hamle"] == "H001"
    assert karar["minimax_skoru"] == 30
    assert karar["hamle_degerleri"] == {"H001": 30, BEKLE: -60}
    assert karar["secilen_hedef_birim"] == "AMELIYATHANE"
    assert karar["secilen_kaynak"] == TAM_IHTIYAC
    assert karar["genisletilen_dugum"] > 1


def test_min_once_oynarsa_yuksek_oncelikli_planli_vakayi_secer():
    durum = OyunDurumu(KAYNAKLAR, acil_vaka=_acil(30), planli_vakalar=[P001, P002], sira=MIN)
    karar = minimax_karar(durum, derinlik=10)
    assert karar["secilen_hamle"] == "P001"
    assert karar["minimax_skoru"] == -60


def test_minimax_fonksiyonu_dogrudan():
    durum = baslangic_durumu(KAYNAKLAR, _acil(30), [P001, P002])
    assert minimax(durum, 10, True) == 30


def test_gercek_veri_dosyalari_ile():
    durum = dosyadan_baslangic_durumu(_acil(85))
    karar = minimax_karar(durum, derinlik=10)
    assert karar["secilen_hamle"] == "H001"
    assert karar["minimax_skoru"] == 85
