"""
oyun_durumu.py  --  Kaynak paylaşım oyununun tanımı

Sorumlu : Üye 6
Modül   : 3
Amaç    : Acil Vaka Triyaj Masası (MAX) ile Planlı Operasyon Yönetimi (MIN) arasındaki
          iki oyunculu, sıfır toplamlı kaynak paylaşım oyununu tanımlamak.
          Kaynaklar: yoğun bakım yatağı, ameliyathane, cerrahi ekip.
İçerik  : Oyun durumu, yapılabilir hamleler, hamle uygulama, bitiş durumu.
Teslim  : Üye 7'ye oyun ağacı yapısı; Üye 11'e oyun ağacı çıktısı.
"""


class OyunDurumu:
    """Oyunun bir anlık durumu (boş kaynaklar, bekleyen vakalar, sıra kimde vb.)."""

    def hamleler(self) -> list:
        """Mevcut durumdan yapılabilecek hamleler."""
        raise NotImplementedError

    def hamle_uygula(self, hamle) -> "OyunDurumu":
        """Hamleyi uygulayıp yeni durumu döndürür."""
        raise NotImplementedError

    def bitti_mi(self) -> bool:
        """Oyun bitiş durumu."""
        raise NotImplementedError
