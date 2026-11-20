"""
sozlesme.py  --  Modüller arası veri sözleşmesi (sabit anahtar adları)

Sorumlu : Üye 1
Amaç    : Modüller arasında taşınan sözlüklerin anahtar adlarını tek yerde toplamak.
          Herkes aynı anahtar adlarını kullanır, uyumsuzluk çıkmaz.
Not     : Ayrıntılı JSON şemaları bir sonraki adımda docs/veri_sozlesmesi.md içine yazılacak.
          Anahtarlar o dosyayla birebir aynı olmalıdır.
"""

# --- Arama algoritmalarının (Modül 2) döndürdüğü sözlüğün anahtarları ---
# Üye 3 ve Üye 4 AYNI formatta sonuç verir, Üye 5 bu formata göre karşılaştırma yapar.
ARAMA_SONUC_ANAHTARLARI = [
    "algoritma",               # örn. "BFS", "A*"
    "yol",                     # düğüm adlarının listesi
    "toplam_maliyet",          # yolun toplam maliyeti
    "genisletilen_dugum",      # genişletilen düğüm sayısı
    "sure_ms",                 # çalışma süresi (milisaniye)
]

# TODO (Üye 1): Triyaj, kural motoru, bulanık ve Minimax/Alfa-Beta çıktı anahtarları
#               veri sözleşmesi dokümanı bittikten sonra buraya eklenecek.
