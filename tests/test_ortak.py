"""Ortak veri okuma ve sözleşme doğrulama testleri (pytest ile çalıştırılır)."""

from pathlib import Path

import pytest

from src.ortak import sozlesme
from src.ortak.veri_io import json_oku

PROJE_KOKU = Path(__file__).resolve().parent.parent
VERI_YOLU = PROJE_KOKU / "data"


def _verileri_oku():
    """Beş veri dosyasını okur ve doğrulama için sözlük döndürür."""
    return {
        "harita": json_oku(str(VERI_YOLU / "graflar" / "ornek_harita.json")),
        "hastalar": json_oku(str(VERI_YOLU / "hastalar" / "ornek_hastalar.json")),
        "kurallar": json_oku(str(VERI_YOLU / "kurallar" / "ornek_kurallar.json")),
        "kaynaklar": json_oku(str(VERI_YOLU / "kaynaklar" / "kaynaklar.json")),
        "planli_vakalar": json_oku(str(VERI_YOLU / "kaynaklar" / "planli_vakalar.json")),
    }


def test_json_oku_ornek_harita() -> None:
    """Örnek harita JSON'u hatasız okunur."""
    harita = json_oku(str(VERI_YOLU / "graflar" / "ornek_harita.json"))
    assert isinstance(harita, dict)
    assert harita["harita_adi"] == "Kucuk_Test_Hastanesi"


def test_sozlesme_eksik_anahtar() -> None:
    """Eksik zorunlu anahtar doğrulama hatası üretir."""
    with pytest.raises(ValueError):
        sozlesme.dogrula_harita({"harita_adi": "Eksik_Harita"})


def test_capraz_dogrula_ornek_veriler() -> None:
    """Beş örnek JSON dosyası birlikte tutarlıdır."""
    veriler = _verileri_oku()

    sozlesme.dogrula_harita(veriler["harita"])
    sozlesme.dogrula_hastalar(veriler["hastalar"])
    sozlesme.dogrula_kurallar(veriler["kurallar"])
    sozlesme.dogrula_kaynaklar(veriler["kaynaklar"])
    sozlesme.dogrula_planli_vakalar(veriler["planli_vakalar"])

    # Uyuşmazlık yoksa None döner ve hata yükseltmez.
    sonuc = sozlesme.capraz_dogrula(
        veriler["harita"],
        veriler["hastalar"],
        veriler["kurallar"],
        veriler["kaynaklar"],
        veriler["planli_vakalar"],
    )
    assert sonuc is None
