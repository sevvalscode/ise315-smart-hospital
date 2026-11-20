"""
budama_analizi.py  --  Minimax ve Alfa-Beta karşılaştırması

Sorumlu : Üye 7
Modül   : 3
Amaç    : Aynı ağaçta iki algoritmanın düğüm sayısını karşılaştırmak; budanan düğüm
          sayısını ve yüzde tasarrufu hesaplamak. Derinlik 2, 3, 4 için tablo üretmek.
Çıktı   : data/sonuclar/budama_tablosu.csv
Teslim  : Üye 11'e seçilen hamle ve budama tablosu, Üye 1'e rapor metni (docs/modul3_rekabetci.md).
"""


def budama_karsilastir(baslangic_durumu, derinlikler: list) -> list:
    """Her derinlik için {derinlik, minimax_dugum, alfabeta_dugum, budanan, tasarruf_yuzde} listesi."""
    raise NotImplementedError
