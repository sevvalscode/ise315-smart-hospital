"""Üye 11 — Tkinter masaüstü arayüzünün gezinti, düğme ve iş akışı testleri.

Pencere gizli açılır; arka plan işleri bitene kadar Tk olay döngüsü elle
pompalanır.
"""

import re
import time

import pytest

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu import senaryo as sn


def bekle(app, en_az: float = 0.05, zaman_asimi: float = 60.0):
    """Arka plan işleri ve kuyruk boşalana kadar olay döngüsünü çalıştırır."""
    baslangic = time.time()
    while True:
        app.update()
        app.isci.bosalt()
        if time.time() - baslangic >= en_az and not app.isci.mesgul:
            app.update()
            return
        if time.time() - baslangic > zaman_asimi:
            raise TimeoutError("Arka plan işi zaman aşımına uğradı")
        time.sleep(0.01)


@pytest.fixture(scope="module")
def app():
    from src.arayuz.masaustu.uygulama import Uygulama

    uygulama = Uygulama(ad.veri_yukle(), gizli=True)
    try:
        bekle(uygulama, 0.2)
        yield uygulama
    finally:
        uygulama.kapat()


SAYFALAR = ["pano", "hasta", "harita", "performans", "peas", "kural", "bulanik", "oyun", "simulasyon", "durum"]


def test_on_bolum_ve_kenar_cubugu(app):
    assert list(app.nav_dugmeleri) == SAYFALAR
    for anahtar in SAYFALAR:
        app.nav_dugmeleri[anahtar].invoke()
        bekle(app)
        assert app.aktif_sayfa == anahtar
        sayfa = app.sayfalar[anahtar]
        assert sayfa.winfo_manager() == "pack"
        assert sayfa.baslik
    assert set(app.sayfalar) == set(SAYFALAR)
    app.git("pano")


def test_pano_hizli_dugmeleri_gezinir(app):
    pano = app.git("pano")
    for anahtar, dugme in pano.hizli_dugmeler.items():
        dugme.invoke()
        assert app.aktif_sayfa == anahtar
    bekle(app)


def test_pano_tanilama_tablosu_dolar(app):
    pano = app.git("pano")
    bekle(app)
    assert pano.modul_tablosu.satir_sayisi() == 13
    assert app.son_tanilama and len(app.son_tanilama) == 13


def test_demo_senaryosu_panodan_uctan_uca(app):
    pano = app.git("pano")
    pano.demo_dugmesi.invoke()
    assert app.aktif_sayfa == "simulasyon"
    bekle(app, 0.3)
    sim = app.sayfalar["simulasyon"]
    sonuc = sim.sonuc
    assert sonuc is not None and sonuc["basarili"]
    assert app.son_simulasyon is sonuc
    assert all(d != "BEKLIYOR" for d in sim.adimlar.durumlar)
    assert sim.m_rota.deger.cget("text") == f"{sonuc['rota']['birincil']['maliyet']} dk"
    assert sim.m_kaynak.deger.cget("text") == "Ayrıldı"
    assert sim.tuval.yol == sonuc["rota"]["birincil"]["yol"]
    assert sonuc["kural"]["on_tani"] in sim.rapor.icerik()
    assert sim.adim_tablosu.satir_sayisi() == 7
    # Pano son sonucu gösterir
    assert sonuc["senaryo"]["senaryo_id"] in pano.son_sonuc.cget("text")
    assert sim.canlandir_dugmesi.instate(["!disabled"])
    sim.canlandir_dugmesi.invoke()
    sim.tuval.animasyonu_durdur()


def test_rastgele_simulasyon_tohumla(app):
    sim = app.git("simulasyon")
    sim.kaynak.set("rastgele")
    sim.tohum.set("11")
    sim.baslat_dugmesi.invoke()
    bekle(app, 0.2)
    assert app.aktif_senaryo["senaryo_id"] == "RASTGELE-11"
    assert sim.sonuc["senaryo"]["senaryo_id"] == "RASTGELE-11"
    assert not any(a["durum"] == "HATA" for a in sim.sonuc["adimlar"])


def test_simulasyon_gecersiz_derinlik(app):
    sim = app.git("simulasyon")
    sim.derinlik.set("abc")
    sim.baslat_dugmesi.invoke()
    assert sim.bant.tur == "hata"
    sim.derinlik.set("6")


def test_hasta_sec_aktif_yap_ve_simule_et(app):
    sayfa = app.git("hasta")
    sayfa.hasta_tablosu.agac.selection_set("H003")
    sayfa.yukle_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()
    assert app.aktif_senaryo["hasta"]["hasta_id"] == "H003"
    sayfa.simule_dugmesi.invoke()
    bekle(app, 0.2)
    sonuc = app.sayfalar["simulasyon"].sonuc
    assert sonuc["senaryo"]["hasta"]["hasta_id"] == "H003"
    assert sonuc["kural"]["onerilen_birim"] == "YOGUN_BAKIM"
    assert sonuc["rota"]["hedef"] == "YOGUN_BAKIM_B3"


def test_hasta_formu_gecersiz_deger_hata_gosterir(app):
    sayfa = app.git("hasta")
    sayfa.demo_dugmesi.invoke()
    onceki = app.aktif_senaryo["senaryo_id"]
    sayfa.form.alanlar["ates"][0].set("otuz dokuz")
    sayfa.aktif_dugmesi.invoke()
    assert sayfa.bant.tur == "hata"
    assert "Ateş" in sayfa.bant.cget("text")
    assert app.aktif_senaryo["senaryo_id"] == onceki
    sayfa.form.alanlar["yas"][0].set("62.5")
    assert sayfa.dogrula() is None
    sayfa.demo_dugmesi.invoke()


def test_hasta_formu_bos_alanlar_bilinmiyor_olur(app):
    sayfa = app.git("hasta")
    sayfa.demo_dugmesi.invoke()
    sayfa.form.alanlar["tahlil.troponin_yuksek"][0].set("Bilinmiyor")
    sayfa.form.alanlar["nabiz"][0].set("")
    sayfa.aktif_dugmesi.invoke()
    hasta = app.aktif_senaryo["hasta"]
    assert hasta["nabiz"] is None and hasta["tahlil"]["troponin_yuksek"] is None
    assert app.aktif_senaryo["tur"] == "manuel"
    assert sayfa.bant.tur == "uyari"
    sayfa.demo_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()
    assert app.aktif_senaryo["hasta"] == next(h for h in app.veri["hastalar"] if h["hasta_id"] == "H001")


def test_rastgele_senaryo_uretici_dugmesi(app):
    sayfa = app.git("hasta")
    sayfa.tohum.set("99")
    sayfa.uret_dugmesi.invoke()
    birinci = sayfa.json_kutusu.icerik()
    sayfa.uret_dugmesi.invoke()
    assert sayfa.json_kutusu.icerik().split('"olusturma"')[0] == birinci.split('"olusturma"')[0]
    sayfa.tohum.set("x")
    sayfa.uret_dugmesi.invoke()
    assert sayfa.bant.tur == "hata"
    sayfa.tohum.set("33")
    sayfa.demo_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()


def test_harita_tiklama_ve_rota(app):
    sayfa = app.git("harita")
    sayfa.harita_adi.set("Büyük")
    sayfa.harita_degisti()
    sayfa._tiklandi("KAYIT_A1", "sol")
    sayfa._tiklandi("POLIKLINIK_C3", "sag")
    sayfa.bul_dugmesi.invoke()
    bekle(app)
    assert sayfa.tablo.satir_sayisi() == 5
    a_yildiz = next(s for s in sayfa.sonuclar if s["algoritma"] == "A*")
    assert sayfa.tuval.yol == a_yildiz["yol"]
    assert a_yildiz["yol"][0] == "KAYIT_A1" and a_yildiz["yol"][-1] == "POLIKLINIK_C3"
    sayfa.tablo.agac.selection_set("DFS")
    app.update()
    assert sayfa.tuval.yol == next(s for s in sayfa.sonuclar if s["algoritma"] == "DFS")["yol"]
    assert sayfa.canlandir_dugmesi.instate(["!disabled"])
    sayfa.canlandir_dugmesi.invoke()
    sayfa.tuval.animasyonu_durdur()
    sayfa.hasta_dugmesi.invoke()
    bekle(app)
    assert sayfa.baslangic.get() == app.aktif_senaryo["hasta"]["konum"]


def test_harita_tek_algoritma_ve_robot_modu(app):
    sayfa = app.git("harita")
    sayfa.harita_adi.set("Orta")
    sayfa.harita_degisti()
    sayfa.baslangic.set("ACIL_GIRIS")
    sayfa.hedef.set("YOGUN_BAKIM_B3")
    sayfa.algoritma.set("UCS")
    sayfa.robot.set(False)
    sayfa.robot_kutusu.invoke()  # onay kutusu: değeri True yapar ve haritayı günceller
    assert sayfa.robot.get() is True
    sayfa.bul_dugmesi.invoke()
    bekle(app)
    assert [s["algoritma"] for s in sayfa.sonuclar] == ["UCS"]
    assert sayfa.sonuclar[0]["yol"] == []
    assert sayfa.bant.tur == "uyari"
    assert sayfa.tuval.kapali_kenarlar
    sayfa.robot.set(False)
    sayfa._robot_degisti()
    sayfa.bul_dugmesi.invoke()
    bekle(app)
    assert sayfa.sonuclar[0]["yol"][-1] == "YOGUN_BAKIM_B3"
    sayfa.algoritma.set("Tümü (karşılaştır)")


def test_performans_sayfasi(app):
    sayfa = app.git("performans")
    bekle(app)
    sayfa.tekrar.set("2")
    sayfa.calistir_dugmesi.invoke()
    bekle(app)
    assert sayfa.ozet_tablosu.satir_sayisi() == 15
    assert sayfa.detay_tablosu.satir_sayisi() == 45
    assert all(s["tekrar"] == 2 for s in sayfa.sonuclar)
    sayfa.tekrar.set("0")
    sayfa.calistir_dugmesi.invoke()
    assert sayfa.bant.tur == "hata"


def test_peas_sayfasi(app):
    sayfa = app.git("peas")
    assert len(sayfa.ajan_kartlari) == 2
    assert sayfa.ortam_tablosu.satir_sayisi() == 5


def test_kural_sayfasi(app):
    sayfa = app.git("kural")
    sayfa.calistir_dugmesi.invoke()
    bekle(app)
    k = sayfa.sonuc
    assert sayfa.ateslenen_tablosu.satir_sayisi() == len(k["ateslenen_kurallar"])
    assert sayfa.taban_tablosu.satir_sayisi() == len(app.veri["kurallar"])
    assert sayfa.m_tani.deger.cget("text") == k["on_tani"]
    assert sayfa.aciklama.icerik() == k["aciklama"]
    assert sayfa.eksik_tablosu.satir_sayisi() == len(k["eksik_kanit"])
    sayfa.duzenle_dugmesi.invoke()
    assert app.aktif_sayfa == "hasta"


def test_bulanik_sayfasi(app):
    sayfa = app.git("bulanik")
    sayfa.calistir_dugmesi.invoke()
    bekle(app)
    b = sayfa.sonuc
    assert sayfa.m_aciliyet.deger.cget("text") == f"{b['aciliyet_katsayisi']:.2f}"
    assert sayfa.kural_tablosu.satir_sayisi() == len(b["tetiklenen_kurallar"])
    assert sayfa.uyelik_tablosu.satir_sayisi() == 4
    assert sayfa.taban_tablosu.satir_sayisi() == 15


def test_oyun_sayfasi(app):
    sayfa = app.git("oyun")
    sayfa.aktiften_dugmesi.invoke()
    bekle(app, 0.2)
    assert sayfa.vaka_id.get() == app.aktif_senaryo["hasta"]["hasta_id"]
    assert len(sayfa.seri) == 8
    assert sayfa.sonuc["uyum"]
    # Daha fazla kaynak: ağaç büyür, Alfa-Beta yine aynı kararı verir
    sayfa.kaynak_girdisi.degiskenler["bos_ameliyathane"].set("2")
    sayfa.derinlik.set("8")
    sayfa.hesapla_dugmesi.invoke()
    bekle(app, 0.2)
    an = sayfa.sonuc["analiz"]
    assert an["minimax"]["secilen_hamle"] == an["alfa_beta"]["secilen_hamle"]
    assert an["budanan_dugum"] > 0
    assert sayfa.akis_tablosu.satir_sayisi() == len(sayfa.sonuc["oyun"]["adimlar"])
    sayfa.aciliyet.set("150")
    sayfa.hesapla_dugmesi.invoke()
    assert sayfa.bant.tur == "hata"
    sayfa.aktif_hastadan()
    bekle(app, 0.2)


def test_durum_sayfasi_tanilama_ve_testler(app):
    sayfa = app.git("durum")
    sayfa.tani_dugmesi.invoke()
    bekle(app)
    assert sayfa.tani_tablosu.satir_sayisi() == 13
    assert "main.senaryo_calistir" in sayfa.eksik_metni.icerik() or "Eksik işlev bulunmadı" in sayfa.eksik_metni.icerik()
    sayfa.son_test = None
    sayfa.testler("tests/test_ortak.py")  # tüm paketi özyinelemeli çalıştırmamak için tek dosya
    # pytest paylaşılan hesap işçisini kullanmaz: işçi bu sırada boş kalmalı
    assert not app.isci.mesgul and app.alt_surecler
    baslangic = time.time()
    while sayfa.son_test is None and time.time() - baslangic < 120:
        app.update()
        app.isci.bosalt()
        time.sleep(0.02)
    assert not app.alt_surecler
    kod, cikti = sayfa.son_test
    assert kod == 0, cikti
    assert "passed" in cikti
    assert sayfa.test_bandi.tur == "basari"


def test_arka_plan_isi_arayuzu_dondurmaz(app):
    sonuc = {}
    baslangic = time.perf_counter()
    app.isci.calistir(lambda: time.sleep(0.4) or "bitti", basarili=lambda d: sonuc.setdefault("d", d))
    gecen = time.perf_counter() - baslangic
    assert gecen < 0.05  # çağrı hemen döner
    assert app.isci.mesgul
    sayac = 0
    while app.isci.mesgul:
        app.update()  # olay döngüsü bu sırada çalışmaya devam eder
        sayac += 1
        time.sleep(0.01)
    assert sayac > 5
    app.isci.bosalt()
    assert sonuc["d"] == "bitti"


def test_arka_plan_hatasi_arayuzde_raporlanir(app):
    yakalanan = {}

    def patla():
        raise ValueError("deneme hatası")

    app.isci.calistir(patla, hata=lambda h, iz: yakalanan.update(h=h, iz=iz))
    bekle(app)
    assert isinstance(yakalanan["h"], ValueError)
    assert "deneme hatası" in yakalanan["iz"]


def test_klavye_kisayollari(app):
    app.git("pano")
    for tus, anahtar in (("3", "harita"), ("0", "durum"), ("1", "pano")):
        komut = app.bind(f"<Control-Key-{tus}>")
        assert komut
        # Gizli pencerede klavye odağı yok: bağlı Tcl betiğini olay alanları 0 olarak doğrudan çalıştır
        app.tk.eval(re.sub(r"%\S", "0", komut))
        bekle(app)
        assert app.aktif_sayfa == anahtar


def test_harita_degisirse_eski_arama_sonucu_cizilmez(app):
    sayfa = app.git("harita")
    sayfa.harita_adi.set("Büyük")
    sayfa.harita_degisti()
    sayfa.baslangic.set("KAYIT_A1")
    sayfa.hedef.set("POLIKLINIK_C3")
    sayfa.algoritma.set("Tümü (karşılaştır)")
    sayfa.robot.set(False)
    sayfa.rota_bul()
    sayfa.harita_adi.set("Küçük")  # sonuç gelmeden harita değişir
    sayfa.harita_degisti()
    bekle(app)
    assert sayfa.bant.tur == "uyari"
    assert all(d in app.veri["haritalar"]["Küçük"]["dugumler"] for d in sayfa.tuval.yol)
    sayfa.tuval.ciz()  # yeniden çizim hata vermemeli
    sayfa.bul_dugmesi.invoke()
    bekle(app)
    assert sayfa.sonuclar and sayfa.bant.tur != "hata"


def test_her_elle_duzenleme_yeni_senaryo_kimligi_alir(app):
    sayfa = app.git("hasta")
    sayfa.demo_dugmesi.invoke()
    sayfa.form.alanlar["nabiz"][0].set("130")
    sayfa.aktif_dugmesi.invoke()
    birinci = app.aktif_senaryo["senaryo_id"]
    sayfa.form.alanlar["nabiz"][0].set("140")
    sayfa.aktif_dugmesi.invoke()
    ikinci = app.aktif_senaryo["senaryo_id"]
    assert birinci.startswith("MANUEL-H001") and ikinci.startswith("MANUEL-H001")
    assert birinci != ikinci
    sayfa.demo_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()


def test_kaydedilmemis_form_duzenlemesi_korunur(app):
    sayfa = app.git("hasta")
    sayfa.demo_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()
    assert not sayfa.kaydedilmemis_degisiklik_var()
    sayfa.form.alanlar["ates"][0].set("39.9")
    assert sayfa.kaydedilmemis_degisiklik_var()
    app.aktif_senaryo = sn.ornek_hasta_senaryosu(app.veri, "H003", "Büyük")  # başka sayfa değiştirir
    app.update()
    assert sayfa.form.alanlar["ates"][0].get() == "39.9"
    assert sayfa.bant.tur == "uyari"
    sayfa.demo_dugmesi.invoke()
    sayfa.aktif_dugmesi.invoke()
