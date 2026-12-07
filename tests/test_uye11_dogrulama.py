"""Üye 11 — beş modülün BAĞIMSIZ doğrulaması (entegrasyon öncesi kabul testleri).

Bu testler ekip fonksiyonlarının kendi çıktısına güvenmez; sonuçları test
içinde ayrıca yazılmış basit referans hesaplarla karşılaştırır:
  * Arama: yol kenarları grafta var mı, maliyet kenar toplamı mı, UCS/A*
    bağımsız Dijkstra ile aynı mı, BFS en az kenarlı mı.
  * Minimax/Alfa-Beta: kaba kuvvet minimax referansıyla aynı skor.
  * Kural: ateşlenen her kuralın koşulları olgularda gerçekten doğru mu,
    seçilen karar öncelik/risk kuralına uyuyor mu, açıklama kuralları anıyor mu.
  * Bulanık: üçgen/yamuk değerleri elle hesaplanmış noktalarla, Mamdani
    min-max ve ağırlık merkezi bağımsız hesapla aynı mı; sabit puan yok.
Ekip koduna dokunulmaz.
"""

import heapq
import itertools
from collections import deque
from math import inf

import pytest

from src.modul1_ajan import peas
from src.modul2_arama.bilgili_arama import a_yildiz, greedy_best_first, manhattan
from src.modul2_arama.bilgisiz_arama import bfs, dfs, ucs
from src.modul2_arama.hastane_grafi import graf_yukle
from src.modul3_rekabetci.alfa_beta import alfa_beta_karar
from src.modul3_rekabetci.budama_analizi import budama_analizi
from src.modul3_rekabetci.minimax import minimax_karar
from src.modul3_rekabetci.oyun_durumu import MAX, acil_vaka_olustur, baslangic_durumu
from src.modul4_kural.aciklama import karar_aciklamasi
from src.modul4_kural.cikarim_motoru import _duzlestir, ileri_zincirleme
from src.modul5_bulanik.durulastirma import agirlik_merkezi_hesapla, bulanik_triyaj_hesapla
from src.modul5_bulanik.mamdani import BULANIK_KURALLAR, cikis_aciliyet_uyelik, mamdani_cikarim
from src.modul5_bulanik.uyelik import bulaniklastir, ucgen, yamuk
from src.ortak.veri_io import json_oku

HARITALAR = {
    "Küçük": "data/graflar/ornek_harita.json",
    "Orta": "data/graflar/orta_harita.json",
    "Büyük": "data/graflar/buyuk_harita.json",
}


@pytest.fixture(scope="module", autouse=True)
def _kok(request):
    import os
    from pathlib import Path

    eski = os.getcwd()
    os.chdir(Path(__file__).resolve().parents[1])
    yield
    os.chdir(eski)


# ===================================================================== Modül 1
def test_peas_dort_bilesen_ve_ortam_ozellikleri():
    for ajan in (peas.acil_koordinator_peas(), peas.sedye_robotu_peas()):
        for anahtar in ("P", "E", "A", "S"):
            deger = next((v for k, v in ajan.items() if k.upper().startswith(anahtar)), None)
            assert deger, f"PEAS bileşeni eksik: {anahtar} — {list(ajan)}"
    ortam = peas.ortam_ozellikleri()
    assert ortam and len(ortam) >= 5


# ===================================================================== Modül 2
def _kenar_maliyeti(graf, a, b):
    maliyetler = [m for k, m in graf.komsular(a) if k == b]
    assert maliyetler, f"Yolda grafta olmayan kenar: {a} → {b}"
    return min(maliyetler)


def _dijkstra(graf, b, h):
    mesafe = {b: 0}
    kuyruk = [(0, b)]
    while kuyruk:
        d, u = heapq.heappop(kuyruk)
        if u == h:
            return d
        if d > mesafe.get(u, inf):
            continue
        for v, m in graf.komsular(u):
            if d + m < mesafe.get(v, inf):
                mesafe[v] = d + m
                heapq.heappush(kuyruk, (d + m, v))
    return None


def _en_az_kenar(graf, b, h):
    gorulen, kuyruk = {b: 0}, deque([b])
    while kuyruk:
        u = kuyruk.popleft()
        if u == h:
            return gorulen[u]
        for v, _ in graf.komsular(u):
            if v not in gorulen:
                gorulen[v] = gorulen[u] + 1
                kuyruk.append(v)
    return None


def _ciftler(graf):
    dugumler = list(graf.dugumler)
    return [(a, b) for a, b in itertools.product(dugumler, dugumler) if a != b]


@pytest.mark.parametrize("harita", list(HARITALAR))
def test_bes_arama_algoritmasi_tum_dugum_ciftlerinde_bagimsiz_dogrulanir(harita):
    graf = graf_yukle(HARITALAR[harita])
    for b, h in _ciftler(graf):
        optimum = _dijkstra(graf, b, h)
        sonuclar = [bfs(graf, b, h), dfs(graf, b, h), ucs(graf, b, h),
                    greedy_best_first(graf, b, h, manhattan), a_yildiz(graf, b, h, manhattan)]
        assert [s["algoritma"] for s in sonuclar] == ["BFS", "DFS", "UCS", "Greedy Best-First", "A*"]
        for s in sonuclar:
            assert s["genisletilen_dugum"] >= 1 and s["sure"] >= 0
            if optimum is None:
                assert s["yol"] == []
                continue
            yol = s["yol"]
            assert yol[0] == b and yol[-1] == h, (s["algoritma"], b, h, yol)
            assert len(set(yol)) == len(yol), "yolda döngü"
            toplam = sum(_kenar_maliyeti(graf, x, y) for x, y in zip(yol, yol[1:]))
            assert s["maliyet"] == toplam, (s["algoritma"], b, h, s["maliyet"], toplam)
            assert s["maliyet"] >= optimum
        bfs_s, _, ucs_s, _, a_s = sonuclar
        if optimum is not None:
            assert ucs_s["maliyet"] == optimum, (b, h)
            assert a_s["maliyet"] == optimum, (b, h)
            assert len(bfs_s["yol"]) - 1 == _en_az_kenar(graf, b, h)


@pytest.mark.parametrize("harita", list(HARITALAR))
def test_manhattan_sezgiseli_kabul_edilebilir(harita):
    """A*'ın optimal olması için h(n) ≤ gerçek maliyet olmalı."""
    graf = graf_yukle(HARITALAR[harita])
    for b, h in _ciftler(graf):
        gercek = _dijkstra(graf, b, h)
        if gercek is not None:
            assert manhattan(graf, b, h) <= gercek + 1e-9, (b, h)


def test_arama_gecersiz_dugum_hata_verir():
    graf = graf_yukle(HARITALAR["Küçük"])
    for fn in (bfs, dfs, ucs):
        with pytest.raises((ValueError, KeyError)):
            fn(graf, "YOK", "ACIL_GIRIS")
    with pytest.raises((ValueError, KeyError)):
        a_yildiz(graf, "ACIL_GIRIS", "YOK", manhattan)


# ===================================================================== Modül 3
def _referans_minimax(durum, derinlik):
    """Budamasız, sayaçsız, en sade minimax (referans)."""
    if durum.terminal_mi():
        return durum.fayda()
    if derinlik <= 0:
        return durum.degerlendir()
    degerler = [_referans_minimax(durum.uygula(h), derinlik - 1) for h in durum.hamleler()]
    return max(degerler) if durum.sira == MAX else min(degerler)


def _durumlar():
    planli = json_oku("data/kaynaklar/planli_vakalar.json")
    for kaynak, aciliyet in itertools.product(
        ({"bos_yogun_bakim_yatagi": 2, "bos_ameliyathane": 1, "hazir_cerrahi_ekip": 2},
         {"bos_yogun_bakim_yatagi": 2, "bos_ameliyathane": 2, "hazir_cerrahi_ekip": 2},
         {"bos_yogun_bakim_yatagi": 3, "bos_ameliyathane": 3, "hazir_cerrahi_ekip": 3}),
        (20.0, 55.0, 90.0)):
        acil = acil_vaka_olustur("H001", aciliyet,
                                 {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1}, "AMELIYATHANE")
        yield baslangic_durumu(kaynak, acil, planli)


@pytest.mark.parametrize("derinlik", (1, 2, 3, 5))
def test_minimax_ve_alfa_beta_referans_minimax_ile_ayni(derinlik):
    for durum in _durumlar():
        beklenen = _referans_minimax(durum, derinlik)
        mm = minimax_karar(durum, derinlik)
        ab = alfa_beta_karar(durum, derinlik)
        assert mm["minimax_skoru"] == pytest.approx(beklenen)
        assert ab["minimax_skoru"] == pytest.approx(beklenen)
        # seçilen hamle gerçekten kök değerini veriyor
        assert _referans_minimax(durum.uygula(ab["secilen_hamle"]), derinlik - 1) == pytest.approx(beklenen)
        assert ab["genisletilen_dugum"] <= mm["genisletilen_dugum"]


def test_alfa_beta_gercekten_budar_ve_analiz_tutarli():
    toplam_budanan = 0
    for durum in _durumlar():
        a = budama_analizi(durum, 6)
        assert a["budanan_dugum"] == a["minimax"]["genisletilen_dugum"] - a["alfa_beta"]["genisletilen_dugum"]
        assert a["minimax"]["secilen_hamle"] == a["alfa_beta"]["secilen_hamle"]
        toplam_budanan += a["budanan_dugum"]
    assert toplam_budanan > 0


def test_degerlendirme_fonksiyonu_sabit_degil():
    planli = json_oku("data/kaynaklar/planli_vakalar.json")
    kaynak = {"bos_yogun_bakim_yatagi": 3, "bos_ameliyathane": 3, "hazir_cerrahi_ekip": 3}
    ihtiyac = {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1}
    d1 = baslangic_durumu(kaynak, acil_vaka_olustur("H", 20, ihtiyac), planli).degerlendir()
    d2 = baslangic_durumu(kaynak, acil_vaka_olustur("H", 90, ihtiyac), planli).degerlendir()
    assert d1 != d2


# ===================================================================== Modül 4
_OPERATORLER = {
    "==": lambda a, b: a == b, "!=": lambda a, b: a != b,
    ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b, "<": lambda a, b: a < b,
}
_RISK = {"DUSUK": 1, "ORTA": 2, "YUKSEK": 3, "KRITIK": 4}


def _kosul_dogru(kosul, olgular):
    if kosul["alan"] == "on_tani":  # zincirleme: daha önce türetilmiş ön tanıya atıf
        return olgular.get(kosul["deger"]) is True
    deger = olgular.get(kosul["alan"])
    if deger is None:
        return False
    return _OPERATORLER[kosul["operator"]](deger, kosul["deger"])


def test_kural_tabani_if_then_yapisi():
    kurallar = json_oku("data/kurallar/ornek_kurallar.json")
    assert len(kurallar) >= 20
    for k in kurallar:
        assert k["kosullar"] and k["sonuc_on_tani"] and isinstance(k["oncelik"], int)
        assert k["kosul_birlestirme"] in ("AND", "OR")
        assert all(c["operator"] in _OPERATORLER for c in k["kosullar"])


def test_ileri_zincirleme_bagimsiz_kosul_kontrolu_ve_cakisma_cozumu():
    kurallar = json_oku("data/kurallar/ornek_kurallar.json")
    kural = {k["kural_id"]: k for k in kurallar}
    for hasta in json_oku("data/hastalar/ornek_hastalar.json"):
        sonuc = ileri_zincirleme(_duzlestir(hasta), kurallar)
        olgular = sonuc["son_olgular"]
        for kid in sonuc["ateslenen_kurallar"]:
            k = kural[kid]
            sonuclar = [_kosul_dogru(c, olgular) for c in k["kosullar"]]
            assert (all(sonuclar) if k["kosul_birlestirme"] == "AND" else any(sonuclar)), (hasta["hasta_id"], kid)
        # sabit nokta: ateşlenmemiş ve tüm koşulları bilinen-doğru kural kalmamalı
        for kid, k in kural.items():
            if kid in sonuc["ateslenen_kurallar"]:
                continue
            sonuclar = [_kosul_dogru(c, olgular) for c in k["kosullar"]]
            assert not (all(sonuclar) if k["kosul_birlestirme"] == "AND" else any(sonuclar)), (hasta["hasta_id"], kid)
        if sonuc["ateslenen_kurallar"]:
            ateslenen = [kural[k] for k in sonuc["ateslenen_kurallar"]]
            en_iyi = max(ateslenen, key=lambda k: (_RISK[k["risk_seviyesi"]], -k["oncelik"], len(k["kosullar"])))
            assert sonuc["secilen_kural_id"] == en_iyi["kural_id"]
            assert sonuc["on_tani"] == en_iyi["sonuc_on_tani"]
            metin = karar_aciklamasi(sonuc, kurallar)
            for kid in sonuc["ateslenen_kurallar"]:
                assert kid in metin, (hasta["hasta_id"], kid)
        else:
            assert sonuc["on_tani"] is None


def test_hasta_verisi_degisince_kural_karari_degisir():
    kurallar = json_oku("data/kurallar/ornek_kurallar.json")
    hasta = json_oku("data/hastalar/ornek_hastalar.json")[0]
    stabil = {**hasta, "gogus_agrisi": False, "nabiz": 78, "ates": 36.7, "tansiyon_buyuk": 120,
              "tansiyon_kucuk": 80, "agri_seviyesi": 1, "tahlil": {"troponin_yuksek": False, "lokosit": 7000}}
    a = ileri_zincirleme(_duzlestir(hasta), kurallar)
    b = ileri_zincirleme(_duzlestir(stabil), kurallar)
    assert a["on_tani"] != b["on_tani"]


# ===================================================================== Modül 5
@pytest.mark.parametrize("x,beklenen", [(0, 0.0), (2.5, 0.5), (5, 1.0), (7.5, 0.5), (10, 0.0), (-1, 0.0)])
def test_ucgen_elle_hesaplanan(x, beklenen):
    assert ucgen(x, 0, 5, 10) == pytest.approx(beklenen)


@pytest.mark.parametrize("x,beklenen", [(0, 0.0), (1, 0.5), (2, 1.0), (5, 1.0), (6.5, 0.5), (8, 0.0)])
def test_yamuk_elle_hesaplanan(x, beklenen):
    assert yamuk(x, 0, 2, 5, 8) == pytest.approx(beklenen)


def _bagimsiz_mamdani(hasta):
    """Kural listesi ve çıkış kümeleri Üye 10'dan; min-max ve centroid burada ayrıca hesaplanır."""
    u = bulaniklastir(hasta)
    guc = [(min(u[d][k] for d, k in kosul), sonuc) for _, kosul, _, sonuc in BULANIK_KURALLAR]
    egri = [max([min(w, cikis_aciliyet_uyelik(z)[s]) for w, s in guc if w > 0] or [0.0]) for z in range(101)]
    payda = sum(egri)
    return egri, (round(sum(z * m for z, m in zip(range(101), egri)) / payda, 2) if payda else 0.0)


def test_mamdani_ve_centroid_tum_hastalarda_bagimsiz_hesapla_ayni():
    for hasta in json_oku("data/hastalar/ornek_hastalar.json"):
        egri, beklenen = _bagimsiz_mamdani(hasta)
        z, birlesik, _ = mamdani_cikarim(bulaniklastir(hasta))
        assert birlesik == pytest.approx(egri)
        assert agirlik_merkezi_hesapla(z, birlesik) == beklenen
        assert bulanik_triyaj_hesapla(hasta)["aciliyet_katsayisi"] == beklenen


def test_tek_kural_elle_hesaplanan_centroid():
    """Yalnız nabız=124 bilinir → μ_taşikardi=1 → yalnız K_BUL_10 (YÜKSEK, w=1) ateşlenir.
    Birleşik alan kırpılmamış YÜKSEK üçgeni (60,75,88); ayrık centroid elle:
    Σ z·μ(z) / Σ μ(z), z = 0..100."""
    hasta = {"ates": None, "nabiz": 124, "tansiyon_buyuk": None, "agri_seviyesi": None}
    mu = [0.0 if z <= 60 or z >= 88 else ((z - 60) / 15 if z <= 75 else (88 - z) / 13) for z in range(101)]
    beklenen = round(sum(z * m for z, m in enumerate(mu)) / sum(mu), 2)
    sonuc = bulanik_triyaj_hesapla(hasta)
    assert [k["kural_id"] for k in sonuc["tetiklenen_kurallar"]] == ["K_BUL_10"]
    assert sonuc["aciliyet_katsayisi"] == beklenen
    assert 73 < beklenen < 75


def test_bulanik_puan_sabit_degil_ve_girdiyle_degisir():
    taban = {"ates": 36.8, "nabiz": 80, "tansiyon_buyuk": 120, "agri_seviyesi": 1}
    puanlar = {bulanik_triyaj_hesapla({**taban, "nabiz": n})["aciliyet_katsayisi"] for n in (80, 100, 110, 130, 160)}
    assert len(puanlar) >= 3
    hafif = bulanik_triyaj_hesapla(taban)["aciliyet_katsayisi"]
    agir = bulanik_triyaj_hesapla({"ates": 39.6, "nabiz": 135, "tansiyon_buyuk": 160, "agri_seviyesi": 9})["aciliyet_katsayisi"]
    assert hafif < 35 < 80 <= agir
