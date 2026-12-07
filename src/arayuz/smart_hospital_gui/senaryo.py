"""Demo ve rastgele acil durum senaryoları (Üye 11).

Senaryo yalnızca GİRDİ üretir (hasta bulguları, konum, kaynak durumu).
Tanı, aciliyet, kaynak kararı ve rota daima ekip modüllerince hesaplanır.

Senaryo sözlüğü:
    senaryo_id, tur ("demo" | "ornek" | "rastgele" | "manuel"), aciklama,
    tohum, harita_adi, hasta (veri sözleşmesi şeması + kaynak_ihtiyaci),
    kaynaklar (kaynaklar.json şeması), planli_vakalar (planli_vakalar.json şeması)
"""

from __future__ import annotations

import copy
import random
from datetime import datetime

from src.arayuz.smart_hospital_gui import adaptorler as ad

# Rastgele hasta profilleri: ölçüm aralıkları ve tipik kaynak ihtiyacı.
# Aralıklar kural tabanındaki eşiklerin iki yanını da kapsayacak biçimde geniş tutulur.
PROFILLER = {
    "Kardiyak": {
        "yas": (45, 85), "ates": (36.4, 37.6), "nabiz": (95, 140),
        "tansiyon_buyuk": (130, 190), "tansiyon_kucuk": (80, 115),
        "gogus_agrisi": 0.95, "agri_seviyesi": (5, 10),
        "troponin_yuksek": 0.75, "lokosit": (6000, 11000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1},
    },
    "Sepsis / enfeksiyon": {
        "yas": (25, 90), "ates": (38.2, 40.5), "nabiz": (100, 145),
        "tansiyon_buyuk": (70, 120), "tansiyon_kucuk": (40, 80),
        "gogus_agrisi": 0.1, "agri_seviyesi": (2, 7),
        "troponin_yuksek": 0.1, "lokosit": (11000, 22000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 1, "ameliyathane": 0, "cerrahi_ekip": 0},
    },
    "Hipertansif kriz": {
        "yas": (40, 85), "ates": (36.3, 37.4), "nabiz": (70, 115),
        "tansiyon_buyuk": (165, 220), "tansiyon_kucuk": (95, 135),
        "gogus_agrisi": 0.3, "agri_seviyesi": (3, 8),
        "troponin_yuksek": 0.15, "lokosit": (5000, 10000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 1, "ameliyathane": 0, "cerrahi_ekip": 0},
    },
    "Travma / akut karın": {
        "yas": (16, 70), "ates": (36.5, 38.3), "nabiz": (90, 130),
        "tansiyon_buyuk": (95, 140), "tansiyon_kucuk": (55, 90),
        "gogus_agrisi": 0.05, "agri_seviyesi": (7, 10),
        "troponin_yuksek": 0.05, "lokosit": (9000, 18000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 0, "ameliyathane": 1, "cerrahi_ekip": 1},
    },
    "Hipotermi / bradikardi": {
        "yas": (60, 92), "ates": (33.8, 36.0), "nabiz": (38, 62),
        "tansiyon_buyuk": (75, 105), "tansiyon_kucuk": (45, 70),
        "gogus_agrisi": 0.05, "agri_seviyesi": (0, 4),
        "troponin_yuksek": 0.1, "lokosit": (3500, 9000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 1, "ameliyathane": 0, "cerrahi_ekip": 0},
    },
    "Stabil / hafif": {
        "yas": (18, 60), "ates": (36.2, 37.9), "nabiz": (62, 98),
        "tansiyon_buyuk": (105, 135), "tansiyon_kucuk": (65, 85),
        "gogus_agrisi": 0.05, "agri_seviyesi": (0, 4),
        "troponin_yuksek": 0.0, "lokosit": (5000, 10000),
        "kaynak_ihtiyaci": {"yogun_bakim_yatagi": 0, "ameliyathane": 0, "cerrahi_ekip": 0},
    },
}

# Demo senaryosu: gerçek örnek hasta H001, büyük harita, dosyadaki kaynaklar.
DEMO_HASTA_ID = "H001"


def _zaman_damgasi() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def hasta_konumlari(harita: dict) -> list:
    """Yeni bir acil hastanın bulunabileceği düğümler.

    Asansör/merdiven durakları ile ameliyathane ve yoğun bakım (hastanın
    yönlendirileceği hedef birimler) hariç tutulur.
    """
    haric = {"asansor", "asansör", "merdiven", "ameliyathane", "yogun bakim", "yoğun bakım"}
    return [
        dugum for dugum, bilgi in harita["dugumler"].items()
        if bilgi["birim"].casefold() not in haric
    ]


def demo_senaryosu(veri: dict) -> dict:
    hasta = next(h for h in veri["hastalar"] if h["hasta_id"] == DEMO_HASTA_ID)
    return {
        "senaryo_id": "DEMO-H001",
        "tur": "demo",
        "aciklama": "Göğüs ağrılı 62 yaşındaki hasta (H001), acil girişte; büyük hastane haritası.",
        "tohum": None,
        "harita_adi": ad.VARSAYILAN_HARITA,
        "hasta": copy.deepcopy(hasta),
        "kaynaklar": dict(veri["kaynaklar"]),
        "planli_vakalar": copy.deepcopy(veri["planli_vakalar"]),
    }


def ornek_hasta_senaryosu(veri: dict, hasta_id: str, harita_adi: str = ad.VARSAYILAN_HARITA) -> dict:
    hasta = next(h for h in veri["hastalar"] if h["hasta_id"] == hasta_id)
    return {
        "senaryo_id": f"ORNEK-{hasta_id}",
        "tur": "ornek",
        "aciklama": f"Örnek hasta {hasta_id} (data/hastalar/ornek_hastalar.json).",
        "tohum": None,
        "harita_adi": harita_adi,
        "hasta": copy.deepcopy(hasta),
        "kaynaklar": dict(veri["kaynaklar"]),
        "planli_vakalar": copy.deepcopy(veri["planli_vakalar"]),
    }


def rastgele_senaryo_uret(
    veri: dict,
    tohum: int | None = None,
    harita_adi: str | None = None,
    profil: str | None = None,
    eksik_olasiligi: float = 0.2,
) -> dict:
    """Tohumla tekrar üretilebilir rastgele bir acil durum senaryosu üretir."""
    if tohum is None:
        tohum = random.SystemRandom().randint(1, 999_999)
    rng = random.Random(tohum)
    harita_adi = harita_adi or rng.choice(list(veri["haritalar"]))
    harita = veri["haritalar"][harita_adi]
    profil = profil or rng.choice(list(PROFILLER))
    p = PROFILLER[profil]

    def tam(aralik):
        return rng.randint(int(aralik[0]), int(aralik[1]))

    def ondalik(aralik):
        return round(rng.uniform(*aralik), 1)

    hasta = {
        "hasta_id": f"R{rng.randint(100, 999)}",
        "vaka_turu": "acil",
        "konum": rng.choice(hasta_konumlari(harita)),
        "yas": tam(p["yas"]),
        "ates": ondalik(p["ates"]),
        "nabiz": tam(p["nabiz"]),
        "tansiyon_buyuk": tam(p["tansiyon_buyuk"]),
        "tansiyon_kucuk": tam(p["tansiyon_kucuk"]),
        "gogus_agrisi": rng.random() < p["gogus_agrisi"],
        "agri_seviyesi": tam(p["agri_seviyesi"]),
        "tahlil": {
            "troponin_yuksek": rng.random() < p["troponin_yuksek"],
            "lokosit": int(round(rng.randint(*p["lokosit"]), -2)),
        },
        "kaynak_ihtiyaci": dict(p["kaynak_ihtiyaci"]),
    }
    # Küçük tansiyon büyükten küçük kalsın
    hasta["tansiyon_kucuk"] = min(hasta["tansiyon_kucuk"], hasta["tansiyon_buyuk"] - 20)
    # Tahlil sonuçları henüz çıkmamış olabilir (null) — eksik kanıt senaryosu
    for alan in ("troponin_yuksek", "lokosit"):
        if rng.random() < eksik_olasiligi:
            hasta["tahlil"][alan] = None

    kaynaklar = {
        "bos_yogun_bakim_yatagi": rng.randint(0, 3),
        "bos_ameliyathane": rng.randint(0, 2),
        "hazir_cerrahi_ekip": rng.randint(0, 3),
    }
    return {
        "senaryo_id": f"RASTGELE-{tohum}",
        "tur": "rastgele",
        "aciklama": f"Rastgele '{profil}' profili, {harita_adi} harita, tohum {tohum}.",
        "tohum": tohum,
        "profil": profil,
        "harita_adi": harita_adi,
        "hasta": hasta,
        "kaynaklar": kaynaklar,
        "planli_vakalar": copy.deepcopy(veri["planli_vakalar"]),
        "olusturma": _zaman_damgasi(),
    }
