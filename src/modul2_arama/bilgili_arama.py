"""Sezgisel (bilgili) arama algoritmaları: Greedy Best-First ve A*."""
import time

def _dugumleri_dogrula(graf, baslangic: str, hedef: str) -> None:
    """Başlangıç ve hedef düğümlerinin grafta bulunduğunu doğrular."""
    if baslangic not in graf.dugumler:
        raise KeyError(f"Graf içinde '{baslangic}' adlı başlangıç düğümü bulunamadı.")
    if hedef not in graf.dugumler:
        raise KeyError(f"Graf içinde '{hedef}' adlı hedef düğümü bulunamadı.")

def manhattan(graf, dugum_a: str, dugum_b: str) -> float:
    """İki düğüm arasındaki Manhattan mesafesini döndürür."""
    bilgi_a = graf.dugum_bilgisi(dugum_a)
    bilgi_b = graf.dugum_bilgisi(dugum_b)

    return abs(bilgi_a["x"] - bilgi_b["x"]) + abs(bilgi_a["y"] - bilgi_b["y"])


def kus_ucusu(graf, dugum_a: str, dugum_b: str) -> float:
    """İki düğüm arasındaki kuş uçuşu (Öklid) mesafesini döndürür."""
    bilgi_a = graf.dugum_bilgisi(dugum_a)
    bilgi_b = graf.dugum_bilgisi(dugum_b)

    dx = bilgi_a["x"] - bilgi_b["x"]
    dy = bilgi_a["y"] - bilgi_b["y"]

    return (dx ** 2 + dy ** 2) ** 0.5


def greedy_best_first(graf, baslangic: str, hedef: str, sezgisel) -> dict:
    """Açgözlü en iyi öncelikli arama ile yolu bulur."""

    baslangic_zamani = time.perf_counter()
    _dugumleri_dogrula(graf, baslangic, hedef)

    # OPEN ve CLOSED listeleri (Sıradaki düğümleri ve incelenen düğümleri tutar)
    open_list = [baslangic]
    closed_list = []

    # Düğümlere hangi düğümden ulaşıldığını tutar.
    ebeveyn = {baslangic: None}

    # Başlangıçtan düğümlere kadar olan gerçek maliyetleri tutar.
    yol_maliyetleri = {baslangic: 0}

    while open_list:

        # Hedefe tahmini uzaklığı en küçük düğümü seç.
        mevcut = min(
            open_list,
            key=lambda dugum: sezgisel(graf, dugum, hedef)
        )

        open_list.remove(mevcut)

        # Hedef bulunduysa yolu oluştur.
        if mevcut == hedef:
            yol = []
            genisletilen_dugum = len(closed_list) + 1
            dugum = hedef

            while dugum is not None:
                yol.append(dugum)
                dugum = ebeveyn[dugum]

            yol.reverse()

            return {
                "yol": yol,
                "maliyet": yol_maliyetleri[hedef],
                "algoritma": "Greedy Best-First",
                "genisletilen_dugum": genisletilen_dugum,
                "sure": time.perf_counter() - baslangic_zamani,
                "acik_liste": open_list,
                "kapali_liste": closed_list
                
            }

        # Mevcut düğümü incelenmiş olarak işaretle.
        closed_list.append(mevcut)

        # Komşuları incele.
        for komsu, kenar_maliyeti in graf.komsular(mevcut):

            if komsu in closed_list:
                continue

            yeni_maliyet = yol_maliyetleri[mevcut] + kenar_maliyeti

            if komsu not in yol_maliyetleri or yeni_maliyet < yol_maliyetleri[komsu]:

                ebeveyn[komsu] = mevcut
                yol_maliyetleri[komsu] = yeni_maliyet

                if komsu not in open_list:
                    open_list.append(komsu)

    # Hedefe ulaşılmadıysa
    return {
        "yol": [],
        "maliyet": None,
        "genisletilen_dugum": len(closed_list),
        "sure": time.perf_counter() - baslangic_zamani,
        "acik_liste": open_list,
        "algoritma": "Greedy Best-First",
        "kapali_liste": closed_list
    }


def a_yildiz(graf, baslangic: str, hedef: str, sezgisel) -> dict:
    """A* algoritması ile en düşük maliyetli yolu bulur."""
    baslangic_zamani = time.perf_counter()
    _dugumleri_dogrula(graf, baslangic, hedef)

    # OPEN ve CLOSED listeleri
    open_list = [baslangic]
    closed_list = []

    # Her düğüme ulaşmak için gereken en düşük gerçek maliyet
    g_maliyetleri = {baslangic: 0}

    # Düğümlere hangi düğümden ulaşıldığını tutar
    ebeveyn = {baslangic: None}

    # Genişletilen düğüm sayısını tutar.
    genisletilen_dugum = 0

    while open_list:

        # f(n) = g(n) + h(n) değerine göre en uygun düğümü seç.
        mevcut = min(
            open_list,
            key=lambda dugum: g_maliyetleri[dugum] + sezgisel(graf, dugum, hedef)
        )

        open_list.remove(mevcut)

        # Hedef bulunduysa yolu oluştur.
        if mevcut == hedef:
            yol = []
            genisletilen_dugum += 1
            dugum = hedef
            
            while dugum is not None:
                yol.append(dugum)
                dugum = ebeveyn[dugum]

            yol.reverse()

            return {
                "algoritma": "A*",
                "yol": yol,
                "maliyet": g_maliyetleri[hedef],
                "genisletilen_dugum": genisletilen_dugum,
                "sure": time.perf_counter() - baslangic_zamani,
                "acik_liste": open_list,
                "kapali_liste": closed_list
            }
        # Mevcut düğümü CLOSED listesine ekle.
        closed_list.append(mevcut)
        genisletilen_dugum += 1

        # Mevcut düğümün komşularını incele.
        for komsu, kenar_maliyeti in graf.komsular(mevcut):

            yeni_maliyet = g_maliyetleri[mevcut] + kenar_maliyeti

            # Daha düşük maliyetli bir yol bulunduysa bilgileri güncelle.
            if komsu not in g_maliyetleri or yeni_maliyet < g_maliyetleri[komsu]:

                g_maliyetleri[komsu] = yeni_maliyet
                ebeveyn[komsu] = mevcut

                if komsu in closed_list:
                    closed_list.remove(komsu)

                if komsu not in open_list:
                    open_list.append(komsu)

    # OPEN listesi boşaldıysa hedefe ulaşılamamıştır.
    return {
        "algoritma": "A*",
        "yol": [],
        "maliyet": None,
        "genisletilen_dugum": genisletilen_dugum,
        "sure": time.perf_counter() - baslangic_zamani,
        "acik_liste": open_list,
        "kapali_liste": closed_list
    }
