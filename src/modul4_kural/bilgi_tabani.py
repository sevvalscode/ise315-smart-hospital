"""
bilgi_tabani.py  --  Tıbbi olgular ve IF-THEN kuralları

Sorumlu : Üye 8
Modül   : 4 (bilgi tabanı)
Amaç    : Hasta olgularını (yaş, tansiyon, ateş, göğüs ağrısı, tahlil) ve 20-30 adet
          IF-THEN kuralını okumak/yönetmek. Çakışma çözümü stratejisini (öncelik puanı,
          en özel kural vb.) belirlemek.
Dosyalar: data/kurallar/kurallar.json  (kurallar)
          data/hastalar/ornek_hastalar.json (test hastaları)
Teslim  : Üye 9'a kural dosyası ve çakışma stratejisi; Üye 11'e örnek hasta olguları.
"""


def kurallari_yukle(dosya_yolu: str) -> list:
    """Kural listesini okur."""
    raise NotImplementedError


def cakisma_coz(tetiklenen_kurallar: list) -> list:
    """Aynı anda tetiklenen kuralları öncelik stratejisine göre sıralar."""
    raise NotImplementedError
