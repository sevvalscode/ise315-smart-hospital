"""Ekip modüllerine ince adaptörler (Üye 11).

Buradaki fonksiyonlar algoritma İÇERMEZ: veri yükleme, girdi doğrulama,
ekip fonksiyonlarını doğru sözleşmeyle çağırma ve çıktıları arayüzün
gösterebileceği biçime getirme işlerini yapar. Her sonuç doğrudan ilgili
üyenin gerçek kodundan gelir.
"""

from __future__ import annotations

import importlib
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from threading import RLock

from src.modul1_ajan import peas
from src.modul2_arama import bilgili_arama, bilgisiz_arama
from src.modul2_arama.bilgili_arama import a_yildiz, greedy_best_first, manhattan
from src.modul2_arama.bilgisiz_arama import bfs, dfs, ucs
from src.modul2_arama.hastane_grafi import HastaneGrafi, graf_yukle
from src.modul2_arama.karsilastirma import algoritmalari_karsilastir, tum_senaryolari_calistir
from src.modul3_rekabetci.alfa_beta import alfa_beta_karar
from src.modul3_rekabetci.budama_analizi import budama_analizi
from src.modul3_rekabetci.minimax import minimax_karar
from src.modul3_rekabetci.oyun_durumu import (
    BEKLE,
    KAYNAK_ESLEME,
    MAX,
    acil_vaka_olustur,
    baslangic_durumu,
)
from src.modul4_kural.aciklama import karar_aciklamasi
from src.modul4_kural.bilgi_tabani import eslesen_kurallar, hastalari_yukle, kurallari_yukle
from src.modul4_kural.cikarim_motoru import _duzlestir, ileri_zincirleme
from src.modul5_bulanik.durulastirma import agirlik_merkezi_hesapla, bulanik_triyaj_hesapla
from src.modul5_bulanik.mamdani import BULANIK_KURALLAR, cikis_aciliyet_uyelik, mamdani_cikarim
from src.modul5_bulanik.uyelik import bulaniklastir
from src.ortak.sozlesme import (
    capraz_dogrula,
    dogrula_harita,
    dogrula_hastalar,
    dogrula_kaynaklar,
    dogrula_planli_vakalar,
)
from src.ortak.veri_io import json_oku

PROJE_KOKU = Path(__file__).resolve().parents[3]
VERI_KLASORU = PROJE_KOKU / "data"

# Arayüz adı -> harita dosyası (Üye 2'nin üç test haritası)
HARITA_DOSYALARI = {
    "Küçük": VERI_KLASORU / "graflar" / "ornek_harita.json",
    "Orta": VERI_KLASORU / "graflar" / "orta_harita.json",
    "Büyük": VERI_KLASORU / "graflar" / "buyuk_harita.json",
}
VARSAYILAN_HARITA = "Büyük"

# Üye 5'in karşılaştırma sırası
ALGORITMALAR = {
    "BFS": lambda g, b, h: bfs(g, b, h),
    "DFS": lambda g, b, h: dfs(g, b, h),
    "UCS": lambda g, b, h: ucs(g, b, h),
    "Greedy Best-First": lambda g, b, h: greedy_best_first(g, b, h, manhattan),
    "A*": lambda g, b, h: a_yildiz(g, b, h, manhattan),
}
ALGORITMA_SIRASI = list(ALGORITMALAR)

KAYNAK_IHTIYACI_ALANLARI = tuple(KAYNAK_ESLEME)  # yogun_bakim_yatagi, ameliyathane, cerrahi_ekip

# Hasta formu tanımı: (anahtar, etiket, tip, birim)  tip: "sayi" | "tam" | "bool" | "metin"
HASTA_ALANLARI = (
    ("hasta_id", "Hasta No", "metin", ""),
    ("konum", "Konum (düğüm)", "metin", ""),
    ("yas", "Yaş", "tam", "yıl"),
    ("ates", "Ateş", "sayi", "°C"),
    ("nabiz", "Nabız", "tam", "atım/dk"),
    ("tansiyon_buyuk", "Büyük tansiyon", "tam", "mmHg"),
    ("tansiyon_kucuk", "Küçük tansiyon", "tam", "mmHg"),
    ("gogus_agrisi", "Göğüs ağrısı", "bool", ""),
    ("agri_seviyesi", "Ağrı seviyesi", "tam", "0–10"),
    ("tahlil.troponin_yuksek", "Troponin yüksek", "bool", ""),
    ("tahlil.lokosit", "Lökosit", "tam", "/µL"),
)

# Klinik olarak makul aralıklar: dışına çıkan değer HATA değil UYARI üretir.
MAKUL_ARALIKLAR = {
    "yas": (0, 120),
    "ates": (30.0, 44.0),
    "nabiz": (20, 250),
    "tansiyon_buyuk": (40, 260),
    "tansiyon_kucuk": (20, 160),
    "agri_seviyesi": (0, 10),
    "lokosit": (500, 100000),
}

_kok_kilidi = RLock()


@contextmanager
def proje_kokunde():
    """Göreli 'data/...' yolları kullanan ekip kodunu proje kökünde çalıştırır."""
    with _kok_kilidi:
        onceki = os.getcwd()
        os.chdir(PROJE_KOKU)
        try:
            yield
        finally:
            os.chdir(onceki)


# --------------------------------------------------------------------------
# Veri yükleme
# --------------------------------------------------------------------------

def veri_yukle() -> dict:
    """Tüm JSON verilerini ortak okuyucu ve sözleşme doğrulamasıyla yükler."""
    kurallar = kurallari_yukle(str(VERI_KLASORU / "kurallar" / "ornek_kurallar.json"))
    hastalar = hastalari_yukle(str(VERI_KLASORU / "hastalar" / "ornek_hastalar.json"))
    kaynaklar = json_oku(str(VERI_KLASORU / "kaynaklar" / "kaynaklar.json"))
    dogrula_kaynaklar(kaynaklar)
    planli = json_oku(str(VERI_KLASORU / "kaynaklar" / "planli_vakalar.json"))
    dogrula_planli_vakalar(planli)
    haritalar = {}
    for ad, yol in HARITA_DOSYALARI.items():
        harita = json_oku(str(yol))
        dogrula_harita(harita)
        haritalar[ad] = harita
    return {
        "kurallar": kurallar,
        "hastalar": hastalar,
        "kaynaklar": kaynaklar,
        "planli_vakalar": planli,
        "haritalar": haritalar,
    }


def dogrula_kaynaklar_ve_vakalar(kaynaklar: dict, planli: list) -> None:
    """Sözleşme doğrulamasına ek olarak sayıların negatif olmayan tam sayı olduğunu denetler."""
    dogrula_kaynaklar(kaynaklar)
    for anahtar in KAYNAK_ESLEME.values():
        deger = kaynaklar[anahtar]
        if not isinstance(deger, int) or isinstance(deger, bool) or deger < 0:
            raise ValueError(f"kaynaklar.{anahtar} sıfır veya pozitif tam sayı olmalıdır.")
    if planli:
        dogrula_planli_vakalar(planli)


def merdiven_gecisi_mi(kenar: dict, dugumler: dict) -> bool:
    """Kenar, katlar arası bir merdiven geçişi mi? (Robot bu geçişi kullanamaz.)"""
    a, b = dugumler[kenar["kaynak"]], dugumler[kenar["hedef"]]
    if a["kat"] == b["kat"]:
        return False
    birimler = {a["birim"].casefold(), b["birim"].casefold()}
    return "merdiven" in birimler


def graf_olustur(harita: dict, robot_modu: bool = False) -> HastaneGrafi:
    """Üye 2'nin HastaneGrafi sınıfıyla graf kurar.

    robot_modu=True ise Üye 2'nin README notu gereği sedye/ilaç robotunun
    kullanamayacağı katlar arası merdiven kenarları çıkarılır.
    """
    kenarlar = harita["kenarlar"]
    if robot_modu:
        kenarlar = [k for k in kenarlar if not merdiven_gecisi_mi(k, harita["dugumler"])]
    return HastaneGrafi(harita["dugumler"], kenarlar)


# --------------------------------------------------------------------------
# Hasta olguları
# --------------------------------------------------------------------------

def bos_kaynak_ihtiyaci() -> dict:
    return {alan: 0 for alan in KAYNAK_IHTIYACI_ALANLARI}


def hasta_alan_degeri(hasta: dict, anahtar: str):
    if anahtar.startswith("tahlil."):
        return hasta.get("tahlil", {}).get(anahtar.split(".", 1)[1])
    return hasta.get(anahtar)


def hasta_dogrula(hasta: dict, harita: dict, veri: dict) -> list:
    """Hastayı sözleşmeye ve haritaya göre doğrular.

    Kesin hatada ValueError yükseltir; yalnızca dikkat gerektiren durumlar
    için uyarı listesi döndürür (ör. bilinmeyen ölçüm, olağan dışı değer).
    """
    dogrula_hastalar([hasta])
    capraz_dogrula(harita, [hasta], veri["kurallar"], veri["kaynaklar"], veri["planli_vakalar"])

    if not str(hasta.get("hasta_id", "")).strip():
        raise ValueError("Hasta No boş olamaz.")
    planli_idler = {v["vaka_id"] for v in veri["planli_vakalar"]}
    if hasta["hasta_id"] in planli_idler or hasta["hasta_id"] == BEKLE:
        raise ValueError(
            f"Hasta No '{hasta['hasta_id']}' planlı vaka kimlikleriyle veya BEKLE hamlesiyle çakışıyor."
        )

    ihtiyac = hasta.get("kaynak_ihtiyaci")
    if not isinstance(ihtiyac, dict):
        raise ValueError("kaynak_ihtiyaci sözlüğü eksik (yogun_bakim_yatagi, ameliyathane, cerrahi_ekip).")
    for alan in KAYNAK_IHTIYACI_ALANLARI:
        deger = ihtiyac.get(alan)
        if not isinstance(deger, int) or isinstance(deger, bool) or deger < 0:
            raise ValueError(f"kaynak_ihtiyaci.{alan} sıfır veya pozitif tam sayı olmalıdır.")

    uyarilar = []
    olgular = _duzlestir(hasta)
    for alan, (alt, ust) in MAKUL_ARALIKLAR.items():
        deger = olgular.get(alan)
        if deger is not None and not (alt <= deger <= ust):
            uyarilar.append(f"{alan} = {deger} olağan aralığın ({alt}–{ust}) dışında.")
    if olgular.get("tansiyon_buyuk") is not None and olgular.get("tansiyon_kucuk") is not None:
        if olgular["tansiyon_kucuk"] >= olgular["tansiyon_buyuk"]:
            uyarilar.append("Küçük tansiyon büyük tansiyondan küçük olmalıdır; ölçümü kontrol edin.")
    bilinmeyenler = [anahtar for anahtar, _, _, _ in HASTA_ALANLARI[2:] if hasta_alan_degeri(hasta, anahtar) is None]
    if bilinmeyenler:
        uyarilar.append(
            "Bilinmeyen (null) değerler: " + ", ".join(a.replace("tahlil.", "") for a in bilinmeyenler)
            + ". Kural motoru bu koşulları 'bilinmiyor' sayar; bulanık triyaj bu girdiler için üyelik 0 kullanır."
        )
    return uyarilar


# --------------------------------------------------------------------------
# Modül 4 — kural tabanlı karar destek (Üye 8, 9)
# --------------------------------------------------------------------------

def kural_cikarimi(hasta: dict, kurallar: list) -> dict:
    olgular = _duzlestir(hasta)
    baslangic = time.perf_counter()
    karar = ileri_zincirleme(olgular, kurallar)
    sure_ms = (time.perf_counter() - baslangic) * 1000
    aciklama = karar_aciklamasi(karar, kurallar)
    kural_sozlugu = {k["kural_id"]: k for k in kurallar}
    return {
        **karar,
        "olgular": olgular,
        "aciklama": aciklama,
        "sure_ms": sure_ms,
        "ateslenen_detay": [kural_sozlugu[k] for k in karar["ateslenen_kurallar"]],
        # Üye 8'in iki değerli eşleştirmesi: ilk tur doğrudan eşleşen kurallar
        "dogrudan_eslesen": [k["kural_id"] for k in eslesen_kurallar(kurallar, hasta)],
    }


# --------------------------------------------------------------------------
# Modül 5 — bulanık triyaj (Üye 10)
# --------------------------------------------------------------------------

BULANIK_DEGISKENLER = {
    "ates": ("Ateş (°C)", 33.0, 43.0),
    "nabiz": ("Nabız (atım/dk)", 30.0, 200.0),
    "tansiyon_buyuk": ("Büyük tansiyon (mmHg)", 50.0, 250.0),
    "agri_seviyesi": ("Ağrı seviyesi (0–10)", 0.0, 10.0),
}


def bulanik_triyaj(hasta: dict) -> dict:
    baslangic = time.perf_counter()
    sonuc = bulanik_triyaj_hesapla(hasta)
    sure_ms = (time.perf_counter() - baslangic) * 1000
    # Grafik için birleşik çıkış eğrisi (aynı Mamdani adımları, aynı girdiler)
    z, egri, _ = mamdani_cikarim(bulaniklastir(hasta))
    kontrol = agirlik_merkezi_hesapla(z, egri)
    eksik = [d for d in BULANIK_DEGISKENLER if hasta.get(d) is None]
    gecerli = bool(sonuc["tetiklenen_kurallar"])
    if gecerli:
        neden = None
    elif len(eksik) == len(BULANIK_DEGISKENLER):
        neden = "tüm bulanık girdiler (ateş, nabız, büyük tansiyon, ağrı) bilinmiyor"
    else:
        neden = ("Üye 10'un bulanık kural tabanı bu bulgu kombinasyonunu kapsamıyor (hiçbir kural ateşlenmedi); "
                 "0.0 değeri ağırlık merkezi formülündeki sıfıra bölme korumasıdır, klinik bir puan değildir")
    return {
        **sonuc,
        # Hiç kural ateşlenmediyse birleşik alan boştur; ağırlık merkezi tanımsızdır.
        # Ekip fonksiyonunun döndürdüğü 0.0 korunur, ancak arayüz bunu geçerli aciliyet saymaz.
        "gecerli": gecerli,
        "gecersiz_neden": neden,
        "z_ekseni": z,
        "birlesik_egri": egri,
        "tutarlilik": kontrol == sonuc["aciliyet_katsayisi"],
        "hic_kural_ateslenmedi": not sonuc["tetiklenen_kurallar"],
        "eksik_girdiler": eksik,
        "sure_ms": sure_ms,
    }


def uyelik_egrileri(degisken: str, nokta: int = 241) -> tuple:
    """Üye 10'un bulaniklastir() fonksiyonunu örnekleyerek giriş kümelerini çıkarır."""
    _, alt, ust = BULANIK_DEGISKENLER[degisken]
    xs = [alt + (ust - alt) * i / (nokta - 1) for i in range(nokta)]
    egriler: dict = {}
    for x in xs:
        for kume, mu in bulaniklastir({degisken: x})[degisken].items():
            egriler.setdefault(kume, []).append(mu)
    return xs, egriler


def cikis_egrileri() -> tuple:
    z = list(range(0, 101))
    egriler: dict = {}
    for deger in z:
        for kume, mu in cikis_aciliyet_uyelik(deger).items():
            egriler.setdefault(kume, []).append(mu)
    return z, egriler


def bulanik_kural_tablosu() -> list:
    return [
        {
            "kural_id": kid,
            "kosul": f" {baglac} ".join(f"{d} = {k}" for d, k in kosullar),
            "sonuc": sonuc,
        }
        for kid, kosullar, baglac, sonuc in BULANIK_KURALLAR
    ]


# --------------------------------------------------------------------------
# Modül 3 — Minimax / Alfa-Beta (Üye 6, 7)
# --------------------------------------------------------------------------

def acil_vaka(hasta: dict, aciliyet: float, onerilen_birim) -> dict:
    return acil_vaka_olustur(hasta["hasta_id"], aciliyet, hasta["kaynak_ihtiyaci"], onerilen_birim)


def oyunu_oynat(durum, derinlik: int, azami_adim: int = 50) -> dict:
    """Her iki oyuncu da sırayla Alfa-Beta kararıyla oynar; oyun bitene kadar ilerler."""
    adimlar = []
    for _ in range(azami_adim):
        if durum.terminal_mi():
            break
        karar = alfa_beta_karar(durum, derinlik)
        hamle = karar["secilen_hamle"]
        oyuncu = durum.sira
        durum = durum.uygula(hamle)
        adimlar.append({
            "oyuncu": oyuncu,
            "hamle": hamle,
            "skor": karar["minimax_skoru"],
            "kalan": dict(durum.kaynaklar),
        })
    return {
        "adimlar": adimlar,
        "son_fayda": durum.fayda(),
        "acil_atandi": durum.acil_atandi_mi(),
        "atananlar": [(oyuncu, vaka["vaka_id"]) for oyuncu, vaka in durum.atananlar],
        "kalan_kaynaklar": dict(durum.kaynaklar),
        "bitti": durum.terminal_mi(),
    }


def kaynak_dagitimi(acil: dict, kaynaklar: dict, planli: list, derinlik: int) -> dict:
    durum = baslangic_durumu(kaynaklar, acil_vaka=acil, planli_vakalar=planli)
    ilk_hamleler = durum.hamleler()
    analiz = budama_analizi(durum, derinlik)
    oyun = oyunu_oynat(durum, derinlik)
    secilen = analiz["alfa_beta"]["secilen_hamle"]
    if not ilk_hamleler:
        yorum = "Boştaki kaynaklar hiçbir vakaya yetmiyor; oyun başlangıçta bitmiş, atama yapılamaz."
    elif acil["vaka_id"] not in ilk_hamleler:
        yorum = "Boştaki kaynaklar acil vakanın ihtiyacını karşılamıyor; MAX acil vakaya kaynak ayıramaz."
    elif secilen == acil["vaka_id"]:
        yorum = f"MAX ilk hamlede acil vaka {acil['vaka_id']} için kaynak ayırıyor."
    else:
        yorum = f"MAX ilk hamlede '{secilen}' seçiyor; acil vakaya hemen kaynak ayrılmıyor."
    return {
        "acil_vaka": acil,
        "baslangic_kaynaklari": dict(kaynaklar),
        "ilk_hamleler": ilk_hamleler,
        "analiz": analiz,
        "oyun": oyun,
        "acil_kaynak_aldi": secilen == acil["vaka_id"],
        "yorum": yorum,
        "uyum": all(
            analiz["minimax"][a] == analiz["alfa_beta"][a]
            for a in ("secilen_hamle", "minimax_skoru", "secilen_kaynak")
        ),
    }


def budama_serisi(acil: dict, kaynaklar: dict, planli: list, derinlikler) -> list:
    durum = baslangic_durumu(kaynaklar, acil_vaka=acil, planli_vakalar=planli)
    return [budama_analizi(durum, d) for d in derinlikler]


# --------------------------------------------------------------------------
# Modül 2 — arama (Üye 2, 3, 4, 5)
# --------------------------------------------------------------------------

def rota_ara(graf, baslangic: str, hedef: str, algoritmalar=None) -> list:
    """Seçilen algoritmaları çalıştırır; hepsi seçiliyse Üye 5'in karşılaştırma fonksiyonunu kullanır."""
    if algoritmalar is None or list(algoritmalar) == ALGORITMA_SIRASI:
        return algoritmalari_karsilastir(graf, baslangic, hedef)
    return [ALGORITMALAR[ad](graf, baslangic, hedef) for ad in algoritmalar]


def yol_kenarlari(graf, yol: list) -> list:
    """Yoldaki ardışık düğümler için (a, b, maliyet) listesi."""
    sonuc = []
    for a, b in zip(yol, yol[1:]):
        maliyet = min((m for k, m in graf.komsular(a) if k == b), default=None)
        sonuc.append((a, b, maliyet))
    return sonuc


def performans_karsilastirmasi(tekrar: int) -> list:
    """Üye 5'in tum_senaryolari_calistir() fonksiyonunu proje kökünde çalıştırır."""
    with proje_kokunde():
        return tum_senaryolari_calistir(tekrar)


def performans_ozeti(sonuclar: list) -> list:
    """(harita, algoritma) bazında ortalamalar — Üye 5'in özet tablosuyla aynı tanım."""
    gruplar: dict = {}
    for s in sonuclar:
        gruplar.setdefault((s["harita"], s["algoritma"]), []).append(s)
    ozet = []
    for (harita, algoritma), satirlar in gruplar.items():
        n = len(satirlar)
        ozet.append({
            "harita": harita,
            "algoritma": algoritma,
            "ortalama_maliyet": sum(s["maliyet"] for s in satirlar) / n,
            "ortalama_dugum": sum(s["genisletilen_dugum"] for s in satirlar) / n,
            "ortalama_sure_ms": sum(s["ortalama_sure_ms"] for s in satirlar) / n,
            "senaryo_sayisi": n,
        })
    return ozet


# --------------------------------------------------------------------------
# Modül 1 — PEAS (Üye 2)
# --------------------------------------------------------------------------

ORTAM_ETIKETLERI = {
    "gozlemlenebilirlik": "Gözlemlenebilirlik",
    "determinizm": "Belirlenimcilik",
    "epizodiklik": "Epizodik / Ardışık",
    "dinamizm": "Dinamiklik",
    "ajan_sayisi": "Ajan sayısı",
}
ORTAM_DEGERLERI = {
    "kismen_gozlemlenebilir": "Kısmen gözlemlenebilir",
    "stokastik": "Stokastik",
    "ardisik": "Ardışık",
    "dinamik": "Dinamik",
    "coklu_ajan": "Çoklu ajan",
}


def peas_verisi() -> dict:
    return {
        "ajanlar": [peas.acil_koordinator_peas(), peas.sedye_robotu_peas()],
        "ortam": peas.ortam_ozellikleri(),
    }


# --------------------------------------------------------------------------
# Sistem durumu ve tanılama
# --------------------------------------------------------------------------

def _kontrol(modul: str, uye: str, kontrol: str, fn) -> dict:
    baslangic = time.perf_counter()
    try:
        durum, detay = fn()
    except Exception as hata:  # tanılama: her hatayı görünür kıl
        durum, detay = "HATA", f"{type(hata).__name__}: {hata}"
    return {
        "modul": modul,
        "uye": uye,
        "kontrol": kontrol,
        "durum": durum,
        "detay": detay,
        "sure_ms": (time.perf_counter() - baslangic) * 1000,
    }


def sistem_tanilamasi(veri: dict) -> list:
    """Her modülü gerçek verilerle çalıştırarak durumunu belirler."""
    kucuk = graf_olustur(veri["haritalar"]["Küçük"])
    h001 = next(h for h in veri["hastalar"] if h["hasta_id"] == "H001")

    def ortak():
        for harita in veri["haritalar"].values():
            capraz_dogrula(harita, veri["hastalar"], veri["kurallar"], veri["kaynaklar"], veri["planli_vakalar"])
        return "HAZIR", f"3 harita × 5 dosya çapraz doğrulandı ({len(veri['hastalar'])} hasta, {len(veri['kurallar'])} kural)."

    def ana_entegrasyon():
        if str(PROJE_KOKU) not in sys.path:
            sys.path.insert(0, str(PROJE_KOKU))
        main = importlib.import_module("main")
        senaryo = {"hasta": h001, "harita": str(HARITA_DOSYALARI["Küçük"])}
        with proje_kokunde():  # main.py göreli yollar kullanırsa da çalışsın
            sonuc = main.senaryo_calistir(senaryo)
        if sonuc is None:
            return "EKSİK", "main.senaryo_calistir() gövdesi boş (pass) — None döndürüyor. Masaüstü uygulaması kendi iş akışı adaptörünü kullanıyor."
        return "HAZIR", f"Dönüş tipi: {type(sonuc).__name__}"

    def peas_kontrol():
        p = peas_verisi()
        for ajan in p["ajanlar"]:
            for anahtar in "PEAS":
                if not ajan[anahtar]:
                    return "HATA", f"{ajan['ajan_adi']} için {anahtar} boş."
        return "HAZIR", f"2 ajan PEAS tablosu, {len(p['ortam'])} ortam özelliği."

    def graf_kontrol():
        bilgiler = []
        for ad, harita in veri["haritalar"].items():
            g = graf_yukle(str(HARITA_DOSYALARI[ad]))
            bilgiler.append(f"{ad}: {len(g.dugumler)} düğüm / {len(g.kenarlar)} kenar")
        return "HAZIR", "; ".join(bilgiler)

    def bilgisiz():
        sonuclar = [f(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2") for f in (bfs, dfs, ucs)]
        for s in sonuclar:
            if s["yol"][0] != "ACIL_GIRIS" or s["yol"][-1] != "AMELIYATHANE_B2":
                return "HATA", f"{s['algoritma']} yanlış yol üretti."
        ids_var = any(hasattr(bilgisiz_arama, ad) for ad in ("ids", "iddfs", "iteratif_derinlesen"))
        if not ids_var:
            return "UYARI", "BFS, DFS, UCS çalışıyor. README'de geçen IDS (yinelemeli derinleşen arama) bilgisiz_arama.py içinde yok."
        return "HAZIR", "BFS, DFS, UCS ve IDS çalışıyor."

    def bilgili():
        a = a_yildiz(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2", manhattan)
        g = greedy_best_first(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2", manhattan)
        u = ucs(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2")
        if a["maliyet"] != u["maliyet"]:
            return "HATA", f"A* maliyeti ({a['maliyet']}) UCS optimumundan ({u['maliyet']}) farklı."
        kus = bilgili_arama.kus_ucusu(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2")
        return "HAZIR", f"A* = UCS = {a['maliyet']} dk (optimal); Greedy = {g['maliyet']} dk; Öklid sezgiseli = {kus:.2f}."

    def karsilastirma():
        s = algoritmalari_karsilastir(kucuk, "ACIL_GIRIS", "AMELIYATHANE_B2")
        return "HAZIR", "Sıra: " + ", ".join(x["algoritma"] for x in s)

    def oyun_durumu_kur():
        acil = acil_vaka(h001, 85.0, "AMELIYATHANE")
        return baslangic_durumu(veri["kaynaklar"], acil_vaka=acil, planli_vakalar=veri["planli_vakalar"])

    def minimax_k():
        k = minimax_karar(oyun_durumu_kur(), 4)
        return "HAZIR", f"Seçilen hamle {k['secilen_hamle']}, skor {k['minimax_skoru']:.2f}, {k['genisletilen_dugum']} düğüm."

    def alfa_beta_k():
        satir = budama_analizi(oyun_durumu_kur(), 4)
        if satir["minimax"]["secilen_hamle"] != satir["alfa_beta"]["secilen_hamle"]:
            return "HATA", "Alfa-Beta ve Minimax farklı hamle seçti."
        return "HAZIR", f"Aynı karar; {satir['budanan_dugum']} düğüm budandı (%{satir['tasarruf_yuzdesi']:.1f})."

    def bilgi_tabani_k():
        n = len(veri["kurallar"])
        e = eslesen_kurallar(veri["kurallar"], h001)
        durum = "HAZIR" if n >= 20 else "UYARI"
        return durum, f"{n} kural yüklendi; H001 için doğrudan eşleşen {len(e)} kural."

    def cikarim_k():
        k = kural_cikarimi(h001, veri["kurallar"])
        if not k["aciklama"].strip():
            return "HATA", "Açıklama metni boş."
        return "HAZIR", f"H001 → {k['on_tani']} ({k['risk_seviyesi']}), {len(k['ateslenen_kurallar'])} kural ateşlendi."

    def bulanik_k():
        sifirlar = []
        for h in veri["hastalar"]:
            s = bulanik_triyaj_hesapla(h)
            if not s["tetiklenen_kurallar"]:
                sifirlar.append(h["hasta_id"])
        if sifirlar:
            return "UYARI", (
                "Çalışıyor. Ancak " + ", ".join(sifirlar)
                + " için hiçbir bulanık kural ateşlenmiyor; aciliyet 0.0 döner (kural tabanında kapsama boşluğu)."
            )
        return "HAZIR", "Tüm örnek hastalar için en az bir kural ateşleniyor."

    def uye11():
        from src.arayuz import app, senaryo_uretici
        s = senaryo_uretici.rastgele_senaryo()
        if not isinstance(s, dict) or "hasta" not in s:
            return "EKSİK", "rastgele_senaryo() senaryo döndürmüyor."
        if not callable(app.arayuz_calistir):
            return "EKSİK", "arayuz_calistir() yok."
        return "HAZIR", "Senaryo üretici ve masaüstü arayüzü bağlı."

    return [
        _kontrol("Ortak veri sözleşmesi", "Üye 1", "capraz_dogrula()", ortak),
        _kontrol("Ana entegrasyon (main.py)", "Üye 1", "senaryo_calistir()", ana_entegrasyon),
        _kontrol("Modül 1 — PEAS", "Üye 2", "peas.py", peas_kontrol),
        _kontrol("Modül 2 — Hastane grafı", "Üye 2", "graf_yukle()", graf_kontrol),
        _kontrol("Modül 2 — Bilgisiz arama", "Üye 3", "bfs / dfs / ucs", bilgisiz),
        _kontrol("Modül 2 — Bilgili arama", "Üye 4", "greedy / a_yildiz", bilgili),
        _kontrol("Modül 2 — Karşılaştırma", "Üye 5", "algoritmalari_karsilastir()", karsilastirma),
        _kontrol("Modül 3 — Minimax", "Üye 6", "minimax_karar()", minimax_k),
        _kontrol("Modül 3 — Alfa-Beta", "Üye 7", "alfa_beta_karar() / budama_analizi()", alfa_beta_k),
        _kontrol("Modül 4 — Bilgi tabanı", "Üye 8", "kurallari_yukle()", bilgi_tabani_k),
        _kontrol("Modül 4 — Çıkarım ve açıklama", "Üye 9", "ileri_zincirleme() / karar_aciklamasi()", cikarim_k),
        _kontrol("Modül 5 — Bulanık triyaj", "Üye 10", "bulanik_triyaj_hesapla()", bulanik_k),
        _kontrol("Arayüz ve senaryo", "Üye 11", "rastgele_senaryo() / arayuz_calistir()", uye11),
    ]
