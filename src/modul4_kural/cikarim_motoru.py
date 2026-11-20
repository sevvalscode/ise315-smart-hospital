"""
cikarim_motoru.py  --  İleri (veya geri) zincirleme motoru

Sorumlu : Üye 9
Modül   : 4 (çıkarım)
Amaç    : Modus Ponens mantığıyla çalışan çıkarım motorunu SIFIRDAN kodlamak.
          Çakışmalarda Üye 8'in öncelik stratejisini uygular.
Çıktı   : {"sonuc": ön tanı/risk, "islenen_kurallar": [...], "aciklama": ...}
Teslim  : Üye 11'e karar ve açıklama; Üye 10'a (isteğe bağlı) hasta değerleri.
"""


def ileri_zincirleme(olgular: dict, kurallar: list) -> dict:
    """Olgulardan başlayıp yeni olgular türetir."""
    raise NotImplementedError
