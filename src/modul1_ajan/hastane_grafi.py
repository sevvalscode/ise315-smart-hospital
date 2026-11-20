"""
hastane_grafi.py  --  Hastane yerleşkesinin durum uzayı grafı G = (V, E)

Sorumlu : Üye 2
Modül   : 1 ve 2 (durum uzayı)
Amaç    : data/graflar/*.json dosyasını okuyup düğüm/kenar yapısı olarak sunmak.
          Düğüm: oda, koridor kesişimi, asansör vb. (ad, x, y, kat)
          Kenar: iki düğüm arası geçiş ve maliyeti
Girdi   : data/graflar/kucuk.json, orta.json, buyuk.json
Çıktı   : Arama algoritmalarının kullanacağı graf nesnesi
Teslim  : Üye 3, 4, 5'e graf yapısı ve test haritaları; Üye 11'e harita çizimi için koordinatlar.
Not     : Şema (alan adları) Üye 1'in veri sözleşmesine uymalıdır.
"""


class HastaneGrafi:
    """Hastane yerleşkesini temsil eden graf sınıfı."""

    def __init__(self, dugumler: dict, kenarlar: list):
        # TODO (Üye 2): komşuluk listesi vb. veri yapısını kendin tasarla.
        raise NotImplementedError

    def komsular(self, dugum: str) -> list:
        """Bir düğümün komşularını ve geçiş maliyetlerini döndürür."""
        raise NotImplementedError


def graf_yukle(dosya_yolu: str) -> "HastaneGrafi":
    """JSON dosyasından HastaneGrafi nesnesi oluşturur."""
    raise NotImplementedError
