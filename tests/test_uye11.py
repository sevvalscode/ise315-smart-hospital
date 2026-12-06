"""Üye 11 — arayüz adaptörleri (src/arayuz/smart_hospital_gui), senaryo üretici ve uçtan uca iş akışı testleri.

Her test, arayüzün gösterdiği değerin ilgili ekip fonksiyonunun doğrudan
çağrısıyla birebir aynı olduğunu da doğrular (sahte/sabit sonuç yok).
"""

import copy
from math import inf

import pytest

from src.arayuz import senaryo_uretici
from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui import is_akisi as ia
from src.arayuz.smart_hospital_gui import senaryo as sn
from src.modul2_arama.bilgili_arama import a_yildiz, manhattan
from src.modul2_arama.bilgisiz_arama import ucs
from src.modul3_rekabetci.alfa_beta import alfa_beta_karar
from src.modul3_rekabetci.oyun_durumu import acil_vaka_olustur, baslangic_durumu
from src.modul4_kural.cikarim_motoru import _duzlestir, ileri_zincirleme
from src.modul5_bulanik.durulastirma import bulanik_triyaj_hesapla
from src.modul5_bulanik.uyelik import bulaniklastir


@pytest.fixture(scope="module")
def veri():
    return ad.veri_yukle()


def _bilinmeyen_hasta(veri):
    hasta = copy.deepcopy(veri["hastalar"][0])
    for alan in ("yas", "ates", "nabiz", "tansiyon_buyuk", "tansiyon_kucuk", "gogus_agrisi", "agri_seviyesi"):
        hasta[alan] = None
    hasta["tahlil"] = {"troponin_yuksek": None, "lokosit": None}
    return hasta


# --------------------------------------------------------------- veri
def test_veri_yukle_tum_dosyalari_sozlesmeyle_okur(veri):
    assert set(veri) == {"kurallar", "hastalar", "kaynaklar", "planli_vakalar", "haritalar"}
    assert list(veri["haritalar"]) == ["Küçük", "Orta", "Büyük"]
    assert len(veri["kurallar"]) >= 20
    assert len(veri["hastalar"]) == 10


# ----------------------------------------------------- demo senaryosu
def test_demo_senaryosu_uctan_uca_ve_gercek_ciktilarla_ayni(veri):
    senaryo = sn.demo_senaryosu(veri)
    sonuc = ia.acil_senaryo_calistir(senaryo, veri, derinlik=6)

    assert [a["ad"] for a in sonuc["adimlar"]] == list(ia.ADIMLAR)
    assert sonuc["basarili"]
    assert all(a["durum"] in (ia.TAMAM, ia.UYARI) for a in sonuc["adimlar"])

    hasta = senaryo["hasta"]
    # Kural çıkarımı == Üye 9'un ileri_zincirleme çıktısı
    dogrudan = ileri_zincirleme(_duzlestir(hasta), veri["kurallar"])
    for alan in ("on_tani", "risk_seviyesi", "onerilen_birim", "ateslenen_kurallar", "eksik_kanit"):
        assert sonuc["kural"][alan] == dogrudan[alan]
    assert sonuc["kural"]["onerilen_birim"] == "AMELIYATHANE"

    # Bulanık aciliyet == Üye 10'un çıktısı
    bulanik = bulanik_triyaj_hesapla(hasta)
    assert sonuc["bulanik"]["aciliyet_katsayisi"] == bulanik["aciliyet_katsayisi"]
    assert sonuc["bulanik"]["tutarlilik"]

    # Kaynak kararı == Üye 7'nin alfa_beta_karar çıktısı (aynı girdilerle)
    acil = acil_vaka_olustur(hasta["hasta_id"], bulanik["aciliyet_katsayisi"], hasta["kaynak_ihtiyaci"],
                             dogrudan["onerilen_birim"])
    durum = baslangic_durumu(senaryo["kaynaklar"], acil, senaryo["planli_vakalar"])
    karar = alfa_beta_karar(durum, 6)
    assert sonuc["kaynak"]["analiz"]["alfa_beta"]["secilen_hamle"] == karar["secilen_hamle"] == "H001"
    assert sonuc["kaynak"]["uyum"]
    assert sonuc["kaynak"]["acil_kaynak_aldi"]

    # Rota == Üye 4'ün A* çıktısı; UCS ile optimal
    graf = ad.graf_olustur(veri["haritalar"]["Büyük"])
    a = a_yildiz(graf, "ACIL_GIRIS", "AMELIYATHANE_B2", manhattan)
    assert sonuc["rota"]["birincil"]["yol"] == a["yol"]
    assert sonuc["rota"]["birincil"]["maliyet"] == a["maliyet"] == ucs(graf, "ACIL_GIRIS", "AMELIYATHANE_B2")["maliyet"]
    assert sonuc["rota"]["optimal_dogrulandi"]
    assert [s["algoritma"] for s in sonuc["rota"]["sonuclar"]] == ad.ALGORITMA_SIRASI

    # Açıklama gerçek değerleri içerir
    metin = sonuc["aciklama"]
    assert dogrudan["on_tani"] in metin
    assert f"{bulanik['aciliyet_katsayisi']:.2f}" in metin
    assert " → ".join(a["yol"]) in metin


def test_her_ornek_hasta_icin_akis_tamamlanir(veri):
    for hasta in veri["hastalar"]:
        senaryo = sn.ornek_hasta_senaryosu(veri, hasta["hasta_id"], "Büyük")
        sonuc = ia.acil_senaryo_calistir(senaryo, veri, derinlik=4)
        assert not any(a["durum"] == ia.HATA for a in sonuc["adimlar"]), sonuc["adimlar"]
        if sonuc["kural"]["onerilen_birim"]:
            r = sonuc["rota"]
            assert r["birincil"]["yol"][0] == hasta["konum"]
            assert r["birincil"]["yol"][-1] == veri["haritalar"]["Büyük"]["birim_dugumleri"][r["birim"]]


def test_ilerleme_geri_cagrisi_her_adimi_bildirir(veri):
    olaylar = []
    ia.acil_senaryo_calistir(sn.demo_senaryosu(veri), veri, 3, ilerleme=lambda i, a, d: olaylar.append((i, d)))
    bitenler = [i for i, d in olaylar if d != "CALISIYOR"]
    assert bitenler == list(range(len(ia.ADIMLAR)))


# ----------------------------------------------------- senaryo üretici
def test_rastgele_senaryo_tohumla_tekrarlanabilir(veri):
    a = sn.rastgele_senaryo_uret(veri, tohum=42)
    b = sn.rastgele_senaryo_uret(veri, tohum=42)
    c = sn.rastgele_senaryo_uret(veri, tohum=43)
    a.pop("olusturma"), b.pop("olusturma"), c.pop("olusturma")
    assert a == b
    assert a != c


@pytest.mark.parametrize("tohum", range(1, 31))
def test_rastgele_senaryolar_gecerli_ve_akis_hatasiz(veri, tohum):
    s = sn.rastgele_senaryo_uret(veri, tohum=tohum)
    harita = veri["haritalar"][s["harita_adi"]]
    ad.hasta_dogrula(s["hasta"], harita, veri)  # hata yükseltmemeli
    assert harita["dugumler"][s["hasta"]["konum"]]["birim"].casefold() not in {"asansor", "merdiven"}
    sonuc = ia.acil_senaryo_calistir(s, veri, derinlik=4, robot_modu=tohum % 2 == 0)
    assert not any(a["durum"] == ia.HATA for a in sonuc["adimlar"]), sonuc["adimlar"]
    assert sonuc["aciklama"]


def test_senaryo_uretici_sozlesme_fonksiyonu():
    s = senaryo_uretici.rastgele_senaryo(tohum=5)
    assert {"hasta", "kaynaklar", "planli_vakalar", "harita_adi"} <= set(s)
    assert s == {**senaryo_uretici.rastgele_senaryo(tohum=5), "olusturma": s["olusturma"]}


# ------------------------------------------------ hata ve eksik değerler
def test_tum_olcumler_bilinmiyorsa_cokmez_ve_durumu_dogru_raporlar(veri):
    senaryo = {**sn.demo_senaryosu(veri), "hasta": _bilinmeyen_hasta(veri)}
    sonuc = ia.acil_senaryo_calistir(senaryo, veri, 4)
    durum = {a["ad"]: a["durum"] for a in sonuc["adimlar"]}
    assert durum["Hasta olguları"] == ia.UYARI
    assert durum["Kural çıkarımı"] == ia.UYARI and sonuc["kural"]["on_tani"] is None
    assert durum["Bulanık aciliyet"] == ia.UYARI and sonuc["bulanik"]["aciliyet_katsayisi"] == 0.0
    assert durum["Rota arama"] == ia.ATLANDI
    assert not sonuc["basarili"]
    assert "Uçtan uca karar tamamlanamadı" in sonuc["aciklama"]


def test_gecersiz_konum_hata_ve_sonraki_adimlar_atlanir(veri):
    senaryo = sn.demo_senaryosu(veri)
    senaryo["hasta"]["konum"] = "OLMAYAN_DUGUM"
    sonuc = ia.acil_senaryo_calistir(senaryo, veri)
    assert sonuc["adimlar"][1]["durum"] == ia.HATA
    assert "OLMAYAN_DUGUM" in sonuc["adimlar"][1]["ozet"]
    assert all(a["durum"] == ia.ATLANDI for a in sonuc["adimlar"][2:])
    assert not sonuc["basarili"]


def test_eksik_zorunlu_alan_reddedilir(veri):
    senaryo = sn.demo_senaryosu(veri)
    del senaryo["hasta"]["nabiz"]
    sonuc = ia.acil_senaryo_calistir(senaryo, veri)
    assert sonuc["adimlar"][1]["durum"] == ia.HATA


def test_planli_vaka_kimligiyle_cakisan_hasta_reddedilir(veri):
    hasta = {**copy.deepcopy(veri["hastalar"][0]), "hasta_id": "P001"}
    with pytest.raises(ValueError, match="çakışıyor"):
        ad.hasta_dogrula(hasta, veri["haritalar"]["Büyük"], veri)


def test_negatif_kaynak_reddedilir(veri):
    with pytest.raises(ValueError):
        ad.dogrula_kaynaklar_ve_vakalar({**veri["kaynaklar"], "bos_ameliyathane": -1}, veri["planli_vakalar"])


def test_olagan_disi_deger_uyari_uretir(veri):
    hasta = {**copy.deepcopy(veri["hastalar"][0]), "ates": 47.0, "tansiyon_kucuk": 200}
    uyarilar = ad.hasta_dogrula(hasta, veri["haritalar"]["Büyük"], veri)
    assert any("ates" in u for u in uyarilar)
    assert any("Küçük tansiyon" in u for u in uyarilar)


def test_kaynak_yoksa_oyun_baslangicta_biter(veri):
    senaryo = sn.demo_senaryosu(veri)
    senaryo["kaynaklar"] = {k: 0 for k in senaryo["kaynaklar"]}
    sonuc = ia.acil_senaryo_calistir(senaryo, veri)
    kaynak = next(a for a in sonuc["adimlar"] if a["ad"] == "Kaynak dağıtımı")
    assert kaynak["durum"] == ia.UYARI
    assert sonuc["kaynak"]["analiz"]["alfa_beta"]["secilen_hamle"] is None
    assert not sonuc["kaynak"]["acil_kaynak_aldi"]
    assert sonuc["rota"]["birincil"]["yol"]  # rota yine hesaplanır


# ------------------------------------------------------------ robot modu
def test_robot_modu_merdiven_kenarlarini_cikarir(veri):
    harita = veri["haritalar"]["Orta"]
    normal = ad.graf_olustur(harita)
    robot = ad.graf_olustur(harita, robot_modu=True)
    merdiven = [k for k in harita["kenarlar"] if ad.merdiven_gecisi_mi(k, harita["dugumler"])]
    assert len(merdiven) == 1
    assert len(robot.kenarlar) == len(normal.kenarlar) - 1
    # Orta haritada 3. kata yalnızca merdivenle çıkılır
    assert a_yildiz(normal, "ACIL_GIRIS", "YOGUN_BAKIM_B3", manhattan)["yol"]
    assert a_yildiz(robot, "ACIL_GIRIS", "YOGUN_BAKIM_B3", manhattan)["yol"] == []


def test_robot_modunda_erisilemeyen_hedef_uyari_verir(veri):
    hasta = next(h for h in veri["hastalar"] if h["hasta_id"] == "H003")  # hipertansif kriz → YOGUN_BAKIM
    senaryo = sn.ornek_hasta_senaryosu(veri, hasta["hasta_id"], "Orta")
    sonuc = ia.acil_senaryo_calistir(senaryo, veri, robot_modu=True)
    rota = next(a for a in sonuc["adimlar"] if a["ad"] == "Rota arama")
    assert rota["durum"] == ia.UYARI and "yol bulunamadı" in rota["ozet"]
    assert "erişilebilir yol yok" in sonuc["aciklama"]


# ------------------------------------------------- oyun ve arama adaptörleri
def test_oyunu_oynat_terminal_duruma_ulasir_ve_kaynaklari_asmaz(veri):
    acil = acil_vaka_olustur("H001", 80, {"yogun_bakim_yatagi": 1, "ameliyathane": 1, "cerrahi_ekip": 1}, "AMELIYATHANE")
    kaynaklar = {"bos_yogun_bakim_yatagi": 3, "bos_ameliyathane": 2, "hazir_cerrahi_ekip": 3}
    oyun = ad.oyunu_oynat(baslangic_durumu(kaynaklar, acil, veri["planli_vakalar"]), 6)
    assert oyun["bitti"]
    assert all(v >= 0 for v in oyun["kalan_kaynaklar"].values())
    assert oyun["acil_atandi"]


@pytest.mark.parametrize("derinlik", (1, 2, 4, 8))
def test_budama_serisi_minimax_ile_ayni_karar(veri, derinlik):
    acil = acil_vaka_olustur("H001", 50, {"yogun_bakim_yatagi": 0, "ameliyathane": 1, "cerrahi_ekip": 1}, "AMELIYATHANE")
    kaynaklar = {"bos_yogun_bakim_yatagi": 2, "bos_ameliyathane": 2, "hazir_cerrahi_ekip": 2}
    satir = ad.budama_serisi(acil, kaynaklar, veri["planli_vakalar"], [derinlik])[0]
    assert satir["minimax"]["secilen_hamle"] == satir["alfa_beta"]["secilen_hamle"]
    assert satir["minimax"]["minimax_skoru"] == satir["alfa_beta"]["minimax_skoru"]
    assert satir["alfa_beta"]["genisletilen_dugum"] <= satir["minimax"]["genisletilen_dugum"]


def test_rota_ara_tek_algoritma_ve_yol_kenarlari(veri):
    graf = ad.graf_olustur(veri["haritalar"]["Küçük"])
    sonuc = ad.rota_ara(graf, "ACIL_GIRIS", "YOGUN_BAKIM_B2", ["UCS"])
    assert [s["algoritma"] for s in sonuc] == ["UCS"]
    kenarlar = ad.yol_kenarlari(graf, sonuc[0]["yol"])
    assert sum(m for *_, m in kenarlar) == sonuc[0]["maliyet"]


def test_performans_ozeti_ortalamalari():
    satirlar = [
        {"harita": "Kucuk", "algoritma": "A*", "maliyet": 10, "genisletilen_dugum": 4, "ortalama_sure_ms": 1.0},
        {"harita": "Kucuk", "algoritma": "A*", "maliyet": 20, "genisletilen_dugum": 6, "ortalama_sure_ms": 3.0},
    ]
    ozet = ad.performans_ozeti(satirlar)
    assert ozet == [{"harita": "Kucuk", "algoritma": "A*", "ortalama_maliyet": 15, "ortalama_dugum": 5,
                     "ortalama_sure_ms": 2.0, "senaryo_sayisi": 2}]


def test_performans_karsilastirmasi_herhangi_dizinden_calisir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # Üye 5'in göreli yolları adaptörle proje kökünde çözülmeli
    sonuclar = ad.performans_karsilastirmasi(1)
    assert len(sonuclar) == 45
    assert len(ad.performans_ozeti(sonuclar)) == 15


# ------------------------------------------------------ bulanık yardımcılar
def test_uyelik_egrileri_bulaniklastir_ile_ayni():
    xs, egriler = ad.uyelik_egrileri("nabiz", nokta=11)
    for i, x in enumerate(xs):
        beklenen = bulaniklastir({"nabiz": x})["nabiz"]
        for kume, ys in egriler.items():
            assert ys[i] == beklenen[kume]
            assert 0.0 <= ys[i] <= 1.0


def test_bulanik_triyaj_eksik_girdileri_listeler(veri):
    hasta = {**copy.deepcopy(veri["hastalar"][0]), "ates": None}
    b = ad.bulanik_triyaj(hasta)
    assert b["eksik_girdiler"] == ["ates"]
    assert b["aciliyet_katsayisi"] == bulanik_triyaj_hesapla(hasta)["aciliyet_katsayisi"]


# ------------------------------------------------------------- tanılama
def test_sistem_tanilamasi_tum_modulleri_calistirir(veri):
    satirlar = ad.sistem_tanilamasi(veri)
    assert len(satirlar) == 13
    assert {s["uye"] for s in satirlar} == {f"Üye {n}" for n in range(1, 12)}
    assert all(s["durum"] in {"HAZIR", "UYARI", "EKSİK", "HATA"} for s in satirlar)
    assert not [s for s in satirlar if s["durum"] == "HATA"], satirlar
    assert all(s["sure_ms"] < inf for s in satirlar)


# ------------------------------------------- bulanık kapsam boşluğu (H009)
def test_h009_bulanik_kapsam_boslugu_ekip_fonksiyonunda_yeniden_uretilir(veri):
    """Üye 10 için tekrarlanabilir durum: tüm girdiler ölçülü, yine de hiçbir kural ateşlenmez.

    H009: ateş 37.9 (hafif_ates 0.875), nabız 84 (normal 0.64), büyük tansiyon 118
    (normal 0.85), ağrı 3 (hafif 0.5). K_BUL_15 ates.normal=0 olduğundan, K_BUL_12/14
    agri.orta=0 olduğundan sıfır güçte kalır → bulanik_triyaj_hesapla 0.0 / DUSUK döndürür.
    """
    h009 = next(h for h in veri["hastalar"] if h["hasta_id"] == "H009")
    assert all(h009[d] is not None for d in ("ates", "nabiz", "tansiyon_buyuk", "agri_seviyesi"))
    sonuc = bulanik_triyaj_hesapla(h009)
    assert sonuc["tetiklenen_kurallar"] == []
    assert sonuc["aciliyet_katsayisi"] == 0.0
    # Gerçekten stabil bir hasta 0 değil, gerçek bir düşük puan alır → 0.0 klinik bir puan değildir
    stabil = bulanik_triyaj_hesapla({"ates": 36.7, "nabiz": 75, "tansiyon_buyuk": 115, "agri_seviyesi": 1})
    assert stabil["tetiklenen_kurallar"] and stabil["aciliyet_katsayisi"] > 0


def test_h009_adaptor_puani_gecersiz_isaretler(veri):
    h009 = next(h for h in veri["hastalar"] if h["hasta_id"] == "H009")
    b = ad.bulanik_triyaj(h009)
    assert b["gecerli"] is False
    assert "kapsamıyor" in b["gecersiz_neden"]
    assert b["aciliyet_katsayisi"] == 0.0  # ekip çıktısı değiştirilmeden korunur
    tum_eksik = ad.bulanik_triyaj({"ates": None, "nabiz": None, "tansiyon_buyuk": None, "agri_seviyesi": None})
    assert tum_eksik["gecerli"] is False and "bilinmiyor" in tum_eksik["gecersiz_neden"]
    assert ad.bulanik_triyaj(veri["hastalar"][0])["gecerli"] is True


def test_h009_akista_sifir_puan_kaynak_oyununa_verilmez(veri):
    senaryo = sn.ornek_hasta_senaryosu(veri, "H009", "Büyük")
    sonuc = ia.acil_senaryo_calistir(senaryo, veri)
    adim = {a["ad"]: a for a in sonuc["adimlar"]}
    assert adim["Bulanık aciliyet"]["durum"] == ia.UYARI
    assert "HESAPLANAMADI" in adim["Bulanık aciliyet"]["ozet"]
    assert adim["Kaynak dağıtımı"]["durum"] == ia.ATLANDI
    assert "kaynak" not in sonuc  # Minimax/Alfa-Beta uydurma puanla çalıştırılmadı
    assert adim["Rota arama"]["durum"] == ia.TAMAM  # kural kararı geçerli olduğundan rota yine hesaplanır
    assert not sonuc["basarili"]
    assert "HESAPLANAMADI" in sonuc["aciklama"]
    assert "Aciliyet katsayısı : 0.00" not in sonuc["aciklama"]


def test_gecerli_puanli_hastalar_etkilenmez(veri):
    for hid in ("H001", "H002", "H003", "H004", "H005", "H006", "H007", "H008", "H010"):
        sonuc = ia.acil_senaryo_calistir(sn.ornek_hasta_senaryosu(veri, hid, "Büyük"), veri, 4)
        assert sonuc["bulanik"]["gecerli"], hid
        assert "kaynak" in sonuc, hid
