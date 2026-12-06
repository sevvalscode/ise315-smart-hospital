
"""Bulanıklaştırılmış üyelik dereceleri üzerinde EĞER-İSE kurallarını işletir,
çıkış üyelik kümelerini kırpar (Implication) ve birleştirir (Aggregation)."""

from src.modul5_bulanik.uyelik import ucgen, yamuk


def cikis_aciliyet_uyelik(z: float) -> dict:
    """0-100 aciliyet puanı çıkış evreni üzerindeki üyelik kümeleri."""
    return {
        "DUSUK": yamuk(z, 0, 0, 20, 35),
        "ORTA": ucgen(z, 30, 50, 70),
        "YUKSEK": ucgen(z, 60, 75, 88),
        "KRITIK": yamuk(z, 80, 90, 100, 100),
    }


# Kural yapısı: (kural_id, kosullar, baglac, sonuc_kumesi)
# Değişken ve küme isimleri uyelik.py içindeki sözlük anahtarlarıyla birebir aynıdır.
BULANIK_KURALLAR = [
    # Çoklu kritik bulgu kombinasyonları (AND -> min)
    ("K_BUL_01", [("ates", "yuksek_ates"), ("nabiz", "tasikardi")], "AND", "KRITIK"),
    ("K_BUL_02", [("nabiz", "tasikardi"), ("agri_seviyesi", "siddetli")], "AND", "KRITIK"),
    ("K_BUL_03", [("tansiyon_buyuk", "yuksek"), ("agri_seviyesi", "siddetli")], "AND", "KRITIK"),
    ("K_BUL_04", [("tansiyon_buyuk", "dusuk"), ("nabiz", "tasikardi")], "AND", "KRITIK"),
    ("K_BUL_05", [("ates", "dusuk"), ("nabiz", "dusuk")], "AND", "KRITIK"),

    # Yüksek risk kombinasyonları
    ("K_BUL_06", [("ates", "hafif_ates"), ("nabiz", "tasikardi")], "AND", "YUKSEK"),
    ("K_BUL_07", [("ates", "yuksek_ates"), ("tansiyon_buyuk", "yuksek")], "AND", "YUKSEK"),
    ("K_BUL_08", [("nabiz", "normal"), ("agri_seviyesi", "siddetli")], "AND", "YUKSEK"),

    # Eksik (None) ölçümlere karşı tekil yüksek bulgu güvenlik kuralları
    ("K_BUL_09", [("ates", "yuksek_ates")], "AND", "YUKSEK"),
    ("K_BUL_10", [("nabiz", "tasikardi")], "AND", "YUKSEK"),
    ("K_BUL_11", [("tansiyon_buyuk", "dusuk")], "AND", "YUKSEK"),

    # Orta ve düşük risk kombinasyonları
    ("K_BUL_12", [("ates", "hafif_ates"), ("agri_seviyesi", "orta")], "AND", "ORTA"),
    ("K_BUL_13", [("tansiyon_buyuk", "yuksek"), ("nabiz", "normal")], "AND", "ORTA"),
    ("K_BUL_14", [("nabiz", "normal"), ("agri_seviyesi", "orta")], "AND", "ORTA"),
    (
        "K_BUL_15",
        [
            ("ates", "normal"),
            ("nabiz", "normal"),
            ("tansiyon_buyuk", "normal"),
            ("agri_seviyesi", "hafif"),
        ],
        "AND",
        "DUSUK",
    ),
]


def kural_atesleme_gucu(uyelikler: dict, kosullar: list, baglac: str) -> float:
    """Kural öncülündeki koşulların ateşleme gücünü (w_k) hesaplar."""
    degerler = []
    for degisken, kume in kosullar:
        degerler.append(uyelikler[degisken][kume])

    if not degerler:
        return 0.0
    if baglac == "AND":
        return min(degerler)
    if baglac == "OR":
        return max(degerler)
    return 0.0


def mamdani_cikarim(uyelikler: dict) -> tuple[list[int], list[float], list[dict]]:
    """
    1. Her kuralın ateşleme gücünü (w_k) hesaplar.
    2. z = 0..100 ekseninde çıkış kümelerini w_k ile kırpar (Implication: min).
    3. Kırpılmış alanları birleştirir (Aggregation: max).
    """
    hesaplanan_kurallar = []
    for kural_id, kosullar, baglac, sonuc in BULANIK_KURALLAR:
        guc = kural_atesleme_gucu(uyelikler, kosullar, baglac)
        hesaplanan_kurallar.append((kural_id, sonuc, guc))

    z_ekseni = list(range(0, 101))
    birlesik_egri = []

    for z in z_ekseni:
        cikis_kumeleri = cikis_aciliyet_uyelik(z)
        en_yuksek_uyelik = 0.0

        for _, sonuc, guc in hesaplanan_kurallar:
            if guc <= 0.0:
                continue
            # Implication (kırpma): min(w_k, mu_C(z))
            kirpilmis = min(guc, cikis_kumeleri[sonuc])
            # Aggregation (birleştirme): max
            if kirpilmis > en_yuksek_uyelik:
                en_yuksek_uyelik = kirpilmis

        birlesik_egri.append(en_yuksek_uyelik)

    aktif_kurallar = [
        {
            "kural_id": kural_id,
            "sonuc": sonuc,
            "atesleme_gucu": round(guc, 4),
        }
        for kural_id, sonuc, guc in hesaplanan_kurallar
        if guc > 0.0
    ]

    return z_ekseni, birlesik_egri, aktif_kurallar
