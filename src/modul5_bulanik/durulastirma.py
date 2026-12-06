"""
Mamdani çıkarımından elde edilen birleşik bulanık alanı Ağırlık Merkezi
(Centroid) yöntemiyle tek bir aciliyet katsayısına dönüştürür.
"""

from src.modul5_bulanik.uyelik import bulaniklastir
from src.modul5_bulanik.mamdani import mamdani_cikarim


def agirlik_merkezi_hesapla(z_ekseni: list[int], birlesik_egri: list[float]) -> float:
    """Ağırlık Merkezi (Centroid) formülü: sum(z * mu(z)) / sum(mu(z))."""
    pay = 0.0
    payda = 0.0

    for z, mu in zip(z_ekseni, birlesik_egri):
        pay += z * mu
        payda += mu

    # Tüm ölçümler None ise veya hiçbir kural tetiklenmediyse sıfıra bölme koruması
    if payda == 0.0:
        return 0.0

    return round(pay / payda, 2)


def risk_seviyesi_etiketi(aciliyet_katsayisi: float) -> str:
    """Sayısal aciliyet katsayısını sözleşmeyle uyumlu risk etiketine çevirir."""
    if aciliyet_katsayisi >= 80.0:
        return "KRITIK"
    if aciliyet_katsayisi >= 60.0:
        return "YUKSEK"
    if aciliyet_katsayisi >= 35.0:
        return "ORTA"
    return "DUSUK"


def bulanik_triyaj_hesapla(hasta: dict) -> dict:
    """Üye 1 (main.py) ve Üye 11 (app.py) tarafından çağrılacak ana fonksiyon.

    Parametre:
        hasta: veri_sozlesmesi.md şemasına uygun hasta sözlüğü.
    Dönüş:
        Aciliyet katsayısı, risk seviyesi, üyelik dereceleri ve aktif kuralları içeren sözlük.
    """
    if not isinstance(hasta, dict):
        raise ValueError("bulanik_triyaj_hesapla: 'hasta' parametresi sözlük (dict) olmalıdır.")

    uyelikler = bulaniklastir(hasta)
    z_ekseni, birlesik_egri, aktif_kurallar = mamdani_cikarim(uyelikler)
    aciliyet_katsayisi = agirlik_merkezi_hesapla(z_ekseni, birlesik_egri)

    return {
        "hasta_id": hasta.get("hasta_id"),
        "aciliyet_katsayisi": aciliyet_katsayisi,
        "risk_seviyesi": risk_seviyesi_etiketi(aciliyet_katsayisi),
        "uyelik_dereceleri": uyelikler,
        "tetiklenen_kurallar": aktif_kurallar,
    }


if __name__ == "__main__":
    # Proje kurallarına uygun olarak JSON dosyası yalnızca veri_io.json_oku ile okunur
    # ve sozlesme.dogrula_hastalar ile doğrulanır.
    from src.ortak.veri_io import json_oku
    from src.ortak.sozlesme import dogrula_hastalar

    hastalar = json_oku("data/hastalar/ornek_hastalar.json")
    dogrula_hastalar(hastalar)

    for ornek_hasta in hastalar:
        sonuc = bulanik_triyaj_hesapla(ornek_hasta)
        print(f"Hasta {sonuc['hasta_id']} -> Puan: {sonuc['aciliyet_katsayisi']} ({sonuc['risk_seviyesi']})")
