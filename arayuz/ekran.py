"""
ekran.py
--------
Tüm ekranların atası olan soyut Ekran sınıfı.

ÇOK BİÇİMLİLİK: Uygulama sınıfı hangi ekranda olduğunu bilmez. Her karede
sadece ekran.olay_isle(), ekran.guncelle() ve ekran.ciz() çağırır;
her ekran bunları kendi bildiği gibi yapar.
"""

from abc import ABC, abstractmethod

import pygame

from arayuz import varliklar as V
from arayuz.bilesenler import metin_ciz

GENISLIK, YUKSEKLIK = 1280, 720


class Ekran(ABC):
    IMLEC_GORUNUR = True

    def __init__(self, uygulama):
        self.uygulama = uygulama

    def imlec_gorunur_mu(self):
        return self.IMLEC_GORUNUR

    @abstractmethod
    def olay_isle(self, olay):
        pass

    @abstractmethod
    def guncelle(self, dt):
        pass

    @abstractmethod
    def ciz(self, yuzey):
        pass

    def baslik_ciz(self, yuzey, metin, y=34):
        font = V.yazi_tipi(46, kalin=True, baslik=True)
        metin_ciz(yuzey, metin, font, V.ALTIN, (GENISLIK // 2, y), "orta")
        w = font.size(metin)[0] // 2 + 40
        for yon in (-1, 1):
            x1 = GENISLIK // 2 + yon * w
            pygame.draw.line(yuzey, V.ALTIN_KOYU, (x1, y + 30), (x1 + yon * 120, y + 30), 2)
            pygame.draw.circle(yuzey, V.ALTIN, (x1 + yon * 128, y + 30), 4)
