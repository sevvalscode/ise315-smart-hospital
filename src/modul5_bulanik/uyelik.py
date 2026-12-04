"""Bulanıklaştırma: üçgen/yamuk üyelik fonksiyonları ve dilsel değişkenler."""

def _gecerli_sayi_mi(deger) -> bool:
    """None ve bool değerleri ayıklar; yalnızca gerçek sayıları kabul eder."""
    if deger is None or isinstance(deger, bool):
        return False
    return isinstance(deger, (int, float))


def ucgen(x: float, a: float, b: float, c: float) -> float:
    """Üçgen üyelik fonksiyonunun üyelik derecesini döndürür."""
    if not _gecerli_sayi_mi(x):
        return 0.0
    if x == b:
        return 1.0
    if x <= a or x >= c:
        return 0.0
    if a < x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def yamuk(x: float, a: float, b: float, c: float, d: float) -> float:
    """Yamuk üyelik fonksiyonunun üyelik derecesini döndürür."""
    if not _gecerli_sayi_mi(x):
        return 0.0
    if b <= x <= c:
        return 1.0
    if x <= a or x >= d:
        return 0.0
    if a < x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)

def _ates_uyelik(ates) -> dict:
    return {
        "dusuk": yamuk(ates, 34.0, 34.0, 35.5, 36.2),
        "normal": ucgen(ates, 36.0, 36.7, 37.5),
        "hafif_ates": ucgen(ates, 37.2, 38.0, 38.8),
        "yuksek_ates": yamuk(ates, 38.5, 39.2, 42.0, 43.0),
    }


def _nabiz_uyelik(nabiz) -> dict:
    return {
        "dusuk": yamuk(nabiz, 30, 30, 50, 60),
        "normal": ucgen(nabiz, 55, 75, 100),
        "tasikardi": yamuk(nabiz, 95, 115, 180, 200),
    }


def _tansiyon_uyelik(tansiyon_buyuk) -> dict:
    return {
        "dusuk": yamuk(tansiyon_buyuk, 50, 50, 80, 95),
        "normal": ucgen(tansiyon_buyuk, 90, 115, 135),
        "yuksek": yamuk(tansiyon_buyuk, 130, 145, 220, 250),
    }


def _agri_uyelik(agri_seviyesi) -> dict:
    return {
        "hafif": yamuk(agri_seviyesi, 0, 0, 2, 4),
        "orta": ucgen(agri_seviyesi, 3, 5, 7),
        "siddetli": yamuk(agri_seviyesi, 6, 8, 10, 10),
    }
    

def bulaniklastir(olgu: dict) -> dict:
    """Hasta olgularını dilsel değişkenlerin üyelik derecelerine dönüştürür."""
    return {
        "ates": _ates_uyelik(olgu.get("ates")),
        "nabiz": _nabiz_uyelik(olgu.get("nabiz")),
        "tansiyon_buyuk": _tansiyon_uyelik(olgu.get("tansiyon_buyuk")),
        "agri_seviyesi": _agri_uyelik(olgu.get("agri_seviyesi")),
    }
    
