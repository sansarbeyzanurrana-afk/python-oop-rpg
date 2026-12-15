"""
ganimetler.py
-------------
Yerde duran, toplanabilen eşyalar.

    Varlik (soyut)
      └── Ganimet (soyut)
            ├── CanIksiri       -> çantaya iksir ekler
            ├── CephaneKutusu   -> tüm silahlara cephane
            ├── ZirhYelegi      -> zırh puanı
            └── SilahGanimeti   -> yerdeki silah (E tuşu ile alınır)

  - SOYUTLAMA      : topla() soyut metottur.
  - ÇOK BİÇİMLİLİK : Dunya sadece ganimet.topla(kahraman, dunya) çağırır.
"""

import math
from abc import abstractmethod

from oyun.varlik import Varlik


class Ganimet(Varlik):
    YARICAP = 20
    OTOMATIK = True          # üstünden geçince kendiliğinden alınır mı?
    AD = "Ganimet"
    RENK = (255, 255, 255)

    def __init__(self, x, y):
        super().__init__(x, y)
        self.zaman = 0.0

    def guncelle(self, dt, dunya):
        self.zaman += dt

    def alinabilir_mi(self, kahraman):
        return True

    @abstractmethod
    def topla(self, kahraman, dunya):
        """Eşyayı kahramana verir, ekranda gösterilecek mesajı döndürür."""
        pass


class CanIksiri(Ganimet):
    AD = "Can İksiri"
    RENK = (230, 60, 70)

    def alinabilir_mi(self, kahraman):
        return kahraman.iksir < kahraman.MAX_IKSIR

    def topla(self, kahraman, dunya):
        kahraman.iksir += 1
        return "+1 Can İksiri"


class CephaneKutusu(Ganimet):
    AD = "Cephane Kutusu"
    RENK = (240, 200, 80)

    def topla(self, kahraman, dunya):
        kahraman.cephane_ekle(1.5)
        return "+Cephane"


class ZirhYelegi(Ganimet):
    AD = "Zırh Yeleği"
    RENK = (90, 150, 240)

    def alinabilir_mi(self, kahraman):
        return kahraman.zirh < kahraman.MAX_ZIRH

    def topla(self, kahraman, dunya):
        eklenen = kahraman.zirh_ekle(50)
        return f"+{int(eklenen)} Zırh"


class SilahGanimeti(Ganimet):
    OTOMATIK = False
    YARICAP = 26

    def __init__(self, x, y, silah):
        super().__init__(x, y)
        self.silah = silah
        self.AD = silah.AD
        self.RENK = silah.RENK

    def topla(self, kahraman, dunya):                     # ÇOK BİÇİMLİLİK
        birakilan = kahraman.silah_al(self.silah)
        if birakilan:
            aci = self.zaman * 3
            dunya.ganimet_ekle(SilahGanimeti(self.x + math.cos(aci) * 40, self.y + math.sin(aci) * 40, birakilan))
        return f"{self.silah.AD} alındı"
