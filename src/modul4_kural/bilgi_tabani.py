"""Kural tabanını (olgular ve IF-THEN kuralları) yükler ve yönetir."""

from src.ortak.sozlesme import dogrula_hastalar, dogrula_kurallar
from src.ortak.veri_io import json_oku


def kurallari_yukle(dosya_yolu: str) -> list:
    # kurallari ortak okuyucuyla alip sozlesmeye gore kontrol et
    kurallar = json_oku(dosya_yolu)
    dogrula_kurallar(kurallar)
    return kurallar


def hastalari_yukle(dosya_yolu: str) -> list:
    # ornek hastalari yukleyip eksik alan var mi kontrol et
    hastalar = json_oku(dosya_yolu)
    dogrula_hastalar(hastalar)
    return hastalar


def alan_degeri_al(olgular: dict, alan: str):
    # once ana sozluge bak, yoksa tahlil alt sozlugunun icine bak
    if alan in olgular:
        return olgular[alan]
    tahlil = olgular.get("tahlil")
    if isinstance(tahlil, dict) and alan in tahlil:
        return tahlil[alan]
    return None


def kosul_saglandi_mi(kosul: dict, olgular: dict) -> bool:
    deger = alan_degeri_al(olgular, kosul["alan"])
    op = kosul["operator"]
    hedef = kosul["deger"]

    # olcum yapilmadiysa (None) hata vermesin, kosul tutmadi say
    if deger is None:
        return False

    if op == "==":
        return deger == hedef
    elif op == "!=":
        return deger != hedef
    elif op == ">":
        return deger > hedef
    elif op == ">=":
        return deger >= hedef
    elif op == "<":
        return deger < hedef
    elif op == "<=":
        return deger <= hedef
    return False


def kural_uyuyor_mu(kural: dict, olgular: dict) -> bool:
    # AND ise hepsi tutmali, OR ise en az biri tutsa yeter
    birlestirme = kural["kosul_birlestirme"]
    kosullar = kural["kosullar"]

    if birlestirme == "AND":
        for kosul in kosullar:
            if not kosul_saglandi_mi(kosul, olgular):
                return False
        return True

    if birlestirme == "OR":
        for kosul in kosullar:
            if kosul_saglandi_mi(kosul, olgular):
                return True
        return False

    return False


def kural_sirasi(kural: dict) -> tuple:
    # oncelik 1 en yuksek; esitse daha cok kosulu olan (en ozel) kural one gecer
    return (kural["oncelik"], -len(kural["kosullar"]), kural["kural_id"])


def cakisma_coz(kurallar: list) -> list:
    # ayni anda tetiklenen kurallari oncelik ve ozgulluk sirasina gore diz
    return sorted(kurallar, key=kural_sirasi)


def eslesen_kurallar(kurallar: list, olgular: dict) -> list:
    # hastaya uyan kurallari topla ve cakisma cozumuyle sirala
    eslesenler = []
    for kural in kurallar:
        if kural_uyuyor_mu(kural, olgular):
            eslesenler.append(kural)
    return cakisma_coz(eslesenler)
