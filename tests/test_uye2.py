"""Üye 2'nin PEAS ve hastane grafı modeline ait testler."""

from pathlib import Path

import pytest

from src.modul1_ajan.peas import (
    acil_koordinator_peas,
    ortam_ozellikleri,
    sedye_robotu_peas,
)
from src.modul2_arama.hastane_grafi import HastaneGrafi, graf_yukle
from src.ortak.sozlesme import dogrula_harita
from src.ortak.veri_io import json_oku

PROJE_KOKU = Path(__file__).resolve().parent.parent
GRAF_KLASORU = PROJE_KOKU / "data" / "graflar"


def test_peas_ajanlari_tam():
    koordinator = acil_koordinator_peas()
    robot = sedye_robotu_peas()
    for ajan in (koordinator, robot):
        assert set(ajan) == {"ajan_adi", "P", "E", "A", "S"}
        assert all(ajan[alan] for alan in ("P", "E", "A", "S"))


def test_ortam_ozellikleri_bes_boyut_icerir():
    ortam = ortam_ozellikleri()
    assert ortam == {
        "gozlemlenebilirlik": "kismen_gozlemlenebilir",
        "determinizm": "stokastik",
        "epizodiklik": "ardisik",
        "dinamizm": "dinamik",
        "ajan_sayisi": "coklu_ajan",
    }


@pytest.mark.parametrize("dosya,dugum_sayisi,kenar_sayisi", [
    ("ornek_harita.json", 7, 6),
    ("orta_harita.json", 12, 11),
    ("buyuk_harita.json", 18, 18),
])
def test_haritalar_sozlesmeye_uygun_ve_yuklenebilir(dosya, dugum_sayisi, kenar_sayisi):
    veri = json_oku(str(GRAF_KLASORU / dosya))
    assert dogrula_harita(veri) is True
    graf = graf_yukle(str(GRAF_KLASORU / dosya))
    assert len(graf.dugumler) == dugum_sayisi
    assert len(graf.kenarlar) == kenar_sayisi
    assert all("blok" in bilgi for bilgi in graf.dugumler.values())


def test_yonlu_ve_yonsuz_kenar_davranisi():
    dugumler = {
        "A": {"x": 0, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Koridor"},
        "B": {"x": 1, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Koridor"},
        "C": {"x": 2, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Koridor"},
    }
    graf = HastaneGrafi(dugumler, [
        {"kaynak": "A", "hedef": "B", "maliyet": 2, "yonlu": False},
        {"kaynak": "B", "hedef": "C", "maliyet": 3, "yonlu": True},
    ])
    assert graf.komsular("A") == [("B", 2)]
    assert graf.komsular("B") == [("A", 2), ("C", 3)]
    assert graf.komsular("C") == []


def test_koordinatlar_blok_ve_kat_bilgisi_dondurur():
    graf = graf_yukle(str(GRAF_KLASORU / "ornek_harita.json"))
    bilgi = graf.koordinatlar()["ACIL_GIRIS"]
    assert bilgi == {"x": 0, "y": 0, "kat": 1, "blok": "A Blok", "birim": "Acil Servis"}


def test_bilinmeyen_dugum_hata_verir():
    graf = graf_yukle(str(GRAF_KLASORU / "ornek_harita.json"))
    with pytest.raises(KeyError):
        graf.komsular("OLMAYAN_DUGUM")


def test_blok_alanı_eksikse_harita_reddedilir():
    veri = json_oku(str(GRAF_KLASORU / "ornek_harita.json"))
    del veri["dugumler"]["ACIL_GIRIS"]["blok"]
    with pytest.raises(ValueError, match="blok"):
        dogrula_harita(veri)


def test_katlar_arasi_gecis_asansor_veya_merdiven_ile_olmalidir():
    veri = json_oku(str(GRAF_KLASORU / "ornek_harita.json"))
    veri["kenarlar"].append({
        "kaynak": "ACIL_GIRIS", "hedef": "AMELIYATHANE_B2", "maliyet": 1, "yonlu": False
    })
    with pytest.raises(ValueError, match="asansör veya merdiven"):
        dogrula_harita(veri)


@pytest.mark.parametrize("dosya", ["ornek_harita.json", "orta_harita.json", "buyuk_harita.json"])
def test_haritalar_baglantili_ve_manhattan_sezgiseli_icin_uygun(dosya):
    graf = graf_yukle(str(GRAF_KLASORU / dosya))
    baslangic = next(iter(graf.dugumler))
    ziyaret = {baslangic}
    bekleyen = [baslangic]
    while bekleyen:
        mevcut = bekleyen.pop(0)
        for komsu, _ in graf.komsular(mevcut):
            if komsu not in ziyaret:
                ziyaret.add(komsu)
                bekleyen.append(komsu)
    assert ziyaret == set(graf.dugumler)

    # Her kenarda dakika maliyeti, yatay/dikey koordinat farkının toplamından
    # küçük değildir. Bu özellik Manhattan sezgiselinin aşırı tahmin yapmamasını sağlar.
    for kenar in graf.kenarlar:
        a = graf.dugum_bilgisi(kenar["kaynak"])
        b = graf.dugum_bilgisi(kenar["hedef"])
        manhattan = abs(a["x"] - b["x"]) + abs(a["y"] - b["y"])
        assert kenar["maliyet"] >= manhattan
