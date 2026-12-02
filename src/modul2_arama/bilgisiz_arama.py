"""Bilgisiz (kör) arama algoritmaları: BFS, DFS ve UCS."""

from collections import deque
import heapq
import time


def _dugumleri_dogrula(graf, baslangic: str, hedef: str) -> None:
    """Başlangıç ve hedef düğümlerinin grafta bulunduğunu doğrular."""
    if baslangic not in graf.dugumler:
        raise KeyError(f"Graf içinde '{baslangic}' adlı başlangıç düğümü bulunamadı.")
    if hedef not in graf.dugumler:
        raise KeyError(f"Graf içinde '{hedef}' adlı hedef düğümü bulunamadı.")


def bfs(graf, baslangic: str, hedef: str) -> dict:
    """Genişlik öncelikli arama ile en az adımlı yolu bulur."""
    baslangic_zamani = time.perf_counter()
    _dugumleri_dogrula(graf, baslangic, hedef)

    open_listesi = deque([(baslangic, [baslangic], 0)])
    closed_listesi = set()
    genisletilen_dugum = 0

    while open_listesi:
        dugum, yol, maliyet = open_listesi.popleft()

        if dugum in closed_listesi:
            continue

        closed_listesi.add(dugum)
        genisletilen_dugum += 1

        if dugum == hedef:
            return {
                "algoritma": "BFS",
                "yol": yol,
                "maliyet": maliyet,
                "genisletilen_dugum": genisletilen_dugum,
                "sure": time.perf_counter() - baslangic_zamani,
            }

        for komsu, kenar_maliyeti in graf.komsular(dugum):
            if komsu not in closed_listesi:
                open_listesi.append((komsu, yol + [komsu], maliyet + kenar_maliyeti))

    return {
        "algoritma": "BFS",
        "yol": [],
        "maliyet": None,
        "genisletilen_dugum": genisletilen_dugum,
        "sure": time.perf_counter() - baslangic_zamani,
    }


def dfs(graf, baslangic: str, hedef: str) -> dict:
    """Derinlik öncelikli arama ile bir yol bulur."""
    baslangic_zamani = time.perf_counter()
    _dugumleri_dogrula(graf, baslangic, hedef)

    # OPEN yığını (stack): (mevcut_dugum, buraya_gelen_yol, toplam_maliyet)
    open_listesi = [(baslangic, [baslangic], 0)]
    closed_listesi = set()
    genisletilen_dugum = 0

    while open_listesi:
        # Yığının en sonundan çıkar (LIFO - en son eklenen en önce derinleştirilir)
        dugum, yol, maliyet = open_listesi.pop()

        if dugum in closed_listesi:
            continue

        closed_listesi.add(dugum)
        genisletilen_dugum += 1

        if dugum == hedef:
            return {
                "algoritma": "DFS",
                "yol": yol,
                "maliyet": maliyet,
                "genisletilen_dugum": genisletilen_dugum,
                "sure": time.perf_counter() - baslangic_zamani,
            }

        for komsu, kenar_maliyeti in graf.komsular(dugum):
            if komsu not in closed_listesi:
                open_listesi.append((komsu, yol + [komsu], maliyet + kenar_maliyeti))

    return {
        "algoritma": "DFS",
        "yol": [],
        "maliyet": None,
        "genisletilen_dugum": genisletilen_dugum,
        "sure": time.perf_counter() - baslangic_zamani,
    }


def ucs(graf, baslangic: str, hedef: str) -> dict:
    """Tekdüze maliyetli arama ile en düşük maliyetli yolu bulur."""
    baslangic_zamani = time.perf_counter()
    _dugumleri_dogrula(graf, baslangic, hedef)

    # Öncelik kuyruğunda: (toplam_maliyet, dugum, buraya_gelen_yol)
    open_kuyrugu = [(0, baslangic, [baslangic])]
    closed_listesi = set()
    en_iyi_maliyet = {baslangic: 0}
    genisletilen_dugum = 0

    while open_kuyrugu:
        maliyet, dugum, yol = heapq.heappop(open_kuyrugu)

        if dugum in closed_listesi:
            continue

        closed_listesi.add(dugum)
        genisletilen_dugum += 1

        if dugum == hedef:
            return {
                "algoritma": "UCS",
                "yol": yol,
                "maliyet": maliyet,
                "genisletilen_dugum": genisletilen_dugum,
                "sure": time.perf_counter() - baslangic_zamani,
            }

        for komsu, kenar_maliyeti in graf.komsular(dugum):
            yeni_maliyet = maliyet + kenar_maliyeti
            if komsu not in closed_listesi:
                if komsu not in en_iyi_maliyet or yeni_maliyet < en_iyi_maliyet[komsu]:
                    en_iyi_maliyet[komsu] = yeni_maliyet
                    heapq.heappush(open_kuyrugu, (yeni_maliyet, komsu, yol + [komsu]))

    return {
        "algoritma": "UCS",
        "yol": [],
        "maliyet": None,
        "genisletilen_dugum": genisletilen_dugum,
        "sure": time.perf_counter() - baslangic_zamani,
    }