"""Veri sözleşmesi: JSON yapılarının zorunlu anahtarlarını ve aralarındaki
tutarlılığı doğrular.

Bilinmeyen (ölçülemeyen) test ve ölçüm değerleri için `None` (`null`) kabul
edilir; bu değerler doğrulama hatası sayılmaz.
"""

HARITA_ZORUNLU_ANAHTARLARI = ("harita_adi", "maliyet_birimi", "dugumler", "kenarlar", "birim_dugumleri")
DUGUM_ZORUNLU_ANAHTARLARI = ("x", "y", "kat", "blok", "birim")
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
TAHLIL_ZORUNLU_ANAHTARLARI = ("troponin_yuksek", "lokosit")
KURAL_ZORUNLU_ANAHTARLARI = (
    "kural_id",
    "oncelik",
    "kosul_birlestirme",
    "kosullar",
    "sonuc_on_tani",
    "risk_seviyesi",
    "onerilen_birim",
)
KOSUL_ZORUNLU_ANAHTARLARI = ("alan", "operator", "deger")
KAYNAK_ZORUNLU_ANAHTARLARI = (
    "bos_yogun_bakim_yatagi",
    "bos_ameliyathane",
    "hazir_cerrahi_ekip",
)
PLANLI_VAKA_ZORUNLU_ANAHTARLARI = ("vaka_id", "oncelik_puani", "kaynak_ihtiyaci")
KAYNAK_IHTIYACI_ZORUNLU_ANAHTARLARI = ("yogun_bakim_yatagi", "ameliyathane", "cerrahi_ekip")

GECERLI_BIRLESTIRMELER = ("AND", "OR")
# Bilinmeyen değer `None` olarak kabul edilir; aksi halde sayısal olmalıdır.
SAYISAL_OLCUM_ALANLARI = ("yas", "ates", "nabiz", "tansiyon_buyuk", "tansiyon_kucuk", "agri_seviyesi")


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
        for koordinat in ("x", "y"):
            deger = dugum[koordinat]
            if not isinstance(deger, (int, float)) or isinstance(deger, bool):
                raise ValueError(f"düğüm {dugum_adi}: '{koordinat}' sayısal olmalıdır.")
        if not isinstance(dugum["kat"], int) or isinstance(dugum["kat"], bool) or dugum["kat"] < 0:
            raise ValueError(f"düğüm {dugum_adi}: 'kat' sıfır veya pozitif bir tam sayı olmalıdır.")
        for alan in ("blok", "birim"):
            if not isinstance(dugum[alan], str) or not dugum[alan].strip():
                raise ValueError(f"düğüm {dugum_adi}: '{alan}' boş olmayan bir metin olmalıdır.")

    kenarlar = veri["kenarlar"]
    if not isinstance(kenarlar, list):
        raise ValueError("harita: 'kenarlar' bir liste olmalıdır.")
    for sira, kenar in enumerate(kenarlar):
        _zorunlu_anahtarlari_kontrol_et(kenar, KENAR_ZORUNLU_ANAHTARLARI, f"kenar #{sira}")
        kaynak, hedef = kenar["kaynak"], kenar["hedef"]
        if kaynak not in dugumler or hedef not in dugumler:
            raise ValueError(f"kenar #{sira}: kaynak ve hedef haritada tanımlı düğümler olmalıdır.")
        maliyet = kenar["maliyet"]
        if not isinstance(maliyet, (int, float)) or isinstance(maliyet, bool) or maliyet <= 0:
            raise ValueError(f"kenar #{sira}: 'maliyet' pozitif bir sayı olmalıdır.")
        if not isinstance(kenar["yonlu"], bool):
            raise ValueError(f"kenar #{sira}: 'yonlu' boolean (true/false) olmalıdır.")
        # Katlar arası doğrudan bağlantı yalnızca asansör/merdiven geçişiyle kurulabilir.
        if dugumler[kaynak]["kat"] != dugumler[hedef]["kat"]:
            gecis_birimleri = {dugumler[kaynak]["birim"].casefold(), dugumler[hedef]["birim"].casefold()}
            if not gecis_birimleri.intersection({"asansör", "asansor", "merdiven"}):
                raise ValueError(
                    f"kenar #{sira}: farklı katlar arasındaki bağlantıda asansör veya merdiven düğümü bulunmalıdır."
                )

    birim_dugumleri = veri["birim_dugumleri"]
    if not isinstance(birim_dugumleri, dict):
        raise ValueError("harita: 'birim_dugumleri' bir sözlük olmalıdır.")
    for birim, dugum_adi in birim_dugumleri.items():
        if dugum_adi not in dugumler:
            raise ValueError(f"birim_dugumleri: '{birim}' için '{dugum_adi}' geçerli bir düğüm değil.")
    return True


def dogrula_hastalar(veri) -> bool:
    """Hasta listesinin zorunlu alanlarını doğrular; geçerliyse True döndürür."""
    if not isinstance(veri, list) or not veri:
        raise ValueError("hastalar: boş olmayan bir liste bekleniyordu.")
    for sira, hasta in enumerate(veri):
        _zorunlu_anahtarlari_kontrol_et(hasta, HASTA_ZORUNLU_ANAHTARLARI, f"hasta #{sira}")
        _zorunlu_anahtarlari_kontrol_et(hasta["tahlil"], TAHLIL_ZORUNLU_ANAHTARLARI, f"hasta {hasta['hasta_id']} tahlil")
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


def dogrula_planli_vakalar(veri) -> bool:
    """Planlı vaka listesinin zorunlu alanlarını doğrular; geçerliyse True döndürür."""
    if not isinstance(veri, list) or not veri:
        raise ValueError("planli_vakalar: boş olmayan bir liste bekleniyordu.")
    for sira, vaka in enumerate(veri):
        _zorunlu_anahtarlari_kontrol_et(vaka, PLANLI_VAKA_ZORUNLU_ANAHTARLARI, f"planlı vaka #{sira}")
        _zorunlu_anahtarlari_kontrol_et(
            vaka["kaynak_ihtiyaci"],
            KAYNAK_IHTIYACI_ZORUNLU_ANAHTARLARI,
            f"planlı vaka {vaka['vaka_id']} kaynak_ihtiyaci",
        )
    return True


def _olcum_degeri_gecerli_mi(deger, sayisal: bool) -> bool:
    """Bilinmeyen değer (None) her zaman geçerlidir; aksi halde tip kontrolü yapılır."""
    if deger is None:
        return True
    if sayisal:
        return isinstance(deger, (int, float)) and not isinstance(deger, bool)
    return isinstance(deger, bool)


def capraz_dogrula(harita: dict, hastalar: list, kurallar: list, kaynaklar: dict, planli_vakalar: list) -> None:
    """Beş veri dosyası arasındaki tutarlılıkları kontrol eder.

    Uyuşmazlık bulursa açıklayıcı bir ValueError yükseltir; aksi halde None döndürür.
    """
    dugumler = harita.get("dugumler", {})
    birim_dugumleri = harita.get("birim_dugumleri", {})

    # 1) Her hastanın konumu haritadaki bir düğüm olmalı.
    for hasta in hastalar:
        konum = hasta.get("konum")
        if konum not in dugumler:
            raise ValueError(
                f"hasta {hasta.get('hasta_id')}: konum '{konum}' harita düğümlerinde tanımlı değil."
            )

    # 2) Kural birleştirme türü AND/OR olmalı; önerilen birim haritada tanımlı olmalı.
    for kural in kurallar:
        birlestirme = kural.get("kosul_birlestirme")
        if birlestirme not in GECERLI_BIRLESTIRMELER:
            raise ValueError(
                f"kural {kural.get('kural_id')}: 'kosul_birlestirme' değeri "
                f"'{birlestirme}' geçersiz; AND veya OR olmalıdır."
            )
        onerilen = kural.get("onerilen_birim")
        if onerilen not in birim_dugumleri:
            raise ValueError(
                f"kural {kural.get('kural_id')}: 'onerilen_birim' değeri '{onerilen}' "
                f"harita 'birim_dugumleri' içinde tanımlı değil."
            )

    # 3) Ölçüm ve tahlil alanlarında bilinmeyen değerler None (null) olabilir;
    #    None dışındaki değerler beklenen tipte olmalıdır.
    for hasta in hastalar:
        hasta_id = hasta.get("hasta_id")
        for alan in SAYISAL_OLCUM_ALANLARI:
            if alan in hasta and not _olcum_degeri_gecerli_mi(hasta[alan], sayisal=True):
                raise ValueError(
                    f"hasta {hasta_id}: '{alan}' değeri {hasta[alan]!r} geçersiz; "
                    "bilinmeyen değerler için null (None) veya sayı beklenir."
                )
        if "gogus_agrisi" in hasta and not _olcum_degeri_gecerli_mi(hasta["gogus_agrisi"], sayisal=False):
            raise ValueError(
                f"hasta {hasta_id}: 'gogus_agrisi' değeri {hasta['gogus_agrisi']!r} geçersiz; "
                "bilinmeyen değerler için null (None) veya true/false beklenir."
            )
        tahlil = hasta.get("tahlil", {})
        if "troponin_yuksek" in tahlil and not _olcum_degeri_gecerli_mi(tahlil["troponin_yuksek"], sayisal=False):
            raise ValueError(
                f"hasta {hasta_id}: tahlil 'troponin_yuksek' değeri {tahlil['troponin_yuksek']!r} geçersiz; "
                "bilinmeyen değerler için null (None) veya true/false beklenir."
            )
        if "lokosit" in tahlil and not _olcum_degeri_gecerli_mi(tahlil["lokosit"], sayisal=True):
            raise ValueError(
                f"hasta {hasta_id}: tahlil 'lokosit' değeri {tahlil['lokosit']!r} geçersiz; "
                "bilinmeyen değerler için null (None) veya sayı beklenir."
            )
