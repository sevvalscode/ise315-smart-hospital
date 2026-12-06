"""matplotlib çizimleri. Her fonksiyon (figur, veri) alır ve yalnızca gerçek sonuçları çizer.

Kurallar: tek y ekseni, sade ızgara, algoritma renkleri sabit sırada,
≥2 seride lejant; her grafiğin yanında aynı verinin tablosu bulunur.
"""

from __future__ import annotations

from src.arayuz.masaustu import adaptorler as ad
from src.arayuz.masaustu.tema import ALGORITMA_RENGI, RENK, SERI

HARITA_SIRASI = ["Kucuk", "Orta", "Buyuk"]
HARITA_ETIKETI = {"Kucuk": "Küçük", "Orta": "Orta", "Buyuk": "Büyük"}


def _sade(eksen, baslik=None, y_etiketi=None, x_etiketi=None):
    for kenar in ("top", "right"):
        eksen.spines[kenar].set_visible(False)
    for kenar in ("left", "bottom"):
        eksen.spines[kenar].set_color(RENK["kenar"])
    eksen.tick_params(colors=RENK["ikincil"], labelsize=8)
    eksen.grid(axis="y", color=RENK["gri_acik"], linewidth=0.8)
    eksen.set_axisbelow(True)
    if baslik:
        eksen.set_title(baslik, fontsize=10, color=RENK["lacivert"], loc="left", fontweight="bold")
    if y_etiketi:
        eksen.set_ylabel(y_etiketi, fontsize=8, color=RENK["ikincil"])
    if x_etiketi:
        eksen.set_xlabel(x_etiketi, fontsize=8, color=RENK["ikincil"])


def performans_grafikleri(figur, ozet: list):
    """Üye 5 sonuçları: harita büyüklüğüne göre maliyet, düğüm ve süre (üç ayrı panel)."""
    metrikler = (
        ("ortalama_maliyet", "Yol maliyeti", "dakika"),
        ("ortalama_dugum", "Genişletilen düğüm", "düğüm"),
        ("ortalama_sure_ms", "İşlem süresi", "ms"),
    )
    tablo = {(s["harita"], s["algoritma"]): s for s in ozet}
    haritalar = [h for h in HARITA_SIRASI if any(k[0] == h for k in tablo)]
    n = len(ad.ALGORITMA_SIRASI)
    genislik = 0.8 / n
    eksenler = figur.subplots(1, 3)
    for eksen, (anahtar, baslik, birim) in zip(eksenler, metrikler):
        for i, alg in enumerate(ad.ALGORITMA_SIRASI):
            xs = [j + (i - (n - 1) / 2) * genislik for j in range(len(haritalar))]
            ys = [tablo[(h, alg)][anahtar] for h in haritalar]
            eksen.bar(xs, ys, width=genislik * 0.9, color=ALGORITMA_RENGI[alg], label=alg,
                      edgecolor=RENK["beyaz"], linewidth=0.8)
        eksen.set_xticks(range(len(haritalar)), [HARITA_ETIKETI[h] for h in haritalar])
        _sade(eksen, baslik, birim, "Harita")
    tutamaclar, etiketler = eksenler[0].get_legend_handles_labels()
    figur.legend(tutamaclar, etiketler, loc="upper center", ncol=len(etiketler), frameon=False, fontsize=8)
    figur.tight_layout(rect=(0, 0, 1, 0.9))


def rota_grafigi(figur, sonuclar: list):
    """Tek bir başlangıç–hedef için algoritmaların maliyeti ve genişletilen düğüm sayısı."""
    eksenler = figur.subplots(1, 2)
    adlar = [s["algoritma"] for s in sonuclar]
    renkler = [ALGORITMA_RENGI.get(a, SERI[0]) for a in adlar]
    for eksen, anahtar, baslik, birim in (
        (eksenler[0], "maliyet", "Yol maliyeti", "dakika"),
        (eksenler[1], "genisletilen_dugum", "Genişletilen düğüm", "düğüm"),
    ):
        degerler = [s[anahtar] if s[anahtar] is not None else 0 for s in sonuclar]
        cubuklar = eksen.bar(range(len(adlar)), degerler, color=renkler, width=0.6)
        for c, s in zip(cubuklar, sonuclar):
            metin = "yol yok" if s[anahtar] is None else f"{s[anahtar]:g}"
            eksen.annotate(metin, (c.get_x() + c.get_width() / 2, c.get_height()), ha="center", va="bottom",
                           fontsize=8, color=RENK["metin"], xytext=(0, 2), textcoords="offset points")
        eksen.set_xticks(range(len(adlar)), [a.replace("Greedy Best-First", "Greedy") for a in adlar])
        _sade(eksen, baslik, birim)
    figur.tight_layout()


def bulanik_girdi_grafikleri(figur, hasta: dict):
    """Üye 10'un giriş üyelik fonksiyonları ve hastanın değeri (dikey çizgi)."""
    eksenler = figur.subplots(2, 2).ravel()
    for eksen, (degisken, (etiket, _alt, _ust)) in zip(eksenler, ad.BULANIK_DEGISKENLER.items()):
        xs, egriler = ad.uyelik_egrileri(degisken)
        for i, (kume, ys) in enumerate(egriler.items()):
            eksen.plot(xs, ys, color=SERI[i % len(SERI)], linewidth=2, label=kume)
        deger = hasta.get(degisken)
        if deger is None:
            eksen.text(0.98, 0.9, "değer bilinmiyor", transform=eksen.transAxes, ha="right", fontsize=8,
                       color=RENK["kirmizi"])
        else:
            eksen.axvline(deger, color=RENK["lacivert"], linewidth=1.5, linestyle="--")
            eksen.text(deger, 1.04, f" {deger:g}", color=RENK["lacivert"], fontsize=8, va="bottom")
        eksen.set_ylim(0, 1.15)
        _sade(eksen, etiket, "üyelik μ")
        eksen.legend(fontsize=7, frameon=False, loc="center right")
    figur.tight_layout()


def bulanik_cikis_grafigi(figur, sonuc: dict):
    """Çıkış kümeleri, kırpılmış ve birleştirilmiş alan ile ağırlık merkezi."""
    eksen = figur.subplots(1, 1)
    z, egriler = ad.cikis_egrileri()
    for i, (kume, ys) in enumerate(egriler.items()):
        eksen.plot(z, ys, color=SERI[i % len(SERI)], linewidth=1.2, alpha=0.7, label=f"{kume} kümesi")
    eksen.fill_between(sonuc["z_ekseni"], sonuc["birlesik_egri"], color=RENK["lacivert"], alpha=0.25,
                       label="Birleşik çıkış (max)")
    eksen.plot(sonuc["z_ekseni"], sonuc["birlesik_egri"], color=RENK["lacivert"], linewidth=2)
    merkez = sonuc["aciliyet_katsayisi"]
    if not sonuc["hic_kural_ateslenmedi"]:
        eksen.axvline(merkez, color=RENK["kirmizi"], linewidth=2)
        hiza = "right" if merkez > 70 else ("left" if merkez < 30 else "center")  # metin eksen dışına taşmasın
        eksen.text(merkez + {"right": -1.5, "left": 1.5, "center": 0}[hiza], 1.08, f"ağırlık merkezi = {merkez:.2f}",
                   color=RENK["kirmizi"], fontsize=9, ha=hiza, fontweight="bold")
    else:
        eksen.text(50, 0.5, "Hiçbir kural ateşlenmedi — birleşik alan boş", ha="center",
                   color=RENK["kirmizi"], fontsize=9)
    eksen.set_xlim(0, 100)
    eksen.set_ylim(0, 1.18)
    _sade(eksen, "Mamdani çıkışı ve durulaştırma", "üyelik μ", "aciliyet puanı (0–100)")
    # Lejant grafiğin altında: dar panellerde eğrilerle ve merkez etiketiyle çakışmasın
    eksen.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3,
                 handlelength=1.4, columnspacing=1.0)
    figur.tight_layout()


def budama_grafigi(figur, seri: list):
    """Derinliğe göre Minimax ve Alfa-Beta düğüm sayısı; ayrı panelde tasarruf yüzdesi."""
    eksenler = figur.subplots(1, 2, gridspec_kw={"width_ratios": [3, 2]})
    derinlikler = [s["derinlik"] for s in seri]
    mm = [s["minimax"]["genisletilen_dugum"] for s in seri]
    ab = [s["alfa_beta"]["genisletilen_dugum"] for s in seri]
    eksenler[0].plot(derinlikler, mm, color=SERI[0], linewidth=2, marker="o", markersize=6, label="Minimax")
    eksenler[0].plot(derinlikler, ab, color=SERI[1], linewidth=2, marker="s", markersize=6, label="Alfa-Beta")
    eksenler[0].annotate(f"{mm[-1]}", (derinlikler[-1], mm[-1]), xytext=(6, 0), textcoords="offset points",
                         fontsize=8, color=RENK["metin"], va="center")
    eksenler[0].annotate(f"{ab[-1]}", (derinlikler[-1], ab[-1]), xytext=(6, 0), textcoords="offset points",
                         fontsize=8, color=RENK["metin"], va="center")
    eksenler[0].set_xticks(derinlikler)
    _sade(eksenler[0], "İncelenen düğüm sayısı", "düğüm", "arama derinliği")
    eksenler[0].legend(fontsize=8, frameon=False)
    yuzde = [s["tasarruf_yuzdesi"] for s in seri]
    cubuklar = eksenler[1].bar(derinlikler, yuzde, color=SERI[1], width=0.6)
    for c, y in zip(cubuklar, yuzde):
        eksenler[1].annotate(f"%{y:.0f}", (c.get_x() + c.get_width() / 2, y), ha="center", va="bottom",
                             fontsize=7, color=RENK["metin"], xytext=(0, 2), textcoords="offset points")
    eksenler[1].set_xticks(derinlikler)
    eksenler[1].set_ylim(0, max(yuzde + [10]) * 1.2)
    _sade(eksenler[1], "Budama tasarrufu", "%", "arama derinliği")
    figur.tight_layout()
