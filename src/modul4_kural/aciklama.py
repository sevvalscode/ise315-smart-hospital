"""Verilen kararın hangi kurallara dayandığını açıklar.

`karar_aciklamasi`, `ileri_zincirleme` çıktısını ve orijinal kural
listesini alıp üç bölümlü düz metin üretir: KARAR (seçilen kural dahil),
İŞLETİLEN KURALLAR (ateşlenme sırasıyla, koşul koşul), EKSİK KANIT
(aynı alanı birden çok kural istiyorsa tek satırda gruplanır).

Her koşul satırı `_kosul_degerlendir` ile gerçekten yeniden değerlendirilir
ve doğru / yanlış / bilinmiyor olarak işaretlenir. Bu, OR kurallarında
baskın DOGRU yanında kalan YANLIS koşulların yanlış şekilde "doğru"
gösterilmesini engeller.

Türetici haritası yalnızca ateşlenen kurallardan ve ateşlenme sırasıyla
kurulur — aynı tanıyı üreten birden fazla kural tanımlı olabilir;
açıklamada o hastada gerçekten ateşleneni yazmak doğrudur.
"""

from collections import defaultdict

from src.modul4_kural.cikarim_motoru import (
    Degerlendirme,
    _kosul_degerlendir,
    _kurallari_normalize_et,
)

_SONUC_ETIKETLERI = {
    Degerlendirme.DOGRU: "doğru",
    Degerlendirme.YANLIS: "yanlış",
    Degerlendirme.BILINMIYOR: "bilinmiyor",
}


def _kosul_satiri(
    kosul: dict,
    son_olgular: dict,
    turetici: dict,
    kural_id: str,
) -> str:
    alan = kosul["alan"]
    op = kosul["operator"]
    hedef = kosul["deger"]
    sonuc = _kosul_degerlendir(kosul, son_olgular, kural_id)
    etiket = _SONUC_ETIKETLERI[sonuc]
    bas = f"{alan} {op} {hedef!r} → {etiket}"
    if sonuc is Degerlendirme.BILINMIYOR:
        return bas
    if sonuc is Degerlendirme.DOGRU and alan in turetici:
        return f"{bas} ({turetici[alan]} tarafından türetildi)"
    return f"{bas} (olgu: {son_olgular[alan]!r})"


def _karar_bolumu(karar: dict) -> str:
    if karar["on_tani"] is None:
        return "=== KARAR ===\nHiç kural ateşlenmedi. Ön tanı belirlenemedi."
    return (
        "=== KARAR ===\n"
        f"Ön tanı: {karar['on_tani']}\n"
        f"Risk seviyesi: {karar['risk_seviyesi']}\n"
        f"Önerilen birim: {karar['onerilen_birim']}\n"
        f"Seçilen kural: {karar['secilen_kural_id']}\n"
        "\nSeçim mantığı: ateşlenen kurallar içinden en yüksek riskli, "
        "eşitlikte küçük öncelikli, sonra en fazla koşullu olan seçildi."
    )


def _islenen_kurallar_bolumu(karar: dict, kural_lookup: dict, turetici: dict) -> str:
    if not karar["ateslenen_kurallar"]:
        return "=== İŞLETİLEN KURALLAR ===\nHiç kural ateşlenmedi."
    parcalar = ["=== İŞLETİLEN KURALLAR (ateşlenme sırasıyla) ==="]
    for sira, kid in enumerate(karar["ateslenen_kurallar"], 1):
        kural = kural_lookup[kid]
        parcalar.append(
            f"\n{sira}) {kid} ateşlendi "
            f"({kural['kosul_birlestirme']}, oncelik {kural['oncelik']}):"
        )
        for kosul in kural["kosullar"]:
            parcalar.append(
                "   - " + _kosul_satiri(kosul, karar["son_olgular"], turetici, kid)
            )
        parcalar.append(f'   Sonuç: "{kural["sonuc_on_tani"]}" türetildi.')
    return "\n".join(parcalar)


def _eksik_kanit_bolumu(karar: dict, kural_lookup: dict) -> str:
    if not karar["eksik_kanit"]:
        return "=== EKSİK KANIT ===\nYok."
    gruplar = defaultdict(list)
    for kayit in karar["eksik_kanit"]:
        gruplar[kayit["alan"]].append(kayit["kural_id"])
    parcalar = ["=== EKSİK KANIT ==="]
    for alan in sorted(gruplar):
        kural_idler = gruplar[alan]
        if len(kural_idler) == 1:
            kural = kural_lookup[kural_idler[0]]
            parcalar.append(
                f"- {alan} bilinmiyor; bilinseydi {kural_idler[0]} "
                f"({kural['sonuc_on_tani']}, {kural['risk_seviyesi']}) "
                "karara bağlanabilirdi."
            )
        else:
            kural_metinleri = ", ".join(
                f"{kid} ({kural_lookup[kid]['sonuc_on_tani']}, "
                f"{kural_lookup[kid]['risk_seviyesi']})"
                for kid in kural_idler
            )
            parcalar.append(
                f"- {alan} bilinmiyor; bilinseydi şu kurallar karara "
                f"bağlanabilirdi: {kural_metinleri}."
            )
    return "\n".join(parcalar)


def karar_aciklamasi(karar: dict, kurallar: list) -> str:
    """Kararı üreten kural zincirini okunabilir metne dönüştürür."""
    kurallar_norm = _kurallari_normalize_et(kurallar)
    kural_lookup = {k["kural_id"]: k for k in kurallar_norm}
    turetici = {}
    for kid in karar["ateslenen_kurallar"]:
        tani = kural_lookup[kid]["sonuc_on_tani"]
        turetici.setdefault(tani, kid)
    return "\n\n".join([
        _karar_bolumu(karar),
        _islenen_kurallar_bolumu(karar, kural_lookup, turetici),
        _eksik_kanit_bolumu(karar, kural_lookup),
    ])
