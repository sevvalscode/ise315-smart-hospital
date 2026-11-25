"""Veri sözleşmesi: JSON yapılarının zorunlu anahtarlarını doğrular."""

HARITA_ZORUNLU_ANAHTARLARI = ("harita_adi", "dugumler", "kenarlar", "birim_dugumleri")
DUGUM_ZORUNLU_ANAHTARLARI = ("x", "y", "kat", "birim")
KENAR_ZORUNLU_ANAHTARLARI = ("kaynak", "hedef", "maliyet", "yonlu")
HASTA_ZORUNLU_ANAHTARLARI = (
    "hasta_id",
    "konum",
    "yas",
    "ates",
    "nabiz",
    "tansiyon_buyuk",
    "tansiyon_kucuk",
    "gogus_agrisi",
    "agri_seviyesi",
    "tahlil",
)
KURAL_ZORUNLU_ANAHTARLARI = (
    "kural_id",
    "oncelik",
    "kosullar",
    "sonuc_on_tani",
    "risk_seviyesi",
    "hedef_birim",
)
KOSUL_ZORUNLU_ANAHTARLARI = ("alan", "operator", "deger")
KAYNAK_ZORUNLU_ANAHTARLARI = (
    "bos_yogun_bakim_yatagi",
    "bos_ameliyathane",
    "hazir_cerrahi_ekip",
    "planli_bekleyen_vaka_sayisi",
    "planli_vaka_oncelik_ortalamasi",
)


def _zorunlu_anahtarlari_kontrol_et(sozluk, anahtarlar, baglam: str) -> None:
    """Sözlükte eksik zorunlu anahtar varsa ValueError yükseltir."""
    if not isinstance(sozluk, dict):
        raise ValueError(f"{baglam}: JSON nesnesi (sözlük) bekleniyordu.")
    eksikler = [anahtar for anahtar in anahtarlar if anahtar not in sozluk]
    if eksikler:
        raise ValueError(f"{baglam}: eksik zorunlu anahtar(lar): {', '.join(eksikler)}")


def dogrula_harita(veri) -> bool:
    """Harita JSON'unun zorunlu anahtarlarını doğrular; geçerliyse True döndürür."""
    _zorunlu_anahtarlari_kontrol_et(veri, HARITA_ZORUNLU_ANAHTARLARI, "harita")

    dugumler = veri["dugumler"]
    if not isinstance(dugumler, dict) or not dugumler:
        raise ValueError("harita: 'dugumler' boş olmayan bir sözlük olmalıdır.")
    for dugum_adi, dugum in dugumler.items():
        _zorunlu_anahtarlari_kontrol_et(dugum, DUGUM_ZORUNLU_ANAHTARLARI, f"düğüm {dugum_adi}")

    kenarlar = veri["kenarlar"]
    if not isinstance(kenarlar, list):
        raise ValueError("harita: 'kenarlar' bir liste olmalıdır.")
    for sira, kenar in enumerate(kenarlar):
        _zorunlu_anahtarlari_kontrol_et(kenar, KENAR_ZORUNLU_ANAHTARLARI, f"kenar #{sira}")

    if not isinstance(veri["birim_dugumleri"], dict):
        raise ValueError("harita: 'birim_dugumleri' bir sözlük olmalıdır.")
    return True


def dogrula_hastalar(veri) -> bool:
    """Hasta listesinin zorunlu alanlarını doğrular; geçerliyse True döndürür."""
    if not isinstance(veri, list) or not veri:
        raise ValueError("hastalar: boş olmayan bir liste bekleniyordu.")
    for sira, hasta in enumerate(veri):
        _zorunlu_anahtarlari_kontrol_et(hasta, HASTA_ZORUNLU_ANAHTARLARI, f"hasta #{sira}")
        _zorunlu_anahtarlari_kontrol_et(hasta["tahlil"], ("troponin_yuksek", "lokosit"), f"hasta {hasta['hasta_id']} tahlil")
    return True


def dogrula_kurallar(veri) -> bool:
    """Kural listesinin zorunlu alanlarını doğrular; geçerliyse True döndürür."""
    if not isinstance(veri, list) or not veri:
        raise ValueError("kurallar: boş olmayan bir liste bekleniyordu.")
    for sira, kural in enumerate(veri):
        _zorunlu_anahtarlari_kontrol_et(kural, KURAL_ZORUNLU_ANAHTARLARI, f"kural #{sira}")
        kosullar = kural["kosullar"]
        if not isinstance(kosullar, list) or not kosullar:
            raise ValueError(f"kural {kural['kural_id']}: 'kosullar' boş olmayan bir liste olmalıdır.")
        for kosul_sirasi, kosul in enumerate(kosullar):
            _zorunlu_anahtarlari_kontrol_et(
                kosul, KOSUL_ZORUNLU_ANAHTARLARI, f"kural {kural['kural_id']} koşul #{kosul_sirasi}"
            )
    return True


def dogrula_kaynaklar(veri) -> bool:
    """Kaynak durumu JSON'unun zorunlu anahtarlarını doğrular; geçerliyse True döndürür."""
    _zorunlu_anahtarlari_kontrol_et(veri, KAYNAK_ZORUNLU_ANAHTARLARI, "kaynaklar")
    return True
