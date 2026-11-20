"""
bilgisiz_arama.py  --  Bilgisiz (kör) arama algoritmaları

Sorumlu : Üye 3
Modül   : 2
Amaç    : BFS, DFS (veya IDS) ve UCS algoritmalarını SIFIRDAN kodlamak.
Kurallar:
  - Her algoritmada OPEN ve CLOSED listeleri tutulacak.
  - Hazır arama kütüphanesi kullanılmayacak.
Çıktı   : src/ortak/sozlesme.py içindeki ARAMA_SONUC_ANAHTARLARI formatında sözlük
          (algoritma, yol, toplam_maliyet, genisletilen_dugum, sure_ms)
          Üye 4 ile AYNI format olmalı.
Teslim  : Üye 5'e sonuç çıktıları, Üye 11'e bulunan yol (arayüzde çizim için).
"""


def bfs(graf, baslangic: str, hedef: str) -> dict:
    """Genişlik Öncelikli Arama."""
    raise NotImplementedError


def dfs(graf, baslangic: str, hedef: str) -> dict:
    """Derinlik Öncelikli Arama (veya IDS ile değiştirilebilir)."""
    raise NotImplementedError


def ucs(graf, baslangic: str, hedef: str) -> dict:
    """Eşit Maliyetli Arama."""
    raise NotImplementedError
