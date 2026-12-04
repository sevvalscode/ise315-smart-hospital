"""Kaynak paylaşımı oyununun durumunu ve hamlelerini tanımlar.

Oyun (AIMA 4. baskı, Bölüm 5.1 ve 5.2):
- MAX = Acil Vaka Koordinatörü: acil hastaya kaynak ayırmak ister.
- MIN = Planlı Operasyon Yönetimi: planlı vakalara kaynak ayırmak ister.
- İki oyunculu, sıfır toplamlı: birinin kazancı diğerinin kaybıdır.

Kitaptaki karşılıklar:
- ACTIONS(s)      -> OyunDurumu.hamleler()
- RESULT(s, a)    -> OyunDurumu.uygula(hamle)
- IS-TERMINAL(s)  -> OyunDurumu.terminal_mi()
- UTILITY(s)      -> OyunDurumu.fayda()
"""

from pathlib import Path

from src.ortak.sozlesme import dogrula_kaynaklar, dogrula_planli_vakalar
from src.ortak.veri_io import json_oku

# Oyuncu adları
MAX = "MAX"
MIN = "MIN"

# Pas geçme hamlesi: oyuncu bu turda kimseye kaynak ayırmaz.
BEKLE = "BEKLE"

# Vaka ihtiyacındaki anahtar -> kaynaklar.json içindeki anahtar
KAYNAK_ESLEME = {
    "yogun_bakim_yatagi": "bos_yogun_bakim_yatagi",
    "ameliyathane": "bos_ameliyathane",
    "cerrahi_ekip": "hazir_cerrahi_ekip",
}

PROJE_KOKU = Path(__file__).resolve().parent.parent.parent
VARSAYILAN_KAYNAK_YOLU = PROJE_KOKU / "data" / "kaynaklar" / "kaynaklar.json"
VARSAYILAN_VAKA_YOLU = PROJE_KOKU / "data" / "kaynaklar" / "planli_vakalar.json"


class OyunDurumu:
    """İki oyunculu, sıfır toplamlı kaynak paylaşımı durumu."""

    def __init__(
        self,
        kaynaklar: dict,
        acil_vaka: dict = None,
        planli_vakalar: list = None,
        sira: str = MAX,
        atananlar: list = None,
        son_hamle_bekle: bool = False,
        iki_bekle: bool = False,
    ):
        """Başlangıç kaynak durumundan oyun durumunu kurar.

        kaynaklar      : boştaki kaynak sayıları (kaynaklar.json biçiminde)
        acil_vaka      : {"vaka_id", "aciliyet_puani", "kaynak_ihtiyaci", "onerilen_birim"}
        planli_vakalar : henüz kaynak almamış planlı vakalar
        sira           : hamle sırası kimde ("MAX" veya "MIN")
        atananlar      : kaynak almış vakalar [(oyuncu, vaka), ...]
        """
        # Kopya alıyoruz: yeni durumlar eski durumu bozmasın.
        self.kaynaklar = dict(kaynaklar)
        self.acil_vaka = acil_vaka
        self.planli_vakalar = list(planli_vakalar or [])
        self.sira = sira
        self.atananlar = list(atananlar or [])
        self.son_hamle_bekle = son_hamle_bekle
        self.iki_bekle = iki_bekle

    # ----- Yardımcılar -----

    def kaynak_yeterli_mi(self, ihtiyac: dict) -> bool:
        """Kalan kaynaklar verilen ihtiyacı karşılıyor mu?"""
        for ihtiyac_adi, kaynak_adi in KAYNAK_ESLEME.items():
            if ihtiyac.get(ihtiyac_adi, 0) > self.kaynaklar.get(kaynak_adi, 0):
                return False
        return True

    def acil_atandi_mi(self) -> bool:
        """Acil vaka kaynak aldı mı?"""
        return any(oyuncu == MAX for oyuncu, _ in self.atananlar)

    def _atanabilir_vakalar(self, oyuncu: str) -> list:
        """Verilen oyuncunun şu an kaynak ayırabileceği vakalar."""
        if oyuncu == MAX:
            if self.acil_vaka is None or self.acil_atandi_mi():
                return []
            if self.kaynak_yeterli_mi(self.acil_vaka["kaynak_ihtiyaci"]):
                return [self.acil_vaka]
            return []
        return [v for v in self.planli_vakalar if self.kaynak_yeterli_mi(v["kaynak_ihtiyaci"])]

    def _vaka_bul(self, vaka_id: str):
        """Sırası gelen oyuncunun vakaları arasında id'ye göre vaka bulur."""
        for vaka in self._atanabilir_vakalar(self.sira):
            if vaka["vaka_id"] == vaka_id:
                return vaka
        return None

    # ----- AIMA oyun fonksiyonları -----

    def hamleler(self) -> list:
        """Sırası gelen oyuncunun yapabileceği geçerli hamleleri döndürür.

        Hamle, kaynak verilecek vakanın id'sidir (ör. "H001", "P001")
        ya da pas geçmek için "BEKLE".
        """
        if self.terminal_mi():
            return []
        liste = [vaka["vaka_id"] for vaka in self._atanabilir_vakalar(self.sira)]
        liste.append(BEKLE)
        return liste

    def uygula(self, hamle) -> "OyunDurumu":
        """Hamleyi uygulayıp yeni oyun durumunu döndürür (mevcut durum değişmez)."""
        yeni_kaynaklar = dict(self.kaynaklar)
        yeni_planli = list(self.planli_vakalar)
        yeni_atananlar = list(self.atananlar)

        if hamle == BEKLE:
            bekle = True
        else:
            vaka = self._vaka_bul(hamle)
            if vaka is None:
                raise ValueError(f"Geçersiz hamle: {hamle}")
            # Kaynakları düş
            for ihtiyac_adi, kaynak_adi in KAYNAK_ESLEME.items():
                yeni_kaynaklar[kaynak_adi] -= vaka["kaynak_ihtiyaci"].get(ihtiyac_adi, 0)
            yeni_atananlar.append((self.sira, vaka))
            if self.sira == MIN:
                yeni_planli = [v for v in yeni_planli if v["vaka_id"] != hamle]
            bekle = False

        sonraki = MIN if self.sira == MAX else MAX
        return OyunDurumu(
            kaynaklar=yeni_kaynaklar,
            acil_vaka=self.acil_vaka,
            planli_vakalar=yeni_planli,
            sira=sonraki,
            atananlar=yeni_atananlar,
            son_hamle_bekle=bekle,
            iki_bekle=bekle and self.son_hamle_bekle,
        )

    def terminal_mi(self) -> bool:
        """Durumun oyun sonu olup olmadığını döndürür.

        Oyun biter: iki oyuncu art arda BEKLE dediyse ya da
        hiçbir oyuncunun kaynak ayırabileceği vaka kalmadıysa.
        """
        if self.iki_bekle:
            return True
        return not self._atanabilir_vakalar(MAX) and not self._atanabilir_vakalar(MIN)

    def fayda(self) -> float:
        """Oyun sonu skoru (UTILITY).

        skor = (acil vaka kaynak aldıysa aciliyet_puani)
               - (kaynak alan planlı vakaların oncelik_puani toplamı)
        MAX bu skoru büyütmek, MIN küçültmek ister.
        """
        skor = 0.0
        for oyuncu, vaka in self.atananlar:
            if oyuncu == MAX:
                skor += vaka["aciliyet_puani"]
            else:
                skor -= vaka["oncelik_puani"]
        return skor

    def degerlendir(self) -> float:
        """Derinlik sınırında, oyun bitmemişse kullanılan tahmini değer.

        Gerçekleşen atamalara, her tarafın yapabileceği bir sonraki
        en değerli atamanın yarısını ekler veya çıkarır.
        """
        acil_firsat = max(
            (vaka["aciliyet_puani"] for vaka in self._atanabilir_vakalar(MAX)),
            default=0.0,
        )
        planli_firsat = max(
            (vaka["oncelik_puani"] for vaka in self._atanabilir_vakalar(MIN)),
            default=0.0,
        )
        return self.fayda() + 0.5 * (acil_firsat - planli_firsat)


def acil_vaka_olustur(
    vaka_id: str, aciliyet_puani: float, kaynak_ihtiyaci: dict, onerilen_birim: str = None
) -> dict:
    """Modül 4 ve 5 çıktılarından acil vaka sözlüğü oluşturur."""
    return {
        "vaka_id": vaka_id,
        "aciliyet_puani": float(aciliyet_puani),
        "kaynak_ihtiyaci": dict(kaynak_ihtiyaci),
        "onerilen_birim": onerilen_birim,
    }


def baslangic_durumu(
    kaynaklar: dict, acil_vaka: dict = None, planli_vakalar: list = None
) -> "OyunDurumu":
    """Kaynak sözlüğünden başlangıç oyun durumunu oluşturur (ilk hamle MAX'ta)."""
    dogrula_kaynaklar(kaynaklar)
    if planli_vakalar:
        dogrula_planli_vakalar(planli_vakalar)
    return OyunDurumu(kaynaklar, acil_vaka=acil_vaka, planli_vakalar=planli_vakalar, sira=MAX)


def dosyadan_baslangic_durumu(
    acil_vaka: dict, kaynak_yolu=VARSAYILAN_KAYNAK_YOLU, vaka_yolu=VARSAYILAN_VAKA_YOLU
) -> "OyunDurumu":
    """data/kaynaklar JSON dosyalarını json_oku() ile okuyup başlangıç durumu kurar."""
    kaynaklar = json_oku(str(kaynak_yolu))
    planli_vakalar = json_oku(str(vaka_yolu))
    return baslangic_durumu(kaynaklar, acil_vaka=acil_vaka, planli_vakalar=planli_vakalar)
