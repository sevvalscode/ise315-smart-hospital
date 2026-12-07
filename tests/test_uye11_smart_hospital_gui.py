"""Üye 11 — tek pencereli üniversite demo panelinin testleri.

Panelde görünen her değer, ilgili ekip fonksiyonunun doğrudan çağrısıyla
karşılaştırılır. Pencere gizli açılır; arka plan işleri bitene kadar olay
döngüsü elle pompalanır.
"""

import time
import tkinter as tk

import pytest

from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.modul2_arama.bilgili_arama import a_yildiz, greedy_best_first, manhattan
from src.modul2_arama.bilgisiz_arama import bfs, dfs, ucs
from src.modul3_rekabetci.alfa_beta import alfa_beta_karar
from src.modul3_rekabetci.minimax import minimax_karar
from src.modul3_rekabetci.oyun_durumu import acil_vaka_olustur, baslangic_durumu
from src.modul4_kural.aciklama import karar_aciklamasi
from src.modul4_kural.cikarim_motoru import _duzlestir, ileri_zincirleme
from src.modul5_bulanik.durulastirma import bulanik_triyaj_hesapla


def bekle(p, en_az=0.05, zaman_asimi=60.0):
    baslangic = time.time()
    while True:
        p.update()
        p.isci.bosalt()
        if time.time() - baslangic >= en_az and not p.isci.mesgul:
            p.update()
            return
        if time.time() - baslangic > zaman_asimi:
            raise TimeoutError("arka plan işi bitmedi")
        time.sleep(0.01)


def tk_ile_olustur(fabrika, deneme: int = 5):
    """Tk penceresini oluşturur; Tcl'in kendi kütüphane dosyalarını okuyamadığı geçici
    hatada (aynı pytest sürecinde önceki Tk yok edildikten sonra Windows'ta görülen
    "couldn't read file .../init.tcl: No error") kısa bekleyip yeniden dener.
    Diğer TclError'lar ve son denemedeki hata olduğu gibi yükseltilir (test atlanmaz)."""
    for i in range(deneme):
        try:
            return fabrika()
        except tk.TclError as hata:
            gecici = any(s in str(hata) for s in ("init.tcl", "tk.tcl", "tcl_findLibrary", "auto.tcl"))
            if not gecici or i == deneme - 1:
                raise
            time.sleep(0.3 * (i + 1))


@pytest.fixture(scope="module")
def panel():
    from src.arayuz.smart_hospital_gui.panel import UniversitePaneli

    p = tk_ile_olustur(lambda: UniversitePaneli(ad.veri_yukle(), gizli=True))
    try:
        bekle(p, 0.2)
        yield p
    finally:
        p.kapat()


def _demoya_don(p):
    p.senaryo_secimi.set(next(iter(p.senaryolar)))
    p.senaryo_yukle()


def _tablo(t):
    return [t.agac.item(i, "values") for i in t.agac.get_children()]


def test_panel_acilir_ve_alti_bolum_var(panel):
    assert panel.title().startswith("Akıllı Hastane")
    assert len(panel.senaryolar) == 1 + len(panel.veri["hastalar"])
    for parca in ("senaryo_secimi", "rastgele_dugmesi", "calistir_dugmesi", "toplu_dugmesi",  # A
                  "form", "kaynak_girdisi", "harita_secimi",  # B
                  "ozet", "kural_tablosu", "aciklama_kutusu", "oyun_tablosu",  # C
                  "arama_tablosu",  # D
                  "tuval", "karsilastirma_grafigi", "bulanik_grafigi",  # E
                  "gunluk_kutusu"):  # F
        assert hasattr(panel, parca), parca
    # B: istenen tüm hasta alanları düzenlenebilir
    for alan in ("yas", "ates", "nabiz", "tansiyon_buyuk", "tansiyon_kucuk", "agri_seviyesi", "gogus_agrisi", "konum"):
        assert alan in panel.form.alanlar


def test_demo_senaryosu_gercek_modul_ciktilarini_gosterir(panel):
    _demoya_don(panel)
    assert panel.calistir() is True
    bekle(panel, 0.2)
    s = panel.sonuc
    assert s["basarili"]
    senaryo, hasta, veri = s["senaryo"], s["senaryo"]["hasta"], panel.veri

    # Modül 4 — kural tablosu = ileri_zincirleme; açıklama = karar_aciklamasi
    k = ileri_zincirleme(_duzlestir(hasta), veri["kurallar"])
    assert [r[1] for r in _tablo(panel.kural_tablosu)] == k["ateslenen_kurallar"]
    secili = [panel.kural_tablosu.agac.item(i, "values")[1] for i in panel.kural_tablosu.agac.get_children()
              if "vurgu" in panel.kural_tablosu.agac.item(i, "tags")]
    assert secili == [k["secilen_kural_id"]]
    assert panel.aciklama_kutusu.get("1.0", "end-1c") == karar_aciklamasi(k, veri["kurallar"])
    assert k["on_tani"] in panel.ozet["kural"].cget("text")

    # Modül 5 — bulanık puan = bulanik_triyaj_hesapla
    b = bulanik_triyaj_hesapla(hasta)
    assert panel.ozet["bulanik"].cget("text").startswith(f"{b['aciliyet_katsayisi']:.2f} / 100")

    # Modül 3 — tablo = minimax_karar / alfa_beta_karar (aynı girdiler)
    acil = acil_vaka_olustur(hasta["hasta_id"], b["aciliyet_katsayisi"], hasta["kaynak_ihtiyaci"], k["onerilen_birim"])
    durum = baslangic_durumu(senaryo["kaynaklar"], acil, senaryo["planli_vakalar"])
    mm, ab = minimax_karar(durum, 6), alfa_beta_karar(durum, 6)
    (mm_satir, ab_satir) = _tablo(panel.oyun_tablosu)
    assert mm_satir[1:4] == (mm["secilen_hamle"], f"{mm['minimax_skoru']:.2f}", str(mm["genisletilen_dugum"]))
    assert ab_satir[1:4] == (ab["secilen_hamle"], f"{ab['minimax_skoru']:.2f}", str(ab["genisletilen_dugum"]))
    assert f"{mm['genisletilen_dugum'] - ab['genisletilen_dugum']} düğümü budadı" in panel.budama_etiketi.cget("text")

    # Modül 2 — arama tablosu = beş algoritmanın doğrudan çağrısı
    graf = ad.graf_olustur(veri["haritalar"][senaryo["harita_adi"]])
    hedef = veri["haritalar"][senaryo["harita_adi"]]["birim_dugumleri"][k["onerilen_birim"]]
    dogrudan = [bfs(graf, hasta["konum"], hedef), dfs(graf, hasta["konum"], hedef), ucs(graf, hasta["konum"], hedef),
                greedy_best_first(graf, hasta["konum"], hedef, manhattan), a_yildiz(graf, hasta["konum"], hedef, manhattan)]
    satirlar = _tablo(panel.arama_tablosu)
    assert [r[0] for r in satirlar] == [d["algoritma"] for d in dogrudan]
    for r, d in zip(satirlar, dogrudan):
        assert r[1] == str(d["maliyet"]) and r[2] == str(d["genisletilen_dugum"])
        assert r[4] == " → ".join(d["yol"])
        assert float(r[3]) >= 0

    # E — haritadaki yol = A* yolu; grafikler çizildi
    assert panel.tuval.yol == dogrudan[4]["yol"]
    assert panel.tuval.baslangic == hasta["konum"] and panel.tuval.hedef == hedef
    if panel.karsilastirma_grafigi.figur is not None:
        assert panel.karsilastirma_grafigi.figur.axes
        assert panel.bulanik_grafigi.figur.axes

    # F — günlük: başlangıç, her modül, sonuç; hata yok
    gunluk = panel.gunluk_metni()
    for parca in ("Senaryo başladı", "Modül 4 · Kural çıkarımı: BAŞARILI", "Modül 5 · Bulanık triyaj: BAŞARILI",
                  "Modül 3 · Minimax / Alfa-Beta: BAŞARILI", "Modül 2 · Rota arama: BAŞARILI", "Senaryo tamamlandı"):
        assert parca in gunluk, parca
    assert panel.canlandir_dugmesi.instate(["!disabled"])


def test_arama_satiri_secilince_harita_o_yolu_gosterir(panel):
    _demoya_don(panel)
    panel.calistir()
    bekle(panel)
    dfs_yol = next(s for s in panel.sonuc["rota"]["sonuclar"] if s["algoritma"] == "DFS")["yol"]
    panel.arama_tablosu.agac.selection_set("DFS")
    panel.update()
    assert panel.tuval.yol == dfs_yol
    assert "DFS" in panel.gosterilen_yol_etiketi.cget("text")
    panel.canlandir_dugmesi.invoke()
    panel.update()
    panel.tuval.animasyonu_durdur()


def test_hasta_verisi_degisince_sonuc_degisir(panel):
    _demoya_don(panel)
    panel.calistir()
    bekle(panel)
    once = (panel.sonuc["kural"]["on_tani"], panel.sonuc["bulanik"]["aciliyet_katsayisi"])
    for alan, deger in (("gogus_agrisi", "Hayır"), ("nabiz", "78"), ("ates", "36.7"), ("tansiyon_buyuk", "120"),
                        ("tansiyon_kucuk", "80"), ("agri_seviyesi", "1"), ("tahlil.troponin_yuksek", "Hayır")):
        panel.form.alanlar[alan][0].set(deger)
    panel.calistir()
    bekle(panel)
    sonra = (panel.sonuc["kural"]["on_tani"], panel.sonuc["bulanik"]["aciliyet_katsayisi"])
    assert sonra != once
    assert sonra[1] < once[1]
    assert panel.sonuc["senaryo"]["senaryo_id"].endswith("-DUZENLENDI")
    assert panel.sonuc["bulanik"]["aciliyet_katsayisi"] == bulanik_triyaj_hesapla(panel.sonuc["senaryo"]["hasta"])[
        "aciliyet_katsayisi"]


def test_kaynak_degisince_minimax_karari_gercekten_yeniden_hesaplanir(panel):
    _demoya_don(panel)
    panel.kaynak_girdisi.degiskenler["bos_ameliyathane"].set("0")
    panel.calistir()
    bekle(panel)
    an = panel.sonuc["kaynak"]["analiz"]
    assert an["alfa_beta"]["secilen_hamle"] in (None, "BEKLE")
    assert not panel.sonuc["kaynak"]["acil_kaynak_aldi"]
    _demoya_don(panel)


def test_gecersiz_girdi_anlasilir_hata_ve_calismaz(panel):
    _demoya_don(panel)
    onceki = panel.sonuc
    panel.form.alanlar["ates"][0].set("otuz")
    panel.form.alanlar["nabiz"][0].set("12.5")
    assert panel.calistir() is False
    metin = panel.hata_etiketi.cget("text")
    assert "Ateş" in metin and "Nabız" in metin
    assert panel.hata_etiketi.winfo_manager() == "pack"
    assert panel.sonuc is onceki  # hesap çalışmadı
    assert "Girdi hatası" in panel.gunluk_metni()
    _demoya_don(panel)
    panel.kaynak_girdisi.degiskenler["hazir_cerrahi_ekip"].set("-1")
    assert panel.calistir() is False
    assert "negatif" in panel.hata_etiketi.cget("text")
    _demoya_don(panel)
    panel.form.alanlar["hasta_id"][0].set("P001")  # planlı vaka kimliğiyle çakışma
    assert panel.calistir() is False
    assert "çakışıyor" in panel.hata_etiketi.cget("text")
    _demoya_don(panel)
    assert panel.hata_etiketi.winfo_manager() == ""


def test_eksik_degerler_bilinmiyor_olarak_calisir_ve_uyari_verir(panel):
    _demoya_don(panel)
    for alan in ("ates", "nabiz", "tansiyon_buyuk", "tansiyon_kucuk", "agri_seviyesi", "yas", "tahlil.lokosit"):
        panel.form.alanlar[alan][0].set("")
    for alan in ("gogus_agrisi", "tahlil.troponin_yuksek"):
        panel.form.alanlar[alan][0].set("Bilinmiyor")
    assert panel.calistir() is True
    bekle(panel)
    assert not panel.sonuc["basarili"]
    assert "Bilinmeyen (null) değerler" in panel.gunluk_metni()
    assert "tamamlanamadı" in panel.gunluk_metni()
    assert "Hiçbir kural ateşlenmedi" in panel.ozet["kural"].cget("text")
    assert "hesaplanmadı" in panel.ozet["rota"].cget("text")
    assert panel.arama_tablosu.satir_sayisi() == 0
    _demoya_don(panel)


def test_rastgele_senaryo_uretilir_ve_calisir(panel):
    s = panel.rastgele_uret(33)
    assert panel.senaryo_secimi.get().startswith("Rastgele #")
    assert panel.form.alanlar["konum"][0].get() == s["hasta"]["konum"]
    panel.rastgele_dugmesi.invoke()  # rastgele tohum
    assert len([a for a in panel.senaryolar if a.startswith("Rastgele #")]) == 2
    panel.senaryo_secimi.set(next(a for a in panel.senaryolar if "tohum 33" in a))
    panel.senaryo_yukle()
    panel.calistir_dugmesi.invoke()
    bekle(panel)
    assert panel.sonuc["senaryo"]["senaryo_id"] == "RASTGELE-33"
    assert panel.sonuc["basarili"]


def test_harita_degisince_konum_ve_cizim_guncellenir(panel):
    _demoya_don(panel)
    panel.harita_secimi.set("Küçük")
    panel._harita_degisti()
    konum = panel.form.alanlar["konum"][0].get()
    assert konum in panel.veri["haritalar"]["Küçük"]["dugumler"]
    assert panel.tuval.harita is panel.veri["haritalar"]["Küçük"]
    panel.calistir()
    bekle(panel)
    assert panel.sonuc["senaryo"]["harita_adi"] == "Küçük"
    assert all(d in panel.veri["haritalar"]["Küçük"]["dugumler"] for d in panel.tuval.yol)
    _demoya_don(panel)


def test_tum_senaryolari_test_et(panel):
    panel.toplu_dugmesi.invoke()
    assert panel.isci.mesgul  # arka planda
    bekle(panel, 0.2, zaman_asimi=120)
    satirlar = panel.toplu_sonuc
    assert len(satirlar) == len(panel.senaryolar)
    assert all(h is None for _, _, h in satirlar)
    assert not any(a["durum"] == "HATA" for _, r, _ in satirlar for a in r["adimlar"])
    assert "Toplu test bitti" in panel.gunluk_metni()
    tamamlanan = sum(1 for _, r, _ in satirlar if r["basarili"])
    assert f"{tamamlanan}/{len(satirlar)}" in panel.durum_etiketi.cget("text")


def test_calisirken_arayuz_donmaz_ve_dugmeler_kilitlenir(panel, monkeypatch):
    from src.arayuz.smart_hospital_gui import is_akisi as ia

    gercek = ia.acil_senaryo_calistir

    def yavas(*args, **kwargs):  # her senaryo 60 ms sürsün: donma olsaydı olay döngüsü dururdu
        time.sleep(0.06)
        return gercek(*args, **kwargs)

    monkeypatch.setattr(ia, "acil_senaryo_calistir", yavas)
    _demoya_don(panel)
    panel._gunluk_temizle()
    baslangic = time.perf_counter()
    panel.toplu_dugmesi.invoke()
    assert time.perf_counter() - baslangic < 0.05  # çağrı hemen döner
    assert panel.calistir_dugmesi.instate(["disabled"])
    assert panel.calistir() is False  # ikinci iş kuyruğa alınmaz
    sayac, ara_gunluk = 0, set()
    while panel.isci.mesgul:
        panel.update()
        panel.isci.bosalt()
        sayac += 1
        ara_gunluk.add(panel.gunluk_metni().count("\n"))
        time.sleep(0.005)
    assert sayac > 20  # iş sürerken olay döngüsü defalarca döndü
    assert len(ara_gunluk) > 3  # günlük iş bitmeden adım adım güncellendi
    panel.update()
    assert panel.calistir_dugmesi.instate(["!disabled"])


def test_gunlugu_temizle(panel):
    panel.gunluk("deneme", "bilgi")
    panel._gunluk_temizle()
    assert panel.gunluk_metni() == ""


def test_h009_panelde_sifir_puan_gosterilmez(panel):
    etiket = next(a for a in panel.senaryolar if a.startswith("Örnek hasta H009"))
    panel.senaryo_secimi.set(etiket)
    panel.senaryo_yukle()
    panel.calistir()
    bekle(panel)
    metin = panel.ozet["bulanik"].cget("text")
    assert metin.startswith("HESAPLANAMADI")
    assert "0.00" not in metin and "DÜŞÜK" not in metin
    assert "hesaplanmadı" in panel.ozet["kaynak"].cget("text")
    assert panel.oyun_tablosu.satir_sayisi() == 0
    gunluk = panel.gunluk_metni()
    assert "Aciliyet HESAPLANAMADI" in gunluk and "ATLANDI" in gunluk
    assert "tamamlanamadı" in gunluk
    # rota yine de gerçek kural kararıyla hesaplanır ve haritada gösterilir
    assert panel.arama_tablosu.satir_sayisi() == 5
    assert panel.tuval.yol == panel.sonuc["rota"]["birincil"]["yol"]
    _demoya_don(panel)
