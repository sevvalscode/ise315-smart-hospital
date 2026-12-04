"""İleri zincirleme ile kural tabanlı çıkarım yapar.

Hasta olguları düzleştirilir (iç içe `tahlil` sözlüğü üst seviyeye açılır),
her kural koşulu olgulara karşı üç-değerli olarak değerlendirilir
(DOGRU / YANLIS / BILINMIYOR), kural sonucu AND/OR birleştirmesiyle
hesaplanır, çakışmada en yüksek öncelikli (en küçük `oncelik`) kural seçilir
ve ateşlenir. Ateşlenen kurallar bir sonraki turda çakışma kümesine alınmaz
(refraction) — küme boşaldığında döngü durur.

Üç-değerli mantık kuralları:
    - Koşul: olgu değeri None ise BILINMIYOR; aksi halde operatöre göre
      DOGRU/YANLIS. Olgu alanı hiç yoksa KeyError (kural tanım hatası).
    - AND: bir koşul YANLIS ise kural YANLIS; YANLIS yok ama BILINMIYOR
      varsa kural BILINMIYOR; hepsi DOGRU ise kural DOGRU.
    - OR: bir koşul DOGRU ise kural DOGRU; DOGRU yok ama BILINMIYOR
      varsa kural BILINMIYOR; hepsi YANLIS ise kural YANLIS.
    - Yalnız DOGRU sonuçlu kural ateşlenir.

Türetilmiş olgular: Döngüden önce tüm `sonuc_on_tani` değerleri olgulara
False olarak eklenir — türetilmiş bir olguya bakan kural ilk turda
KeyError atmasın. Hasta alanıyla isim çakışırsa ValueError.

Kural tabanı normalize edilir: `{"alan":"on_tani", "operator":"==", "deger":X}`
biçimindeki koşul, türetilmiş olgu adını doğrudan alana taşır:
`{"alan":X, "operator":"==", "deger":true}`. Böylece Üye 8'in "on_tani
üzerine yazma" biçimindeki yazımı korunur, ama motorumuzun "her ön tanı
ayrı boolean olgu" tasarımıyla uyumlu çalışır. `on_tani` alanında `==`
dışı operatör anlamsızdır → ValueError.

Çakışma çözümü (ateşleme sırası) ve ana karar seçimi:
    - Ateşleme: `(oncelik, -len(kosullar), kural_id)` küçük kazanır —
      Üye 8'in `bilgi_tabani.kural_sirasi` ile birebir uyumlu.
    - Ana karar: `(risk_seviyesi, -oncelik, len(kosullar))` büyük kazanır
      — önce risk, sonra öncelik, sonra özgüllük. Son ateşlenen kural
      genelde en düşük öncelikli olur; triyajda bu kuralı seçmek yanıltıcıdır.

Eksik kanıt izi `set[tuple[str, str]]` her döngü turunun başında sıfırlanır.
Döngü durduğunda (hiç DOGRU kural kalmadığında) izde kalanlar, güncel olgu
durumuyla hâlâ BILINMIYOR olan kurallardır — ayrı bir "ateşlenenleri
filtrele" adımına gerek yok, çünkü `ateslenen_id`'daki kurallar her turda
`continue` ile atlanır.
"""

from enum import Enum


class Degerlendirme(Enum):
    DOGRU = "dogru"
    YANLIS = "yanlis"
    BILINMIYOR = "bilinmiyor"


_OPERATORLER = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
}

_IC_SOZLUK_ALANLARI = ("tahlil",)
_GECERLI_BIRLESTIRMELER = ("AND", "OR")
_RISK_SIRASI = {"YUKSEK": 3, "ORTA": 2, "DUSUK": 1}


def _duzlestir(hasta: dict) -> dict:
    """Hasta sözlüğünü tek seviyeye indirir.

    `tahlil` gibi iç sözlük alanları üst seviyeye açılır. İç sözlükteki bir
    anahtar üst seviyedeki bir anahtarla aynıysa ValueError fırlatır.
    """
    olgular = {k: v for k, v in hasta.items() if k not in _IC_SOZLUK_ALANLARI}
    for ic_alan in _IC_SOZLUK_ALANLARI:
        for ic_anahtar, ic_deger in hasta[ic_alan].items():
            if ic_anahtar in olgular:
                raise ValueError(
                    f"düzleştirme: '{ic_anahtar}' hem üst seviyede hem "
                    f"'{ic_alan}' içinde tanımlı; anahtar çakışması."
                )
            olgular[ic_anahtar] = ic_deger
    return olgular


def _kosul_degerlendir(kosul: dict, olgular: dict, kural_id: str) -> Degerlendirme:
    """Tek bir koşulu üç-değerli olarak değerlendirir.

    Olguda alan yoksa KeyError (kural tanım hatası). Olgu değeri None ise
    BILINMIYOR döner. Aksi halde operatörü uygular: DOGRU veya YANLIS.
    Bilinmeyen operatör için ValueError.
    """
    alan = kosul["alan"]
    if alan not in olgular:
        raise KeyError(
            f"kural {kural_id}: '{alan}' alanı hasta olgularında tanımlı değil."
        )
    olgu_degeri = olgular[alan]
    if olgu_degeri is None:
        return Degerlendirme.BILINMIYOR
    operator_metni = kosul["operator"]
    if operator_metni not in _OPERATORLER:
        raise ValueError(
            f"kural {kural_id}: '{operator_metni}' bilinmeyen operatör."
        )
    sonuc = _OPERATORLER[operator_metni](olgu_degeri, kosul["deger"])
    return Degerlendirme.DOGRU if sonuc else Degerlendirme.YANLIS


def _kural_degerlendir(
    kural: dict,
    olgular: dict,
    eksik_kanit_izi: set,
) -> Degerlendirme:
    """Bir kuralı AND/OR mantığıyla üç-değerli değerlendirir.

    Tüm koşullar kısa devresiz değerlendirilir ki iz tam olsun. Kural
    sonucu BILINMIYOR olduğunda bilinmeyen koşulların `(kural_id, alan)`
    çiftleri `eksik_kanit_izi` kümesine eklenir; kuralı tek başına baskın
    yapan bir koşul varsa bilinmeyenler sonucu etkilemezdi, ize girmez.

    Birleştirme değeri AND/OR değilse ValueError.
    """
    kural_id = kural["kural_id"]
    birlestirme = kural["kosul_birlestirme"]
    if birlestirme not in _GECERLI_BIRLESTIRMELER:
        raise ValueError(
            f"kural {kural_id}: 'kosul_birlestirme' değeri '{birlestirme}' "
            "geçersiz; AND veya OR olmalıdır."
        )

    sonuclar = [
        (_kosul_degerlendir(kosul, olgular, kural_id), kosul["alan"])
        for kosul in kural["kosullar"]
    ]

    if birlestirme == "AND":
        baskin, varsayilan = Degerlendirme.YANLIS, Degerlendirme.DOGRU
    else:
        baskin, varsayilan = Degerlendirme.DOGRU, Degerlendirme.YANLIS

    if any(s is baskin for s, _ in sonuclar):
        return baskin
    if any(s is Degerlendirme.BILINMIYOR for s, _ in sonuclar):
        for s, alan in sonuclar:
            if s is Degerlendirme.BILINMIYOR:
                eksik_kanit_izi.add((kural_id, alan))
        return Degerlendirme.BILINMIYOR
    return varsayilan


def _kurallari_normalize_et(kurallar: list) -> list:
    """`on_tani` alanı kullanan koşulları türetilmiş olgu adına çevirir.

    `{"alan":"on_tani", "operator":"==", "deger":X}` → `{"alan":X,
    "operator":"==", "deger":true}`. Diğer koşullara dokunmaz, orijinal
    listeyi değiştirmez (yeni liste döndürür). `on_tani` alanında `==`
    dışı operatör için ValueError.
    """
    normalize = []
    for kural in kurallar:
        yeni_kosullar = []
        for kosul in kural["kosullar"]:
            if kosul["alan"] == "on_tani":
                if kosul["operator"] != "==":
                    raise ValueError(
                        f"kural {kural['kural_id']}: 'on_tani' alanında "
                        f"'{kosul['operator']}' operatörü desteklenmiyor; "
                        "yalnız '==' kullanılabilir."
                    )
                yeni_kosullar.append(
                    {"alan": kosul["deger"], "operator": "==", "deger": True}
                )
            else:
                yeni_kosullar.append(kosul)
        normalize.append({**kural, "kosullar": yeni_kosullar})
    return normalize


def _olgulari_genislet(olgular: dict, kurallar: list) -> dict:
    """Türetilmiş olgu alanlarını False ile doldurarak olguların kopyasını döndürür.

    Her kuralın `sonuc_on_tani` değeri, henüz ateşlenmemiş türetilmiş bir
    olgudur; başka bir kural bu alana bakıyorsa ilk turda KeyError oluşmasın
    diye önceden False atanır. Türetilmiş alan adı mevcut bir hasta
    olgusuyla çakışırsa ValueError.
    """
    genis = dict(olgular)
    for kural in kurallar:
        turetilmis = kural["sonuc_on_tani"]
        if turetilmis in olgular:
            raise ValueError(
                f"kural {kural['kural_id']}: türetilmiş olgu adı "
                f"'{turetilmis}' hasta olgusuyla çakışıyor."
            )
        genis[turetilmis] = False
    return genis


def _ana_karari_sec(ateslenen_kurallar: list) -> dict | None:
    """Ateşlenenler içinden en yüksek riskli (eşitlikte en küçük oncelikli) kuralı döndürür.

    Liste boşsa None.
    """
    if not ateslenen_kurallar:
        return None
    return max(
        ateslenen_kurallar,
        key=lambda k: (
            _RISK_SIRASI.get(k["risk_seviyesi"], 0),
            -k["oncelik"],
            len(k["kosullar"]),
        ),
    )


def ileri_zincirleme(olgular: dict, kurallar: list) -> dict:
    """Olgulardan yeni sonuçlar üretip ana kararı ve açıklama verilerini döndürür.

    Girdi `olgular` düz bir olgu sözlüğü olmalıdır (gerekirse önce `_duzlestir`).
    Döngü her turda henüz ateşlenmemiş kuralları değerlendirir, DOGRU
    sonuçluları arasından en küçük `oncelik` değerlini seçer, ateşler ve
    türetilmiş olguyu True yapar. Çakışma kümesi boşalınca döngü durur.

    Döndürülen sözlük:
        - "on_tani", "risk_seviyesi", "onerilen_birim": ana karar (hiç
          kural ateşlenmemişse hepsi None).
        - "secilen_kural_id": ana karar olarak seçilen kuralın ID'si.
        - "ateslenen_kurallar": ateşlenme sırasına göre kural_id listesi.
        - "eksik_kanit": `{"kural_id", "alan"}` sözlüklerinden sıralı liste —
          döngünün son turunda hâlâ BILINMIYOR olan kuralların bilinmeyen
          alanları.
        - "son_olgular": döngü bittiğindeki genişletilmiş olgu sözlüğü
          (hasta alanları + ateşlenen kuralların türettiği True olgular).
          Açıklama modülü koşul değerlerini buradan okur.
    """
    kurallar = _kurallari_normalize_et(kurallar)
    olgular_genis = _olgulari_genislet(olgular, kurallar)
    ateslenen_id = set()
    ateslenen_kurallar = []

    while True:
        eksik_kanit_izi = set()
        adaylar = []
        for kural in kurallar:
            if kural["kural_id"] in ateslenen_id:
                continue
            sonuc = _kural_degerlendir(kural, olgular_genis, eksik_kanit_izi)
            if sonuc is Degerlendirme.DOGRU:
                adaylar.append(kural)
        if not adaylar:
            break
        secilen = min(
            adaylar,
            key=lambda k: (k["oncelik"], -len(k["kosullar"]), k["kural_id"]),
        )
        ateslenen_id.add(secilen["kural_id"])
        ateslenen_kurallar.append(secilen)
        olgular_genis[secilen["sonuc_on_tani"]] = True

    karar = _ana_karari_sec(ateslenen_kurallar)
    eksik_kanit = [
        {"kural_id": kid, "alan": alan} for kid, alan in sorted(eksik_kanit_izi)
    ]

    return {
        "on_tani": karar["sonuc_on_tani"] if karar else None,
        "risk_seviyesi": karar["risk_seviyesi"] if karar else None,
        "onerilen_birim": karar["onerilen_birim"] if karar else None,
        "secilen_kural_id": karar["kural_id"] if karar else None,
        "ateslenen_kurallar": [k["kural_id"] for k in ateslenen_kurallar],
        "eksik_kanit": eksik_kanit,
        "son_olgular": olgular_genis,
    }
