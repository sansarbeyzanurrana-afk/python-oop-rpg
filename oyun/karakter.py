"""
karakter.py
-----------
Oyundaki tüm canlıların (kahramanlar ve düşmanlar) ortak atası olan
SOYUT Karakter sınıfı.

Kullanılan OOP ilkeleri:
  - SOYUTLAMA  : Karakter bir ABC (Abstract Base Class) sınıfıdır.
                 saldir() metodu soyuttur; her alt sınıf kendi saldırısını
                 yazmak ZORUNDADIR. Karakter sınıfından doğrudan nesne
                 oluşturulamaz.
  - KAPSÜLLEME : Can değeri __can (özel / private) olarak saklanır.
                 Dışarıdan doğrudan değiştirilemez; sadece hasar_al() ve
                 iyiles() metotlarıyla kontrollü şekilde değişir.
                 Böylece can asla 0'ın altına veya max_can'in üstüne çıkamaz.
"""

from abc import ABC, abstractmethod


class Karakter(ABC):
    GORUNEN_AD = "Karakter"      # ekranda gösterilecek Türkçe sınıf adı

    def __init__(self, isim, max_can, saldiri_gucu, savunma):
        self._isim = isim                  # korumalı (protected)
        self._saldiri_gucu = saldiri_gucu
        self._savunma = savunma
        self.__max_can = max_can           # özel (private)
        self.__can = max_can               # özel (private)

    # ---------- KAPSÜLLEME: sadece okunabilir özellikler (getter) ----------
    @property
    def isim(self):
        return self._isim

    @property
    def can(self):
        return self.__can

    @property
    def max_can(self):
        return self.__max_can

    @property
    def saldiri_gucu(self):
        return self._saldiri_gucu

    @property
    def savunma(self):
        return self._savunma

    @property
    def hayatta_mi(self):
        return self.__can > 0

    # ---------- Canı değiştirmenin TEK güvenli yolu ----------
    def hasar_al(self, miktar):
        """Savunmayı düşüp hasarı uygular. Can 0'ın altına inmez."""
        gercek_hasar = max(1, miktar - self._savunma)
        self.__can = max(0, self.__can - gercek_hasar)
        return gercek_hasar

    def iyiles(self, miktar):
        """Canı artırır ama max_can'i aşmaz. Gerçekte iyileşen miktarı döndürür."""
        onceki = self.__can
        self.__can = min(self.__max_can, self.__can + miktar)
        return self.__can - onceki

    def _guclen(self, ek_can, ek_saldiri, ek_savunma):
        """Seviye atlarken alt sınıfların kullandığı korumalı metot."""
        self.__max_can += ek_can
        self.__can = self.__max_can        # seviye atlayınca can dolar
        self._saldiri_gucu += ek_saldiri
        self._savunma += ek_savunma

    # ---------- SOYUTLAMA: alt sınıflar bunu yazmak zorunda ----------
    @abstractmethod
    def saldir(self, hedef):
        """Hedefe saldırır. Her karakter türü farklı saldırır (ÇOK BİÇİMLİLİK)."""
        pass

    def __str__(self):
        return f"{self._isim} ({self.GORUNEN_AD})"
