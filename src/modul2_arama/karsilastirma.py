
from src.modul2_arama.bilgisiz_arama import bfs, dfs, ucs
from src.modul2_arama.bilgili_arama import greedy_best_first, a_yildiz, manhattan
from src.modul2_arama.hastane_grafi import graf_yukle


def algoritmalari_karsilastir(graf, baslangic: str, hedef: str) -> list:
    sonuclar = []

    sonuclar.append(bfs(graf, baslangic, hedef))
    sonuclar.append(dfs(graf, baslangic, hedef))
    sonuclar.append(ucs(graf, baslangic, hedef))
    sonuclar.append(greedy_best_first(graf, baslangic, hedef, manhattan))
    sonuclar.append(a_yildiz(graf, baslangic, hedef, manhattan))

    return sonuclar


def performans_olc(graf, baslangic, hedef, tekrar=100):
    if tekrar < 1:
        raise ValueError("Tekrar sayisi en az 1 olmalidir.")

    sureler = {}
    sonuclar = []

    for i in range(tekrar):
        sonuclar = algoritmalari_karsilastir(graf, baslangic, hedef)

        for sonuc in sonuclar:
            algoritma = sonuc["algoritma"]

            if algoritma not in sureler:
                sureler[algoritma] = []

            sureler[algoritma].append(sonuc["sure"])

    for sonuc in sonuclar:
        algoritma = sonuc["algoritma"]

        ortalama = sum(sureler[algoritma]) / tekrar

        sonuc["ortalama_sure"] = ortalama
        sonuc["ortalama_sure_ms"] = ortalama * 1000
        sonuc["tekrar"] = tekrar

    return sonuclar


def tum_senaryolari_calistir(tekrar=100):
    haritalar = {
        "Kucuk": "data/graflar/ornek_harita.json",
        "Orta": "data/graflar/orta_harita.json",
        "Buyuk": "data/graflar/buyuk_harita.json"
    }

    senaryolar = {
        "Kucuk": [
            ("ACIL_GIRIS", "AMELIYATHANE_B2"),
            ("ACIL_GIRIS", "YOGUN_BAKIM_B2"),
            ("YOGUN_BAKIM_B2", "AMELIYATHANE_B2")
        ],
        "Orta": [
            ("ACIL_GIRIS", "AMELIYATHANE_B2"),
            ("ACIL_GIRIS", "YOGUN_BAKIM_B3"),
            ("KAYIT_A1", "LAB_B2")
        ],
        "Buyuk": [
            ("ACIL_GIRIS", "AMELIYATHANE_B2"),
            ("ACIL_GIRIS", "POLIKLINIK_C3"),
            ("GORUNTULEME_A1", "YOGUN_BAKIM_B3")
        ]
    }

    tum_sonuclar = []

    for harita_adi, dosya in haritalar.items():
        graf = graf_yukle(dosya)

        for baslangic, hedef in senaryolar[harita_adi]:
            sonuclar = performans_olc(
                graf, baslangic, hedef, tekrar
            )

            for sonuc in sonuclar:
                sonuc["harita"] = harita_adi
                sonuc["harita_dugum_sayisi"] = len(graf.dugumler)
                sonuc["baslangic"] = baslangic
                sonuc["hedef"] = hedef

                tum_sonuclar.append(sonuc)

    return tum_sonuclar
