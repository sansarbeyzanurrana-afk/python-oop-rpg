"""
etkiler.py
----------
Karakterlere bir süreliğine yapışan durum etkileri (donma, yanma, zehir).

Kalıtım ağacı:
    DurumEtkisi (soyut)
      ├── Yavaslama   -> Buz Asası: hareketi yavaşlatır, hasar vermez
      ├── Yanma       -> Ejderha Tüfeği: kısa sürede çok hasar verir
      └── Zehir       -> Goblin Şamanı: uzun sürede az hasar verir ve biraz yavaşlatır

  - SOYUTLAMA      : _tik() soyut metottur; DurumEtkisi'nden nesne oluşturulamaz.
  - KAPSÜLLEME     : Kalan süre (__kalan) ve tik sayacı (__tik_sayaci) gizlidir.
                     Süre yalnızca guncelle() ve yenile() ile değişir.
  - ÇOK BİÇİMLİLİK : Karakter, üzerindeki her etki için sadece etki.guncelle()
                     çağırır; yanma yakar, zehir zehirler, yavaşlama hiçbir şey
                     yapmaz ama hiz_carpani() ile karakteri yavaşlatır.
"""

from abc import ABC, abstractmethod


class DurumEtkisi(ABC):
    AD = "Etki"
    RENK = (255, 255, 255)        # arayüzdeki parıltı rengi
    TIK_ARALIGI = 0.5             # _tik() kaç saniyede bir çağrılsın

    def __init__(self, sure):
        self.__kalan = float(sure)
        self.__tik_sayaci = self.TIK_ARALIGI

    # ---------- KAPSÜLLEME ----------
    @property
    def kalan(self):
        return self.__kalan

    @property
    def bitti_mi(self):
        return self.__kalan <= 0

    def yenile(self, yeni):
        """Aynı türden yeni bir etki gelince süreyi uzatır (üst üste binmez)."""
        self.__kalan = max(self.__kalan, yeni.kalan)

    def hiz_carpani(self):
        """Karakterin hızı bu sayıyla çarpılır. Varsayılan: etkilemez."""
        return 1.0

    def guncelle(self, dt, hedef, dunya):
        self.__kalan -= dt
        self.__tik_sayaci -= dt
        while self.__tik_sayaci <= 0 and hedef.hayatta_mi:
            self.__tik_sayaci += self.TIK_ARALIGI
            self._tik(hedef, dunya)                       # ÇOK BİÇİMLİLİK

    @abstractmethod
    def _tik(self, hedef, dunya):
        """Her TIK_ARALIGI saniyede bir ne olacağını alt sınıf belirler."""


class Yavaslama(DurumEtkisi):
    AD = "Donma"
    RENK = (140, 210, 255)
    CARPAN = 0.45

    def hiz_carpani(self):                                # METOT EZME
        return self.CARPAN

    def _tik(self, hedef, dunya):
        pass                                              # hasar vermez


class Yanma(DurumEtkisi):
    AD = "Yanma"
    RENK = (255, 130, 40)
    TIK_ARALIGI = 0.4
    TIK_HASARI = 4

    def _tik(self, hedef, dunya):
        dunya.etki_hasari_ver(hedef, self.TIK_HASARI, "Yanma")


class Zehir(DurumEtkisi):
    AD = "Zehir"
    RENK = (130, 230, 90)
    TIK_ARALIGI = 0.75
    TIK_HASARI = 3

    def hiz_carpani(self):                                # METOT EZME
        return 0.8

    def _tik(self, hedef, dunya):
        dunya.etki_hasari_ver(hedef, self.TIK_HASARI, "Zehir")
