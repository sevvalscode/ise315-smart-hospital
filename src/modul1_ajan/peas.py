"""Ajan mimarisi: PEAS tabloları ve ortam karakterizasyonu."""


def acil_koordinator_peas() -> dict:
    """Acil Müdahale Koordinatörü ajanının PEAS tablosunu döndürür."""
    return {
        "ajan_adi": "Acil Müdahale Koordinatörü",
        "P": [
            "Acil vakaya uygun ve zamanında müdahale edilmesi",
            "Hastanın doğru tıbbi birime yönlendirilmesi",
            "Sedye, ilaç, yatak ve sağlık ekibi kaynaklarının uygun kullanılması",
            "Bekleme ve müdahale süresinin azaltılması",
        ],
        "E": [
            "Hastane yerleşkesi ve birimleri",
            "Hastalar ve hasta yakınları",
            "Doktorlar, hemşireler ve diğer sağlık çalışanları",
            "Sedye/ilaç robotları ve diğer hastane ajanları",
            "Yatak, ameliyathane, ilaç ve ekip kaynakları",
        ],
        "A": [
            "Acil durum önceliğini belirlemek",
            "Hastayı uygun birime yönlendirmek",
            "Robotlara taşıma veya malzeme ulaştırma görevi vermek",
            "Uygun yatak ve sağlık ekibi kaynağını ayırmak",
            "Yeni hasta ve kaynak bilgilerine göre planı güncellemek",
        ],
        "S": [
            "Hasta kayıtları ve yaşamsal bulgular",
            "Tıbbi karar destek ve triyaj sonuçları",
            "Birimlerin doluluk ve uygunluk bilgileri",
            "Personel ve robotların konum/durum bilgileri",
            "Hastane grafı ve rota maliyetleri",
        ],
    }


def sedye_robotu_peas() -> dict:
    """Sedye/İlaç Robotu ajanının PEAS tablosunu döndürür."""
    return {
        "ajan_adi": "Sedye/İlaç Robotu",
        "P": [
            "Hastayı veya gerekli tıbbi malzemeyi doğru noktaya ulaştırmak",
            "Güvenli ve çarpışmasız hareket etmek",
            "Görevi mümkün olan düşük rota maliyetiyle tamamlamak",
            "Engel veya rota değişikliğinde güvenli biçimde yeniden planlamak",
        ],
        "E": [
            "Hastane koridorları, odaları ve blokları",
            "Asansörler ve merdiven bağlantıları",
            "Hastalar, personel ve ziyaretçiler",
            "Diğer mobil robotlar ve hareketli engeller",
            "Şarj ve teslim noktaları",
        ],
        "A": [
            "Koridorlarda ilerlemek ve yön değiştirmek",
            "Asansör/merdiven geçişini kullanmak",
            "Hastayı veya malzemeyi almak ve teslim etmek",
            "Engelden kaçınmak veya durmak",
            "Yeni rota istemek ve görev durumunu bildirmek",
        ],
        "S": [
            "Anlık konum, kat ve yön bilgisi",
            "Harita düğümleri ve bağlantı maliyetleri",
            "Sensörlerden algılanan engeller ve koridor yoğunluğu",
            "Hedef birim ve görev bilgisi",
            "Batarya ve robot çalışma durumu",
        ],
    }


def ortam_ozellikleri() -> dict:
    """Hastane ortamının temel yapay zekâ ortamı özelliklerini döndürür."""
    return {
        "gozlemlenebilirlik": "kismen_gozlemlenebilir",
        "determinizm": "stokastik",
        "epizodiklik": "ardisik",
        "dinamizm": "dinamik",
        "ajan_sayisi": "coklu_ajan",
    }
