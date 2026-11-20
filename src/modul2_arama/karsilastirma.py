"""
karsilastirma.py  --  5 algoritmanın karşılaştırmalı ölçümü

Sorumlu : Üye 5
Modül   : 2 (rapor ve ölçüm)
Amaç    : BFS, DFS/IDS, UCS, Greedy ve A*'ı aynı senaryolarda otomatik çalıştırmak;
          toplam yol maliyeti, süre ve genişletilen düğüm sayısını tabloya dökmek.
Girdi   : data/graflar/ (küçük, orta, büyük harita)
Çıktı   : data/sonuclar/arama_karsilastirma.csv ve grafikler
Teslim  : Üye 11'e tablo ve grafikler, Üye 1'e rapor metni (docs/modul2_arama.md).
"""


def tum_algoritmalari_calistir(graf, baslangic: str, hedef: str) -> list:
    """Beş algoritmayı çalıştırıp sonuç sözlüklerinin listesini döndürür."""
    raise NotImplementedError


def tabloyu_kaydet(sonuclar: list, dosya_yolu: str) -> None:
    """Karşılaştırma tablosunu CSV olarak kaydeder."""
    raise NotImplementedError
