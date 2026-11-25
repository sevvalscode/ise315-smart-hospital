"""Kaynak paylaşımı oyununun durumunu ve hamlelerini tanımlar."""


class OyunDurumu:
    """İki oyunculu, sıfır toplamlı kaynak paylaşımı durumu."""

    def __init__(self, kaynaklar: dict):
        """Başlangıç kaynak durumundan oyun durumunu kurar."""
        pass

    def hamleler(self) -> list:
        """MAX oyuncusunun yapabileceği geçerli hamleleri döndürür."""
        pass

    def uygula(self, hamle) -> "OyunDurumu":
        """Hamleyi uygulayıp yeni oyun durumunu döndürür."""
        pass

    def terminal_mi(self) -> bool:
        """Durumun oyun sonu olup olmadığını döndürür."""
        pass


def baslangic_durumu(kaynaklar: dict) -> "OyunDurumu":
    """Kaynak sözlüğünden başlangıç oyun durumunu oluşturur."""
    pass
