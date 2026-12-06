"""Uçtan uca acil durum iş akışı (Üye 11 adaptörü).

Senaryo → Hasta olguları → Kural çıkarımı → Bulanık aciliyet →
Kaynak dağıtımı → Rota arama → Sonuç açıklaması

Not: Üye 1'in main.senaryo_calistir() fonksiyonu henüz boş olduğundan
üniversite paneli bu akışı ekip fonksiyonlarının gerçek sözleşmeleriyle
kendisi zincirler. Hiçbir adım sonuç uydurmaz: bir adım başarısız olursa
HATA, ön koşulu yoksa ATLANDI olarak işaretlenir.
"""

from __future__ import annotations

import time

from src.arayuz.smart_hospital_gui import adaptorler as ad

ADIMLAR = (
    "Senaryo",
    "Hasta olguları",
    "Kural çıkarımı",
    "Bulanık aciliyet",
    "Kaynak dağıtımı",
    "Rota arama",
    "Sonuç açıklaması",
)

TAMAM, HATA, ATLANDI, UYARI = "TAMAM", "HATA", "ATLANDI", "UYARI"
BIRINCIL_ALGORITMA = "A*"


def _adim(sonuc: dict, sira: int, ilerleme, fn):
    """Bir adımı çalıştırır, süresini ve durumunu kaydeder."""
    adi = ADIMLAR[sira]
    if ilerleme:
        ilerleme(sira, adi, "CALISIYOR")
    baslangic = time.perf_counter()
    try:
        durum, ozet = fn()
    except Exception as hata:
        durum, ozet = HATA, f"{type(hata).__name__}: {hata}"
    kayit = {"ad": adi, "durum": durum, "ozet": ozet, "sure_ms": (time.perf_counter() - baslangic) * 1000}
    sonuc["adimlar"].append(kayit)
    if ilerleme:
        ilerleme(sira, adi, durum)
    return durum


def _atla(sonuc: dict, sira: int, neden: str, ilerleme) -> None:
    sonuc["adimlar"].append({"ad": ADIMLAR[sira], "durum": ATLANDI, "ozet": neden, "sure_ms": 0.0})
    if ilerleme:
        ilerleme(sira, ADIMLAR[sira], ATLANDI)


def acil_senaryo_calistir(
    senaryo: dict,
    veri: dict,
    derinlik: int = 6,
    robot_modu: bool = False,
    ilerleme=None,
) -> dict:
    """Senaryoyu yedi adımda işletir ve tüm ara çıktıları döndürür.

    ilerleme(sira, adim_adi, durum): her adımın başında/sonunda çağrılır
    (arka plan iş parçacığından; arayüz bunu kuyrukla ana iş parçacığına taşır).
    """
    sonuc = {
        "senaryo": senaryo,
        "derinlik": derinlik,
        "robot_modu": robot_modu,
        "adimlar": [],
        "uyarilar": [],
    }
    hasta = senaryo.get("hasta") or {}

    # 1) Senaryo
    def s1():
        for anahtar in ("hasta", "harita_adi", "kaynaklar", "planli_vakalar"):
            if anahtar not in senaryo:
                raise ValueError(f"Senaryoda '{anahtar}' eksik.")
        if senaryo["harita_adi"] not in veri["haritalar"]:
            raise ValueError(f"Bilinmeyen harita: {senaryo['harita_adi']}")
        ad.dogrula_kaynaklar_ve_vakalar(senaryo["kaynaklar"], senaryo["planli_vakalar"])
        sonuc["harita"] = veri["haritalar"][senaryo["harita_adi"]]
        return TAMAM, f"{senaryo.get('senaryo_id', '—')} · {senaryo['harita_adi']} harita · hasta {hasta.get('hasta_id', '?')}"

    if _adim(sonuc, 0, ilerleme, s1) == HATA:
        for i in range(1, len(ADIMLAR)):
            _atla(sonuc, i, "Senaryo geçersiz.", ilerleme)
        return _bitir(sonuc)

    # 2) Hasta olguları
    def s2():
        uyarilar = ad.hasta_dogrula(hasta, sonuc["harita"], veri)
        sonuc["uyarilar"].extend(uyarilar)
        sonuc["olgular"] = ad._duzlestir(hasta)
        return (UYARI if uyarilar else TAMAM), (
            f"{len(sonuc['olgular'])} olgu; " + (f"{len(uyarilar)} uyarı" if uyarilar else "sözleşmeye uygun")
        )

    if _adim(sonuc, 1, ilerleme, s2) == HATA:
        for i in range(2, len(ADIMLAR)):
            _atla(sonuc, i, "Hasta verisi doğrulanamadı.", ilerleme)
        return _bitir(sonuc)

    # 3) Kural çıkarımı (Üye 8 + 9)
    def s3():
        k = ad.kural_cikarimi(hasta, veri["kurallar"])
        sonuc["kural"] = k
        if k["on_tani"] is None:
            return UYARI, "Hiç kural ateşlenmedi; ön tanı ve hedef birim belirlenemedi."
        return TAMAM, f"{k['on_tani']} · risk {k['risk_seviyesi']} · birim {k['onerilen_birim']}"

    kural_durumu = _adim(sonuc, 2, ilerleme, s3)

    # 4) Bulanık aciliyet (Üye 10)
    def s4():
        b = ad.bulanik_triyaj(hasta)
        sonuc["bulanik"] = b
        if not b["gecerli"]:
            return UYARI, f"Aciliyet HESAPLANAMADI: {b['gecersiz_neden']}."
        return TAMAM, f"Aciliyet {b['aciliyet_katsayisi']:.2f} / 100 · {b['risk_seviyesi']}"

    bulanik_durumu = _adim(sonuc, 3, ilerleme, s4)

    # 5) Kaynak dağıtımı (Üye 6 + 7)
    if kural_durumu == HATA or bulanik_durumu == HATA:
        _atla(sonuc, 4, "Kural veya bulanık adım hata verdi.", ilerleme)
    elif not sonuc["bulanik"]["gecerli"]:
        # Geçersiz (tanımsız) aciliyet Minimax'a uydurma bir puan olarak verilmez.
        _atla(sonuc, 4, "Bulanık aciliyet hesaplanamadığı için kaynak oyunu kurulmadı "
                        "(0.0 geçerli bir aciliyet puanı değildir).", ilerleme)
    else:
        def s5():
            acil = ad.acil_vaka(hasta, sonuc["bulanik"]["aciliyet_katsayisi"], sonuc["kural"]["onerilen_birim"])
            k = ad.kaynak_dagitimi(acil, senaryo["kaynaklar"], senaryo["planli_vakalar"], derinlik)
            sonuc["kaynak"] = k
            ab = k["analiz"]["alfa_beta"]
            if ab["secilen_hamle"] is None:
                return UYARI, "Boştaki kaynaklar hiçbir vakaya yetmiyor; oyun başlangıçta bitmiş (atama yok)."
            return (TAMAM if k["acil_kaynak_aldi"] else UYARI), (
                f"İlk hamle {ab['secilen_hamle']} · skor {ab['minimax_skoru']:.2f} · "
                f"budanan {k['analiz']['budanan_dugum']} düğüm"
            )

        _adim(sonuc, 4, ilerleme, s5)

    # 6) Rota arama (Üye 2–5)
    birim = sonuc.get("kural", {}).get("onerilen_birim")
    if birim is None:
        _atla(sonuc, 5, "Hedef birim yok (kural çıkarımı birim önermedi).", ilerleme)
    else:
        def s6():
            harita = sonuc["harita"]
            if birim not in harita["birim_dugumleri"]:
                raise ValueError(f"'{birim}' birimi {senaryo['harita_adi']} haritasında tanımlı değil.")
            hedef = harita["birim_dugumleri"][birim]
            graf = ad.graf_olustur(harita, robot_modu)
            sonuclar = ad.rota_ara(graf, hasta["konum"], hedef)
            birincil = next(s for s in sonuclar if s["algoritma"] == BIRINCIL_ALGORITMA)
            ucs_sonuc = next(s for s in sonuclar if s["algoritma"] == "UCS")
            sonuc["rota"] = {
                "baslangic": hasta["konum"],
                "hedef": hedef,
                "birim": birim,
                "sonuclar": sonuclar,
                "birincil": birincil,
                "kenarlar": ad.yol_kenarlari(graf, birincil["yol"]),
                "optimal_dogrulandi": birincil["maliyet"] == ucs_sonuc["maliyet"],
                "robot_modu": robot_modu,
            }
            if not birincil["yol"]:
                return UYARI, f"{hasta['konum']} → {hedef}: yol bulunamadı" + (" (robot modu: merdiven kapalı)" if robot_modu else "")
            if len(birincil["yol"]) == 1:
                return TAMAM, f"Hasta zaten hedef birimde ({hedef}); taşıma gerekmez · 0 dk"
            return TAMAM, (
                f"{hasta['konum']} → {hedef} · {birincil['maliyet']} dk · "
                f"{len(birincil['yol']) - 1} geçiş (A*)"
            )

        _adim(sonuc, 5, ilerleme, s6)

    # 7) Açıklama
    def s7():
        sonuc["aciklama"] = aciklama_olustur(sonuc)
        return TAMAM, f"{len(sonuc['aciklama'].splitlines())} satırlık karar raporu"

    _adim(sonuc, 6, ilerleme, s7)
    return _bitir(sonuc)


def _bitir(sonuc: dict) -> dict:
    sonuc["basarili"] = all(a["durum"] in (TAMAM, UYARI) for a in sonuc["adimlar"])
    sonuc["toplam_sure_ms"] = sum(a["sure_ms"] for a in sonuc["adimlar"])
    return sonuc


def aciklama_olustur(sonuc: dict) -> str:
    """Tüm adımların gerçek çıktılarından Türkçe karar raporu üretir."""
    s = sonuc["senaryo"]
    h = s["hasta"]
    satirlar = [
        "ACİL DURUM KARAR RAPORU",
        "=" * 60,
        f"Senaryo : {s.get('senaryo_id', '—')} ({s.get('aciklama', '')})",
        f"Hasta   : {h['hasta_id']} · {h.get('yas')} yaş · konum {h['konum']}",
        "",
        "1) TIBBİ KARAR DESTEK (kural tabanı + ileri zincirleme)",
    ]
    k = sonuc.get("kural")
    if k:
        if k["on_tani"]:
            satirlar += [
                f"   Ön tanı        : {k['on_tani']}",
                f"   Risk seviyesi  : {k['risk_seviyesi']}",
                f"   Önerilen birim : {k['onerilen_birim']} (kural {k['secilen_kural_id']})",
                f"   Ateşlenen      : {' → '.join(k['ateslenen_kurallar'])}",
            ]
        else:
            satirlar.append("   Hiç kural ateşlenmedi; ön tanı belirlenemedi.")
        if k["eksik_kanit"]:
            alanlar = sorted({e["alan"] for e in k["eksik_kanit"]})
            satirlar.append(f"   Eksik kanıt    : {', '.join(alanlar)} bilinmiyor")
    else:
        satirlar.append("   Çalıştırılamadı.")

    satirlar += ["", "2) BULANIK TRİYAJ (Mamdani + ağırlık merkezi)"]
    b = sonuc.get("bulanik")
    if b and not b["gecerli"]:
        satirlar.append("   Aciliyet katsayısı : HESAPLANAMADI")
        satirlar.append(f"   Neden              : {b['gecersiz_neden']}.")
        satirlar.append(f"   (bulanik_triyaj_hesapla dönüşü {b['aciliyet_katsayisi']:.1f} / "
                        f"{b['risk_seviyesi']} — geçerli sonuç olarak kullanılmadı)")
    elif b:
        satirlar.append(f"   Aciliyet katsayısı : {b['aciliyet_katsayisi']:.2f} / 100 ({b['risk_seviyesi']})")
        if b["tetiklenen_kurallar"]:
            en_guclu = sorted(b["tetiklenen_kurallar"], key=lambda r: -r["atesleme_gucu"])[:3]
            satirlar.append("   En güçlü kurallar  : " + ", ".join(
                f"{r['kural_id']}→{r['sonuc']} ({r['atesleme_gucu']:.2f})" for r in en_guclu))
        else:
            satirlar.append("   UYARI: hiçbir bulanık kural ateşlenmedi; 0.0 değeri 'kapsam dışı' anlamındadır.")
        if b["eksik_girdiler"]:
            satirlar.append(f"   Eksik girdiler     : {', '.join(b['eksik_girdiler'])}")
    else:
        satirlar.append("   Çalıştırılamadı.")

    satirlar += ["", "3) KAYNAK DAĞITIMI (Minimax + Alfa-Beta)"]
    kd = sonuc.get("kaynak")
    if kd:
        an = kd["analiz"]
        satirlar += [
            f"   Boş kaynaklar  : {kd['baslangic_kaynaklari']}",
            f"   Acil ihtiyaç   : {kd['acil_vaka']['kaynak_ihtiyaci']}",
            f"   Karar          : {kd['yorum']}",
            f"   Minimax        : hamle {an['minimax']['secilen_hamle']}, skor {an['minimax']['minimax_skoru']:.2f}, "
            f"{an['minimax']['genisletilen_dugum']} düğüm",
            f"   Alfa-Beta      : hamle {an['alfa_beta']['secilen_hamle']}, skor {an['alfa_beta']['minimax_skoru']:.2f}, "
            f"{an['alfa_beta']['genisletilen_dugum']} düğüm (%{an['tasarruf_yuzdesi']:.1f} tasarruf)",
            f"   Oyun sonu      : atamalar {kd['oyun']['atananlar']}, fayda {kd['oyun']['son_fayda']:.2f}",
        ]
    else:
        satirlar.append("   Çalıştırılamadı.")

    satirlar += ["", "4) ROTA (hastane grafında arama)"]
    r = sonuc.get("rota")
    if r:
        bir = r["birincil"]
        if len(bir["yol"]) == 1:
            satirlar.append(f"   Hasta zaten hedef birimde ({r['hedef']}, {r['birim']}); taşıma gerekmez (0 dk).")
        elif bir["yol"]:
            satirlar += [
                f"   {r['baslangic']} → {r['hedef']} ({r['birim']})" + ("  [robot modu]" if r["robot_modu"] else ""),
                f"   A* yolu        : {' → '.join(bir['yol'])}",
                f"   Süre (maliyet) : {bir['maliyet']} dk · UCS ile optimal doğrulandı: "
                f"{'evet' if r['optimal_dogrulandi'] else 'HAYIR'}",
            ]
        else:
            satirlar.append(f"   {r['baslangic']} → {r['hedef']}: erişilebilir yol yok.")
        satirlar.append("   Algoritmalar   : " + "; ".join(
            f"{x['algoritma']} {x['maliyet'] if x['maliyet'] is not None else '—'} dk/{x['genisletilen_dugum']} düğüm"
            for x in r["sonuclar"]))
    else:
        satirlar.append("   Rota hesaplanmadı (hedef birim yok veya önceki adım başarısız).")

    satirlar += ["", "SONUÇ"]
    if k and k.get("on_tani") and r and r["birincil"]["yol"]:
        kaynak_metni = "kaynak ayrıldı" if kd and kd["acil_kaynak_aldi"] else "kaynak ayrılamadı / beklemede"
        satirlar.append(
            f"   {h['hasta_id']}: '{k['on_tani']}' ön tanısıyla {r['birim']} birimine "
            f"{r['birincil']['maliyet']} dakikalık rota ile yönlendirilir; {kaynak_metni}."
        )
    else:
        satirlar.append("   Uçtan uca karar tamamlanamadı; yukarıdaki adımlara bakın.")

    if sonuc["uyarilar"]:
        satirlar += ["", "UYARILAR"] + [f"   - {u}" for u in sonuc["uyarilar"]]
    return "\n".join(satirlar)
