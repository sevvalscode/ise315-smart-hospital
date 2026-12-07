"""Ana program: beş modülü tek akışta birleştiren giriş noktası.

Akış: Senaryo -> Hasta olguları -> Kural çıkarımı (Modül 4) -> Bulanık aciliyet
(Modül 5) -> Kaynak dağıtımı (Modül 3) -> Rota arama (Modül 2) -> Açıklama.
Adımların kendisi src/arayuz/smart_hospital_gui/is_akisi.py içindedir; burada
yalnızca veri yüklenir, akış çağrılır ve sonuç konsola yazılır.
"""

import sys

from src.arayuz.senaryo_uretici import rastgele_senaryo
from src.arayuz.smart_hospital_gui import adaptorler as ad
from src.arayuz.smart_hospital_gui.is_akisi import acil_senaryo_calistir


def senaryo_calistir(senaryo: dict) -> dict:
    """Bir acil durum senaryosunu uçtan uca çalıştırır."""
    # Veri dosyaları göreli yollarla okunduğu için proje kökünde çalıştırılır.
    with ad.proje_kokunde():
        veri = ad.veri_yukle()
        return acil_senaryo_calistir(senaryo, veri)


def main() -> None:
    """Konsoldan örnek senaryoyu çalıştırır."""
    # İsteğe bağlı: python main.py 42  -> aynı tohum aynı senaryoyu üretir.
    tohum = int(sys.argv[1]) if len(sys.argv) > 1 else None
    sonuc = senaryo_calistir(rastgele_senaryo(tohum))

    for adim in sonuc["adimlar"]:
        print(f"[{adim['durum']}] {adim['ad']}: {adim['ozet']}")
    print()
    print(sonuc["aciklama"])
    print(f"\nToplam süre: {sonuc['toplam_sure_ms']:.1f} ms · "
          f"{'BAŞARILI' if sonuc['basarili'] else 'HATA VAR'}")


if __name__ == "__main__":
    main()