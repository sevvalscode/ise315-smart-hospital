"""
veri_io.py  --  JSON okuma/yazma yardımcıları

Sorumlu : Üye 1
Amaç    : Tüm üyelerin aynı şekilde dosya okuyup yazması için tek yer.
          Böylece herkes kendi dosya okuma kodunu yazmak zorunda kalmaz.
Kullanan: Tüm modüller
"""
import json


def json_yukle(dosya_yolu: str) -> dict:
    """JSON dosyasını okuyup Python sözlüğü olarak döndürür (UTF-8, Türkçe karakter güvenli)."""
    with open(dosya_yolu, "r", encoding="utf-8") as f:
        return json.load(f)


def json_kaydet(veri: dict, dosya_yolu: str) -> None:
    """Sözlüğü okunabilir (girintili) JSON olarak kaydeder."""
    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
