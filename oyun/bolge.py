"""
bolge.py
--------
PUBG'deki gibi zamanla daralan güvenli bölge.
Bölgenin dışında kalan kahraman her saniye hasar alır.
"""

import math


class GuvenliBolge:
    # (bekleme süresi, hedef yarıçap, daralma süresi, dışarıdaki saniyelik hasar)
    EVRELER = [(25, 760, 18, 5), (18, 430, 15, 9), (15, 260, 12, 14)]

    def __init__(self, x, y, baslangic_yaricap):
        self.x, self.y = x, y
        self.__yaricap = float(baslangic_yaricap)
        self.__evre = 0
        self.__sayac = self.EVRELER[0][0]
        self.__daraliyor = False
        self.__baslangic = self.__yaricap
        self.hasar_sayaci = 0.0

    @property
    def yaricap(self):
        return self.__yaricap

    @property
    def daraliyor_mu(self):
        return self.__daraliyor

    @property
    def kalan_sure(self):
        return max(0.0, self.__sayac)

    @property
    def bitti_mi(self):
        return self.__evre >= len(self.EVRELER)

    @property
    def hedef_yaricap(self):
        if self.bitti_mi:
            return self.__yaricap
        return self.EVRELER[self.__evre][1]

    @property
    def saniyelik_hasar(self):
        return self.EVRELER[min(self.__evre, len(self.EVRELER) - 1)][3]

    def icinde_mi(self, x, y):
        return math.hypot(x - self.x, y - self.y) <= self.__yaricap

    def guncelle(self, dt, dunya):
        if self.bitti_mi:
            return
        bekle, hedef, sure, _ = self.EVRELER[self.__evre]
        self.__sayac -= dt
        if not self.__daraliyor and self.__sayac <= 0:
            self.__daraliyor = True
            self.__sayac = sure
            self.__baslangic = self.__yaricap
            dunya.olay("bolge_daraliyor")
        elif self.__daraliyor:
            oran = 1 - max(0.0, self.__sayac) / sure
            self.__yaricap = self.__baslangic + (hedef - self.__baslangic) * oran
            if self.__sayac <= 0:
                self.__daraliyor = False
                self.__evre += 1
                if not self.bitti_mi:
                    self.__sayac = self.EVRELER[self.__evre][0]
