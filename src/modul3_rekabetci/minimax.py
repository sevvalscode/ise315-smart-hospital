"""Minimax algoritması ile kaynak paylaşımı kararı verir.

AIMA 4. baskı, Bölüm 5.2 (MINIMAX-SEARCH) yapısına göre sıfırdan yazılmıştır.
"""

from src.modul3_rekabetci.oyun_durumu import BEKLE, MAX

# Kaç düğüm (durum) incelendiğini sayar; Üye 7 karşılaştırmada kullanır.
_sayac = {"dugum": 0}


def minimax(durum, derinlik: int, maksimize_eden: bool) -> float:
    """Durumun Minimax değerini döndürür."""
    _sayac["dugum"] += 1

    # 1) Oyun bittiyse gerçek skoru döndür (UTILITY)
    if durum.terminal_mi():
        return durum.fayda()

    # 2) Derinlik sınırına geldiysek tahmini değer döndür
    if derinlik <= 0:
        return durum.degerlendir()

    # 3) MAX: çocukların en büyüğünü seçer
    if maksimize_eden:
        en_iyi = float("-inf")
        for hamle in durum.hamleler():
            deger = minimax(durum.uygula(hamle), derinlik - 1, False)
            en_iyi = max(en_iyi, deger)
        return en_iyi

    # 4) MIN: çocukların en küçüğünü seçer
    en_iyi = float("inf")
    for hamle in durum.hamleler():
        deger = minimax(durum.uygula(hamle), derinlik - 1, True)
        en_iyi = min(en_iyi, deger)
    return en_iyi


def minimax_karar(durum, derinlik: int):
    """Minimax'a göre en iyi hamleyi döndürür.

    Dönen sözlük:
      secilen_hamle        : vaka id'si veya "BEKLE"
      secilen_kaynak       : seçilen vakaya ayrılan kaynaklar ({} ise kaynak yok)
      secilen_hedef_birim  : acil vaka seçildiyse önerilen birim, aksi halde None
      minimax_skoru        : seçilen hamlenin Minimax değeri
      hamle_degerleri      : her hamlenin Minimax değeri
      genisletilen_dugum   : incelenen düğüm sayısı
    """
    _sayac["dugum"] = 1  # kök düğüm
    maksimize_eden = durum.sira == MAX

    hamle_degerleri = {}
    for hamle in durum.hamleler():
        hamle_degerleri[hamle] = minimax(durum.uygula(hamle), derinlik - 1, not maksimize_eden)

    if not hamle_degerleri:  # oyun zaten bitmiş
        return {
            "secilen_hamle": None,
            "secilen_kaynak": {},
            "secilen_hedef_birim": None,
            "minimax_skoru": durum.fayda(),
            "hamle_degerleri": {},
            "genisletilen_dugum": _sayac["dugum"],
        }

    # MAX en büyük, MIN en küçük değerli hamleyi seçer (eşitlikte ilk hamle)
    secim = max if maksimize_eden else min
    en_iyi_hamle = secim(hamle_degerleri, key=hamle_degerleri.get)

    secilen_kaynak = {}
    hedef_birim = None
    if en_iyi_hamle != BEKLE:
        vaka = durum._vaka_bul(en_iyi_hamle)
        secilen_kaynak = dict(vaka["kaynak_ihtiyaci"])
        hedef_birim = vaka.get("onerilen_birim")

    return {
        "secilen_hamle": en_iyi_hamle,
        "secilen_kaynak": secilen_kaynak,
        "secilen_hedef_birim": hedef_birim,
        "minimax_skoru": hamle_degerleri[en_iyi_hamle],
        "hamle_degerleri": hamle_degerleri,
        "genisletilen_dugum": _sayac["dugum"],
    }
