
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from src.modul2_arama.karsilastirma import tum_senaryolari_calistir


CIKTI_KLASORU = Path("docs/uye5_sonuclar")

HARITA_SIRASI = ["Kucuk", "Orta", "Buyuk"]

ALGORITMA_SIRASI = [
    "BFS",
    "DFS",
    "UCS",
    "Greedy Best-First",
    "A*"
]


def tablo_olustur(sonuclar):
    satirlar = []

    for sonuc in sonuclar:
        satirlar.append({
            "harita": sonuc["harita"],
            "harita_dugum_sayisi": sonuc["harita_dugum_sayisi"],
            "baslangic": sonuc["baslangic"],
            "hedef": sonuc["hedef"],
            "algoritma": sonuc["algoritma"],
            "maliyet": sonuc["maliyet"],
            "genisletilen_dugum": sonuc["genisletilen_dugum"],
            "ortalama_sure_ms": sonuc["ortalama_sure_ms"],
            "tekrar": sonuc["tekrar"],
            "yol": " -> ".join(sonuc["yol"])
        })

    return pd.DataFrame(satirlar)


def ozet_tablo_olustur(tablo):
    ozet = tablo.groupby(
        ["harita", "algoritma"], sort=False
    ).agg(
        ortalama_maliyet=("maliyet", "mean"),
        ortalama_dugum=("genisletilen_dugum", "mean"),
        ortalama_sure_ms=("ortalama_sure_ms", "mean")
    ).reset_index()

    return ozet


def grafik_olustur(tablo, metrik, baslik, y_etiketi, dosya_adi):
    grafik_verisi = tablo.pivot(
        index="harita",
        columns="algoritma",
        values=metrik
    )

    grafik_verisi = grafik_verisi.reindex(
        index=HARITA_SIRASI,
        columns=ALGORITMA_SIRASI
    )

    grafik_verisi.index = ["Küçük", "Orta", "Büyük"]

    ax = grafik_verisi.plot(
        kind="bar",
        figsize=(11, 6),
        width=0.8
    )

    ax.set_title(baslik)
    ax.set_xlabel("Harita büyüklüğü")
    ax.set_ylabel(y_etiketi)
    ax.legend(title="Algoritmalar")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        CIKTI_KLASORU / dosya_adi,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


def rapor_olustur(tekrar=100):
    CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)

    sonuclar = tum_senaryolari_calistir(tekrar)

    tablo = tablo_olustur(sonuclar)
    ozet = ozet_tablo_olustur(tablo)

    tablo.to_csv(
        CIKTI_KLASORU / "detayli_sonuclar.csv",
        index=False,
        encoding="utf-8-sig"
    )

    ozet.to_csv(
        CIKTI_KLASORU / "ozet_sonuclar.csv",
        index=False,
        encoding="utf-8-sig"
    )

    grafik_olustur(
        ozet,
        "ortalama_maliyet",
        "Arama Algoritmalari - Yol Maliyeti",
        "Ortalama yol maliyeti (dk)",
        "maliyet_karsilastirmasi.png"
    )

    grafik_olustur(
        ozet,
        "ortalama_sure_ms",
        "Arama Algoritmalari - Islem Suresi",
        "Ortalama islem suresi (ms)",
        "sure_karsilastirmasi.png"
    )

    grafik_olustur(
        ozet,
        "ortalama_dugum",
        "Arama Algoritmalari - Dugum Sayisi",
        "Ortalama genisletilen dugum sayisi",
        "dugum_karsilastirmasi.png"
    )

    print("\nPERFORMANS KARSILASTIRMA SONUCLARI\n")
    print(ozet.to_string(index=False))

    print("\nToplam sonuc sayisi:", len(tablo))
    print("Toplam algoritma calistirmasi:", len(tablo) * tekrar)
    print("Rapor dosyalari olusturuldu:", CIKTI_KLASORU)


if __name__ == "__main__":
    rapor_olustur()
