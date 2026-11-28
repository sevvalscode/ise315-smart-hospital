"""Hastane yerleşkesinin durum uzayı grafını (G = (V, E)) temsil eder."""

from pathlib import Path

from src.ortak.sozlesme import dogrula_harita
from src.ortak.veri_io import json_oku


class HastaneGrafi:
    """Ağırlıklı, yönlü/yönsüz bağlantıları destekleyen hastane grafı.

    Komşular (hedef_dugum, maliyet) ikilileri olarak saklanır. Düğüm
    metaverisi kat, blok, birim ve koordinat bilgilerini korur.
    """

    def __init__(self, dugumler: dict, kenarlar: list):
        if not isinstance(dugumler, dict) or not dugumler:
            raise ValueError("dugumler boş olmayan bir sözlük olmalıdır.")
        if not isinstance(kenarlar, list):
            raise ValueError("kenarlar bir liste olmalıdır.")

        self.dugumler = {ad: dict(bilgi) for ad, bilgi in dugumler.items()}
        self.kenarlar = [dict(kenar) for kenar in kenarlar]
        self.komsuluk = {ad: [] for ad in self.dugumler}

        for sira, kenar in enumerate(self.kenarlar):
            try:
                kaynak = kenar["kaynak"]
                hedef = kenar["hedef"]
                maliyet = kenar["maliyet"]
                yonlu = kenar["yonlu"]
            except (KeyError, TypeError) as hata:
                raise ValueError(f"{sira}. kenar kaynak/hedef/maliyet/yonlu alanlarını içermelidir.") from hata

            if kaynak not in self.dugumler or hedef not in self.dugumler:
                raise ValueError(f"{sira}. kenarın kaynak ve hedefi graf düğümlerinde bulunmalıdır.")
            if not isinstance(maliyet, (int, float)) or isinstance(maliyet, bool) or maliyet <= 0:
                raise ValueError(f"{sira}. kenarın maliyeti pozitif bir sayı olmalıdır.")
            if not isinstance(yonlu, bool):
                raise ValueError(f"{sira}. kenarın 'yonlu' alanı true/false olmalıdır.")

            self.komsuluk[kaynak].append((hedef, maliyet))
            if not yonlu:
                self.komsuluk[hedef].append((kaynak, maliyet))

    def komsular(self, dugum: str) -> list:
        """Bir düğümün komşularını ve geçiş maliyetlerini döndürür."""
        if dugum not in self.komsuluk:
            raise KeyError(f"Graf içinde '{dugum}' adlı düğüm bulunamadı.")
        return list(self.komsuluk[dugum])

    def koordinatlar(self) -> dict:
        """Arayüz/heuristik kullanım için düğüm konum metaverisini döndürür."""
        return {
            ad: {
                "x": bilgi["x"],
                "y": bilgi["y"],
                "kat": bilgi["kat"],
                "blok": bilgi["blok"],
                "birim": bilgi["birim"],
            }
            for ad, bilgi in self.dugumler.items()
        }

    def dugum_bilgisi(self, dugum: str) -> dict:
        """Bir düğümün tüm tanımlayıcı bilgilerini döndürür."""
        if dugum not in self.dugumler:
            raise KeyError(f"Graf içinde '{dugum}' adlı düğüm bulunamadı.")
        return dict(self.dugumler[dugum])


def graf_yukle(dosya_yolu: str) -> HastaneGrafi:
    """JSON dosyasını ortak okuyucu ve veri sözleşmesiyle doğrulayarak yükler."""
    veri = json_oku(str(Path(dosya_yolu)))
    dogrula_harita(veri)
    return HastaneGrafi(veri["dugumler"], veri["kenarlar"])
