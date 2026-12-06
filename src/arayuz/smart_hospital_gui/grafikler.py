"""matplotlib çizimleri. Her fonksiyon (figur, veri) alır ve yalnızca gerçek sonuçları çizer.

Kurallar: tek y ekseni, sade ızgara, algoritma renkleri sabit sırada,
≥2 seride lejant; her grafiğin yanında aynı verinin tablosu bulunur.
"""

from __future__ import annotations

from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui.tema import ALGORITMA_RENGI, RENK, SERI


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


