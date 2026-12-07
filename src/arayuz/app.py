"""Canlı demo arayüzünü başlatan uygulama modülü."""


def arayuz_calistir() -> None:
    """Arayüzü başlatır (tek pencereli Tkinter paneli: src/arayuz/smart_hospital_gui)."""
    from src.arayuz.smart_hospital_gui.panel import baslat

    baslat()
