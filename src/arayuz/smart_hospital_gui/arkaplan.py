"""Hesaplamaları arka planda çalıştırıp sonuçları Tk ana iş parçacığına taşır.

Tkinter iş parçacığı güvenli değildir: işçi iş parçacığı yalnızca hesap yapar,
arayüz güncellemeleri kuyruk üzerinden ana döngüde (after) uygulanır.
Tek işçi kullanılır: Minimax'ın modül düzeyindeki düğüm sayacı eşzamanlı
çağrılarla bozulmasın diye tüm hesaplar sıraya girer. İşçi daemon iş
parçacığıdır; pencere kapanınca süren bir hesap süreci açık tutmaz.
"""

from __future__ import annotations

import queue
import threading
import traceback

YOKLAMA_MS = 40


class ArkaplanIsci:
    def __init__(self, kok, mesgul_bildirimi=None):
        self.kok = kok
        self._isler: queue.Queue = queue.Queue()
        self._kuyruk: queue.Queue = queue.Queue()
        self._bekleyen = 0
        self._mesgul_bildirimi = mesgul_bildirimi
        self._kapali = False
        self._is_parcacigi = threading.Thread(target=self._dongu, name="hesap", daemon=True)
        self._is_parcacigi.start()
        self._yokla()

    @property
    def mesgul(self) -> bool:
        return self._bekleyen > 0

    def calistir(self, fn, *args, basarili=None, hata=None, **kwargs) -> None:
        """fn(*args, **kwargs) işçide çalışır; sonuç basarili(sonuc) ile ana döngüde işlenir.

        Hata olursa hata(istisna, iz_metni) ana döngüde çağrılır.
        """
        if self._kapali:
            return
        self._bekleyen += 1
        self._bildir()
        self._isler.put((fn, args, kwargs, basarili, hata))

    def ana_dongude(self, geri_cagri, *args):
        """İşçi iş parçacığından güvenle bir arayüz güncellemesi ister."""
        self._kuyruk.put((geri_cagri, args))

    def _dongu(self):
        while True:
            is_ = self._isler.get()
            if is_ is None:
                return
            fn, args, kwargs, basarili, hata = is_
            try:
                sonuc = fn(*args, **kwargs)
            except Exception as h:  # hata ana döngüde gösterilir
                self._kuyruk.put((self._tamamlandi, (hata, h, traceback.format_exc(), True)))
            else:
                self._kuyruk.put((self._tamamlandi, (basarili, sonuc, None, False)))

    def _tamamlandi(self, geri_cagri, deger, iz, hatali):
        self._bekleyen -= 1
        self._bildir()
        if geri_cagri is None:
            if hatali:
                print(iz)
            return
        if hatali:
            geri_cagri(deger, iz)
        else:
            geri_cagri(deger)

    def _bildir(self):
        if self._mesgul_bildirimi:
            self._mesgul_bildirimi(self.mesgul)

    def bosalt(self) -> None:
        while True:
            try:
                fn, args = self._kuyruk.get_nowait()
            except queue.Empty:
                return
            try:
                fn(*args)
            except Exception:
                traceback.print_exc()

    def _yokla(self):
        if self._kapali:
            return
        self.bosalt()
        self._yoklama = self.kok.after(YOKLAMA_MS, self._yokla)

    def kapat(self):
        self._kapali = True
        self.kok.after_cancel(self._yoklama)
        self._isler.put(None)
