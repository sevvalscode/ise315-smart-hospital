"""Canlı demo için rastgele acil durum senaryosu üretir."""


def rastgele_senaryo(tohum: int | None = None) -> dict:
    """Rastgele hasta, konum ve kaynak durumu içeren senaryo döndürür.

    Uygulama: src/arayuz/smart_hospital_gui/senaryo.py (Üye 11). Aynı tohum aynı senaryoyu üretir.
    """
    from src.arayuz.smart_hospital_gui.adaptorler import veri_yukle
    from src.arayuz.smart_hospital_gui.senaryo import rastgele_senaryo_uret

    return rastgele_senaryo_uret(veri_yukle(), tohum=tohum)
