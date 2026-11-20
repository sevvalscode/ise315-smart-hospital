"""
bilgili_arama.py  --  Sezgisel (bilgili) arama algoritmaları

Sorumlu : Üye 4
Modül   : 2
Amaç    : Greedy Best-First ve A* algoritmalarını SIFIRDAN kodlamak (OPEN/CLOSED ile).
          h(n): Manhattan ve kuş uçuşu (SLD) mesafe; kat değişimi için kural belirlenecek.
Not     : h(n)'in neden admissible (iyimser) olduğunu savunmada açıklayabilmelisin.
Girdi   : Üye 2'nin graf koordinatları (x, y, kat)
Çıktı   : Üye 3 ile AYNI formatta sonuç sözlüğü (bkz. src/ortak/sozlesme.py)
Teslim  : Üye 5'e sonuç çıktıları, Üye 11'e bulunan yol.
"""


def manhattan(graf, dugum_a: str, dugum_b: str) -> float:
    """Manhattan mesafesi (kat değişimi kuralı dahil)."""
    raise NotImplementedError


def kus_ucusu(graf, dugum_a: str, dugum_b: str) -> float:
    """Kuş uçuşu (SLD / Öklid) mesafesi (kat değişimi kuralı dahil)."""
    raise NotImplementedError


def greedy_best_first(graf, baslangic: str, hedef: str, sezgisel) -> dict:
    """Açgözlü En İyi Öncelikli Arama."""
    raise NotImplementedError


def a_yildiz(graf, baslangic: str, hedef: str, sezgisel) -> dict:
    """A* algoritması: f(n) = g(n) + h(n)."""
    raise NotImplementedError
