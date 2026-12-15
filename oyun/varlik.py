"""
varlik.py
---------
Haritada konumu olan HER ŞEYİN (kahraman, düşman, mermi, ganimet, yoldaş)
ortak atası olan soyut Varlik sınıfı.

  - SOYUTLAMA : guncelle() soyut metottur; her varlık her karede
                ne yapacağını kendisi belirler.
  - ÇOK BİÇİMLİLİK : Dunya sınıfı tüm varlıklar için sadece
                     varlik.guncelle(dt, dunya) çağırır.
"""

import math
from abc import ABC, abstractmethod


class Varlik(ABC):
    YARICAP = 16          # çarpışma dairesinin yarıçapı (piksel)

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.silinecek = False

    @abstractmethod
    def guncelle(self, dt, dunya):
        pass

    # ---------- geometri yardımcıları ----------
    def mesafe(self, diger):
        return math.hypot(diger.x - self.x, diger.y - self.y)

    def yon(self, diger):
        """Bu varlıktan diğerine doğru birim vektör."""
        dx, dy = diger.x - self.x, diger.y - self.y
        uzunluk = math.hypot(dx, dy) or 1.0
        return dx / uzunluk, dy / uzunluk

    def aci(self, diger):
        return math.atan2(diger.y - self.y, diger.x - self.x)

    def carpisiyor_mu(self, diger):
        return self.mesafe(diger) < self.YARICAP + diger.YARICAP
