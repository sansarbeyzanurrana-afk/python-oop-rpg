"""
yoldaslar.py
------------
Kahramanın peşinden gelen ve ona yardım eden yoldaşlar.

    Varlik (soyut)
      └── Yoldas (soyut)
            ├── Kurt    -> en yakın düşmana koşup ısırır
            ├── Peri    -> kahramanın etrafında uçar, canını yeniler
            └── Baykus  -> etrafında süzülür, cephane getirir

  - SOYUTLAMA      : _davran() soyut metottur.
  - ÇOK BİÇİMLİLİK : Dunya sadece yoldas.guncelle() çağırır.
"""

import math
from abc import abstractmethod

from oyun.varlik import Varlik


class Yoldas(Varlik):
    GORUNEN_AD = "Yoldaş"
    ACIKLAMA = ""
    ROZET = ""
    YARICAP = 12

    def __init__(self, isim):
        super().__init__(0, 0)
        self.isim = isim
        self.sahip = None
        self.sola_bakiyor = False
        self._zaman = 0.0
        self._sayac = 0.0

    def sahibe_bagla(self, kahraman):
        self.sahip = kahraman
        self.x, self.y = kahraman.x - 50, kahraman.y + 10

    def _yaklas(self, hx, hy, hiz, dt):
        dx, dy = hx - self.x, hy - self.y
        mesafe = math.hypot(dx, dy)
        if mesafe > 2:
            adim = min(mesafe, hiz * dt)
            self.x += dx / mesafe * adim
            self.y += dy / mesafe * adim
            if abs(dx) > 3:
                self.sola_bakiyor = dx < 0

    def guncelle(self, dt, dunya):
        if not self.sahip or not self.sahip.hayatta_mi:
            return
        self._zaman += dt
        self._sayac = max(0.0, self._sayac - dt)
        self._davran(dt, dunya)                         # ÇOK BİÇİMLİLİK

    @abstractmethod
    def _davran(self, dt, dunya):
        pass

    def __str__(self):
        return f"{self.isim} ({self.GORUNEN_AD})"


class Kurt(Yoldas):
    GORUNEN_AD = "Kurt"
    ACIKLAMA = "Yakındaki düşmanlara koşup ısırır."
    ROZET = "SALDIRI"

    def _davran(self, dt, dunya):
        hedef = None
        en_yakin = 380
        for d in dunya.dusmanlar:
            if d.hayatta_mi and self.sahip.mesafe(d) < 450:
                m = self.mesafe(d)
                if m < en_yakin:
                    hedef, en_yakin = d, m
        if hedef:
            self._yaklas(hedef.x, hedef.y, 330, dt)
            if self.mesafe(hedef) < hedef.YARICAP + 18 and self._sayac <= 0:
                self._sayac = 0.7
                dunya.dusmana_hasar_ver(hedef, 14, "Kurt")
                dunya.olay("isirik", x=hedef.x, y=hedef.y)
        else:
            yan = -1 if self.sahip.sola_bakiyor else 1
            self._yaklas(self.sahip.x - 55 * yan, self.sahip.y + 18, 300, dt)


class Peri(Yoldas):
    GORUNEN_AD = "Peri"
    ACIKLAMA = "Etrafında uçar, canını sürekli yeniler."
    ROZET = "İYİLEŞTİRME"

    def _davran(self, dt, dunya):
        aci = self._zaman * 2.2
        self._yaklas(self.sahip.x + math.cos(aci) * 55, self.sahip.y - 30 + math.sin(aci) * 25, 500, dt)
        if self._sayac <= 0:
            self._sayac = 1.6
            iyilesen = self.sahip.iyiles(5)
            if iyilesen:
                dunya.olay("iyilesme", x=self.sahip.x, y=self.sahip.y, miktar=iyilesen)


class Baykus(Yoldas):
    GORUNEN_AD = "Baykuş"
    ACIKLAMA = "Etrafında süzülür, düzenli olarak cephane getirir."
    ROZET = "CEPHANE"

    def __init__(self, isim):
        super().__init__(isim)
        self._sayac = 6.0

    def _davran(self, dt, dunya):
        aci = self._zaman * 1.4
        self._yaklas(self.sahip.x + math.cos(aci) * 75, self.sahip.y - 40 + math.sin(aci) * 35, 450, dt)
        if self._sayac <= 0:
            self._sayac = 6.0
            self.sahip.cephane_ekle(0.5)
            dunya.olay("cephane_getirdi", x=self.x, y=self.y)


YOLDAS_SINIFLARI = [Kurt, Peri, Baykus]
