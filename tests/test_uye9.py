"""Üye 9'un çıkarım motoru ve açıklama modülüne ait testler."""

from pathlib import Path

import pytest

from src.modul4_kural.aciklama import karar_aciklamasi
from src.modul4_kural.cikarim_motoru import (
    Degerlendirme,
    _duzlestir,
    _kosul_degerlendir,
    _kural_degerlendir,
    _kurallari_normalize_et,
    _olgulari_genislet,
    ileri_zincirleme,
)
from src.ortak.veri_io import json_oku

PROJE_KOKU = Path(__file__).resolve().parent.parent
KURAL_DOSYASI = PROJE_KOKU / "data" / "kurallar" / "ornek_kurallar.json"
HASTA_DOSYASI = PROJE_KOKU / "data" / "hastalar" / "ornek_hastalar.json"


# --- Hasta sözlüğünü düzleştirme ---

def test_duzlestir_tahlili_ust_seviyeye_acar():
    hasta = {
        "hasta_id": "H001", "nabiz": 124,
        "tahlil": {"troponin_yuksek": True, "lokosit": None},
    }
    olgular = _duzlestir(hasta)
    assert olgular["troponin_yuksek"] is True
    assert olgular["lokosit"] is None
    assert olgular["nabiz"] == 124
    assert "tahlil" not in olgular


def test_duzlestir_ust_ic_cakismada_hata_verir():
    hasta = {"lokosit": 5, "tahlil": {"troponin_yuksek": True, "lokosit": None}}
    with pytest.raises(ValueError, match="çakışması"):
        _duzlestir(hasta)


# --- Tek koşul değerlendirme ---

@pytest.mark.parametrize("olgu,operator,hedef,beklenen", [
    (120, ">=", 120, Degerlendirme.DOGRU),
    (119, ">=", 120, Degerlendirme.YANLIS),
    (True, "==", True, Degerlendirme.DOGRU),
    (True, "!=", False, Degerlendirme.DOGRU),
    (5.0, "<", 10, Degerlendirme.DOGRU),
])
def test_kosul_degerlendir_operatorler(olgu, operator, hedef, beklenen):
    olgular = {"alan": olgu}
    kosul = {"alan": "alan", "operator": operator, "deger": hedef}
    assert _kosul_degerlendir(kosul, olgular, "K01") is beklenen


def test_kosul_degerlendir_none_degeri_bilinmiyor_doner():
    kosul = {"alan": "lokosit", "operator": ">", "deger": 12}
    assert (
        _kosul_degerlendir(kosul, {"lokosit": None}, "K01")
        is Degerlendirme.BILINMIYOR
    )


def test_kosul_degerlendir_olmayan_alan_key_error():
    kosul = {"alan": "yok", "operator": "==", "deger": 1}
    with pytest.raises(KeyError, match="tanımlı değil"):
        _kosul_degerlendir(kosul, {"nabiz": 70}, "K99")


def test_kosul_degerlendir_bilinmeyen_operator_value_error():
    kosul = {"alan": "nabiz", "operator": "~", "deger": 70}
    with pytest.raises(ValueError, match="bilinmeyen operatör"):
        _kosul_degerlendir(kosul, {"nabiz": 70}, "K99")


# --- Kural değerlendirme (AND/OR üç-değerli mantık) ---

def _kural(kural_id, birlestirme, kosullar, oncelik=1):
    return {
        "kural_id": kural_id, "oncelik": oncelik,
        "kosul_birlestirme": birlestirme, "kosullar": kosullar,
        "sonuc_on_tani": "X", "risk_seviyesi": "ORTA", "onerilen_birim": "ACIL",
    }


def test_and_baskin_yanlis_iz_bos():
    """K07 testi: kural kesin YANLIS ise bilinmeyenler ize girmemeli."""
    kural = _kural("K07", "AND", [
        {"alan": "gogus_agrisi", "operator": "==", "deger": True},
        {"alan": "lokosit", "operator": ">", "deger": 12},
    ])
    iz = set()
    sonuc = _kural_degerlendir(kural, {"gogus_agrisi": False, "lokosit": None}, iz)
    assert sonuc is Degerlendirme.YANLIS
    assert iz == set()


def test_and_bilinmeyen_varsa_belirsiz_ize_eklenir():
    kural = _kural("K02", "AND", [
        {"alan": "nabiz", "operator": ">=", "deger": 120},
        {"alan": "lokosit", "operator": ">", "deger": 12},
    ])
    iz = set()
    sonuc = _kural_degerlendir(kural, {"nabiz": 124, "lokosit": None}, iz)
    assert sonuc is Degerlendirme.BILINMIYOR
    assert iz == {("K02", "lokosit")}


def test_or_baskin_dogru_iz_bos():
    kural = _kural("K03", "OR", [
        {"alan": "nabiz", "operator": ">=", "deger": 120},
        {"alan": "lokosit", "operator": ">", "deger": 12},
    ])
    iz = set()
    sonuc = _kural_degerlendir(kural, {"nabiz": 124, "lokosit": None}, iz)
    assert sonuc is Degerlendirme.DOGRU
    assert iz == set()


def test_or_bilinmeyen_belirsiz_ize_eklenir():
    kural = _kural("K04", "OR", [
        {"alan": "gogus_agrisi", "operator": "==", "deger": True},
        {"alan": "lokosit", "operator": ">", "deger": 12},
    ])
    iz = set()
    sonuc = _kural_degerlendir(kural, {"gogus_agrisi": False, "lokosit": None}, iz)
    assert sonuc is Degerlendirme.BILINMIYOR
    assert iz == {("K04", "lokosit")}


def test_gecersiz_birlestirme_value_error():
    kural = _kural("KX", "XOR", [{"alan": "nabiz", "operator": ">=", "deger": 120}])
    with pytest.raises(ValueError, match="AND veya OR"):
        _kural_degerlendir(kural, {"nabiz": 125}, set())


# --- Normalize (on_tani adaptörü) ---

def test_normalize_on_tani_kosulunu_turetilmis_olguya_cevirir():
    kurallar = [{
        "kural_id": "KX", "oncelik": 1, "kosul_birlestirme": "AND",
        "kosullar": [{"alan": "on_tani", "operator": "==", "deger": "Akut X"}],
        "sonuc_on_tani": "Y", "risk_seviyesi": "YUKSEK", "onerilen_birim": "A",
    }]
    norm = _kurallari_normalize_et(kurallar)
    assert norm[0]["kosullar"][0] == {"alan": "Akut X", "operator": "==", "deger": True}
    assert kurallar[0]["kosullar"][0]["alan"] == "on_tani"


def test_normalize_on_tani_denklik_disi_operator_value_error():
    kurallar = [{
        "kural_id": "KX", "oncelik": 1, "kosul_birlestirme": "AND",
        "kosullar": [{"alan": "on_tani", "operator": "!=", "deger": "X"}],
        "sonuc_on_tani": "Y", "risk_seviyesi": "ORTA", "onerilen_birim": "A",
    }]
    with pytest.raises(ValueError, match="'on_tani' alanında"):
        _kurallari_normalize_et(kurallar)


# --- Olguları türetilmiş alanlarla genişletme ---

def test_genislet_turetilmis_alanlari_false_olarak_ekler():
    kurallar = [_kural("K1", "AND", [{"alan": "a", "operator": "==", "deger": 1}])]
    kurallar[0]["sonuc_on_tani"] = "Yeni Tanı"
    genis = _olgulari_genislet({"a": 1}, kurallar)
    assert genis["Yeni Tanı"] is False
    assert genis["a"] == 1


def test_genislet_hasta_alaniyla_cakismada_hata_verir():
    kurallar = [_kural("K1", "AND", [{"alan": "x", "operator": "==", "deger": 1}])]
    kurallar[0]["sonuc_on_tani"] = "nabiz"
    with pytest.raises(ValueError, match="çakışıyor"):
        _olgulari_genislet({"nabiz": 70}, kurallar)


# --- İleri zincirleme (tüm döngü) ---

def test_zincirleme_turetilmis_olgu_sonraki_turda_kurali_atesletir():
    olgular = {"nabiz": 125, "gogus_agrisi": True, "troponin_yuksek": True}
    kurallar = [
        _kural("K01", "AND", [
            {"alan": "nabiz", "operator": ">=", "deger": 120},
            {"alan": "gogus_agrisi", "operator": "==", "deger": True},
        ], oncelik=2),
        _kural("K02", "AND", [
            {"alan": "troponin_yuksek", "operator": "==", "deger": True},
        ], oncelik=2),
        _kural("K03", "AND", [
            {"alan": "Taşikardi", "operator": "==", "deger": True},
            {"alan": "Kardiyak Risk", "operator": "==", "deger": True},
        ], oncelik=1),
    ]
    kurallar[0]["sonuc_on_tani"] = "Taşikardi"
    kurallar[1]["sonuc_on_tani"] = "Kardiyak Risk"
    kurallar[2]["sonuc_on_tani"] = "Akut MI"
    kurallar[2]["risk_seviyesi"] = "YUKSEK"

    sonuc = ileri_zincirleme(olgular, kurallar)
    assert set(sonuc["ateslenen_kurallar"]) == {"K01", "K02", "K03"}
    assert sonuc["ateslenen_kurallar"][-1] == "K03"
    assert sonuc["on_tani"] == "Akut MI"
    assert sonuc["risk_seviyesi"] == "YUKSEK"


def test_ana_karar_en_yuksek_riski_secer_son_atesleneni_degil():
    """Son ateşlenen genelde en düşük öncelikli olur; triyajda yanıltıcıdır."""
    olgular = {"a": 1, "b": 1}
    kurallar = [
        _kural("K-YUKSEK", "AND", [{"alan": "a", "operator": "==", "deger": 1}], oncelik=1),
        _kural("K-DUSUK", "AND", [{"alan": "b", "operator": "==", "deger": 1}], oncelik=5),
    ]
    kurallar[0]["sonuc_on_tani"] = "A-Tanı"; kurallar[0]["risk_seviyesi"] = "YUKSEK"
    kurallar[1]["sonuc_on_tani"] = "B-Tanı"; kurallar[1]["risk_seviyesi"] = "DUSUK"
    sonuc = ileri_zincirleme(olgular, kurallar)
    assert sonuc["ateslenen_kurallar"] == ["K-YUKSEK", "K-DUSUK"]
    assert sonuc["on_tani"] == "A-Tanı"  # son ateşlenen "B-Tanı" olsa bile


def test_ana_karar_ozgulluk_esitlikte_cok_kosullu_kazanir():
    olgular = {"a": 1, "b": 1, "c": 1}
    kurallar = [
        _kural("K1", "AND", [{"alan": "a", "operator": "==", "deger": 1}], oncelik=1),
        _kural("K2", "AND", [
            {"alan": "a", "operator": "==", "deger": 1},
            {"alan": "b", "operator": "==", "deger": 1},
            {"alan": "c", "operator": "==", "deger": 1},
        ], oncelik=1),
    ]
    kurallar[0]["sonuc_on_tani"] = "Genel"; kurallar[0]["risk_seviyesi"] = "YUKSEK"
    kurallar[1]["sonuc_on_tani"] = "Spesifik"; kurallar[1]["risk_seviyesi"] = "YUKSEK"
    sonuc = ileri_zincirleme(olgular, kurallar)
    assert sonuc["on_tani"] == "Spesifik"


def test_hic_kural_atesleme_olmazsa_karar_none():
    kurallar = [_kural("K1", "AND", [{"alan": "x", "operator": "==", "deger": 1}])]
    sonuc = ileri_zincirleme({"x": 0}, kurallar)
    assert sonuc["on_tani"] is None
    assert sonuc["risk_seviyesi"] is None
    assert sonuc["ateslenen_kurallar"] == []


def test_eksik_kanit_sadece_son_turda_bilinmezler_kalir():
    """K01 ilk turda BILINMIYOR; K02 ateşlenip olgu gelince K01 DOGRU olur ve ateşlenir;
    eski iz kalmamalı."""
    olgular = {"nabiz": 125, "troponin_yuksek": None, "gogus_agrisi": True}
    kurallar = [
        _kural("K01", "OR", [
            {"alan": "Taşikardi", "operator": "==", "deger": True},
            {"alan": "troponin_yuksek", "operator": "==", "deger": True},
        ], oncelik=2),
        _kural("K02", "AND", [
            {"alan": "nabiz", "operator": ">=", "deger": 120},
            {"alan": "gogus_agrisi", "operator": "==", "deger": True},
        ], oncelik=1),
    ]
    kurallar[0]["sonuc_on_tani"] = "Zor Vaka"; kurallar[0]["risk_seviyesi"] = "YUKSEK"
    kurallar[1]["sonuc_on_tani"] = "Taşikardi"; kurallar[1]["risk_seviyesi"] = "ORTA"
    sonuc = ileri_zincirleme(olgular, kurallar)
    assert set(sonuc["ateslenen_kurallar"]) == {"K01", "K02"}
    assert sonuc["eksik_kanit"] == []


def test_eksik_kanit_son_turda_kalan_bilinmez_rapor_edilir():
    olgular = {"nabiz": 70, "lokosit": None}
    kurallar = [_kural("K05", "AND", [
        {"alan": "nabiz", "operator": "<", "deger": 100},
        {"alan": "lokosit", "operator": ">=", "deger": 12000},
    ])]
    kurallar[0]["sonuc_on_tani"] = "Sepsis Şüphesi"
    kurallar[0]["risk_seviyesi"] = "YUKSEK"
    sonuc = ileri_zincirleme(olgular, kurallar)
    assert sonuc["eksik_kanit"] == [{"kural_id": "K05", "alan": "lokosit"}]


def test_ileri_zincirleme_son_olgular_cikisi_normalize_edilmistir():
    olgular = {"nabiz": 125, "gogus_agrisi": True}
    kurallar = [_kural("K1", "AND", [
        {"alan": "nabiz", "operator": ">=", "deger": 120},
        {"alan": "gogus_agrisi", "operator": "==", "deger": True},
    ])]
    kurallar[0]["sonuc_on_tani"] = "Taşikardi"
    sonuc = ileri_zincirleme(olgular, kurallar)
    assert sonuc["son_olgular"]["Taşikardi"] is True
    assert sonuc["son_olgular"]["nabiz"] == 125


# --- Mevcut veri dosyalarıyla uçtan uca ---

def test_ornek_veri_dosyasiyla_calisir():
    kurallar = json_oku(str(KURAL_DOSYASI))
    hastalar = json_oku(str(HASTA_DOSYASI))
    for hasta in hastalar:
        olgular = _duzlestir(hasta)
        sonuc = ileri_zincirleme(olgular, kurallar)
        assert "ateslenen_kurallar" in sonuc
        assert "son_olgular" in sonuc


# --- Açıklama metni ---

def test_aciklama_hic_kural_atesleme_olmazsa_bilgi_metnini_uretir():
    kurallar = [_kural("K1", "AND", [{"alan": "x", "operator": "==", "deger": 1}])]
    sonuc = ileri_zincirleme({"x": 0}, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "Hiç kural ateşlenmedi" in metin


def test_aciklama_kosul_satirinda_olgu_degerini_gosterir():
    olgular = {"nabiz": 125, "gogus_agrisi": True}
    kurallar = [_kural("K01", "AND", [
        {"alan": "nabiz", "operator": ">=", "deger": 120},
        {"alan": "gogus_agrisi", "operator": "==", "deger": True},
    ])]
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "olgu: 125" in metin
    assert "olgu: True" in metin


def test_aciklama_turetilmis_olgu_hangi_kuraldan_geldigini_belirtir():
    olgular = {"nabiz": 125, "gogus_agrisi": True}
    kurallar = [
        _kural("K01", "AND", [
            {"alan": "nabiz", "operator": ">=", "deger": 120},
            {"alan": "gogus_agrisi", "operator": "==", "deger": True},
        ], oncelik=2),
        _kural("K02", "AND", [
            {"alan": "Taşikardi", "operator": "==", "deger": True},
        ], oncelik=1),
    ]
    kurallar[0]["sonuc_on_tani"] = "Taşikardi"
    kurallar[1]["sonuc_on_tani"] = "Takip"
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "K01 tarafından türetildi" in metin


def test_aciklama_turetici_birden_fazla_kural_varsa_ilk_atesleneni_gosterir():
    olgular = {"a": 1, "b": 1, "yas": 70}
    kurallar = [
        # K-A ve K-B ikisi de "Risk" üretir; K-B önce ateşlenir (öncelik 1).
        {"kural_id":"K-A","oncelik":2,"kosul_birlestirme":"AND",
         "kosullar":[{"alan":"a","operator":"==","deger":1}],
         "sonuc_on_tani":"Risk","risk_seviyesi":"ORTA","onerilen_birim":"X"},
        {"kural_id":"K-B","oncelik":1,"kosul_birlestirme":"AND",
         "kosullar":[{"alan":"b","operator":"==","deger":1}],
         "sonuc_on_tani":"Risk","risk_seviyesi":"YUKSEK","onerilen_birim":"X"},
        {"kural_id":"K-C","oncelik":1,"kosul_birlestirme":"AND",
         "kosullar":[{"alan":"on_tani","operator":"==","deger":"Risk"},
                     {"alan":"yas","operator":">=","deger":60}],
         "sonuc_on_tani":"İleri Risk","risk_seviyesi":"YUKSEK","onerilen_birim":"X"},
    ]
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "K-B tarafından türetildi" in metin
    assert "K-A tarafından türetildi" not in metin


def test_aciklama_or_kuralinda_yanlis_kosul_yanlis_olarak_isaretlenir():
    """OR'da baskın DOGRU yanında kalan YANLIS koşul 'yanlış' yazmalı."""
    olgular = {"ates": 39, "lokosit": 8000}
    kurallar = [_kural("K16", "OR", [
        {"alan": "ates", "operator": ">=", "deger": 38},
        {"alan": "lokosit", "operator": ">=", "deger": 11000},
    ])]
    kurallar[0]["sonuc_on_tani"] = "Risk"
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "ates >= 38 → doğru (olgu: 39)" in metin
    assert "lokosit >= 11000 → yanlış (olgu: 8000)" in metin


def test_aciklama_karar_bolumunde_secilen_kural_gorunur():
    olgular = {"a": 1}
    kurallar = [_kural("K42", "AND", [{"alan": "a", "operator": "==", "deger": 1}])]
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "Seçilen kural: K42" in metin


def test_aciklama_eksik_kanit_ayni_alani_tek_satirda_grupluyor():
    olgular = {"ates": 39, "lokosit": None, "nabiz": 115}
    kurallar = [
        _kural("K19", "AND", [
            {"alan": "ates", "operator": ">=", "deger": 38},
            {"alan": "lokosit", "operator": ">=", "deger": 12000},
        ]),
        _kural("K20", "AND", [
            {"alan": "ates", "operator": ">=", "deger": 38},
            {"alan": "lokosit", "operator": ">=", "deger": 12000},
            {"alan": "nabiz", "operator": ">=", "deger": 110},
        ]),
    ]
    kurallar[0]["sonuc_on_tani"] = "Bakteriyel Enfeksiyon"
    kurallar[0]["risk_seviyesi"] = "ORTA"
    kurallar[1]["sonuc_on_tani"] = "Ağır Enfeksiyon"
    kurallar[1]["risk_seviyesi"] = "YUKSEK"
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    satirlar = [s for s in metin.split("\n") if s.startswith("- lokosit")]
    assert len(satirlar) == 1, f"lokosit için tek satır beklendi, geldi: {satirlar}"
    assert "K19" in satirlar[0] and "K20" in satirlar[0]
    assert "YUKSEK" in satirlar[0] and "ORTA" in satirlar[0]


def test_aciklama_eksik_kanit_satiri_kural_ve_riski_belirtir():
    olgular = {"nabiz": 70, "lokosit": None}
    kurallar = [_kural("K19", "AND", [
        {"alan": "nabiz", "operator": "<", "deger": 100},
        {"alan": "lokosit", "operator": ">=", "deger": 12000},
    ])]
    kurallar[0]["sonuc_on_tani"] = "Sepsis Şüphesi"
    kurallar[0]["risk_seviyesi"] = "YUKSEK"
    sonuc = ileri_zincirleme(olgular, kurallar)
    metin = karar_aciklamasi(sonuc, kurallar)
    assert "lokosit bilinmiyor" in metin
    assert "K19" in metin and "Sepsis Şüphesi" in metin and "YUKSEK" in metin
