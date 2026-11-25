"""JSON dosyalarını güvenli biçimde okuyan ortak yardımcılar."""

import json


def json_oku(dosya_yolu: str):
    """UTF-8 kodlanmış JSON dosyasını okuyup Python nesnesi döndürür.

    Dosya yoksa FileNotFoundError, içerik bozuksa açıklayıcı bir
    ValueError yükseltir.
    """
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            return json.load(dosya)
    except FileNotFoundError as hata:
        raise FileNotFoundError(f"JSON dosyası bulunamadı: {dosya_yolu}") from hata
    except json.JSONDecodeError as hata:
        raise ValueError(
            f"Geçersiz JSON: {dosya_yolu} (satır {hata.lineno}, sütun {hata.colno}: {hata.msg})"
        ) from hata
