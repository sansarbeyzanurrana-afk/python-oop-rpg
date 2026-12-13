"""
yoldaslar.py
------------
Kahramanın yanında savaşan evcil hayvan yoldaşlar.

  - SOYUTLAMA      : Yoldas soyut bir sınıftır, yardim_et() soyut metottur.
  - KALITIM        : Kurt, Peri ve Baykus, Yoldas'tan türer.
  - ÇOK BİÇİMLİLİK : Savaş sırasında sadece yoldas.yardim_et() çağrılır;
                     Kurt saldırır, Peri iyileştirir, Baykuş mana getirir.
"""

import random
from abc import ABC, abstractmethod

from oyun.gunluk import yaz


class Yoldas(ABC):
    GORUNEN_AD = "Yoldaş"
    ACIKLAMA = ""

    def __init__(self, isim):
        self.isim = isim

    @abstractmethod
    def yardim_et(self, sahip, dusman):
        pass

    def __str__(self):
        return f"{self.isim} ({self.GORUNEN_AD})"


class Kurt(Yoldas):
    GORUNEN_AD = "Kurt"
    ACIKLAMA = "Her tur düşmanı ısırır."

    def yardim_et(self, sahip, dusman):
        gercek = dusman.hasar_al(random.randint(8, 13))
        yaz(f"Kurdun {self.isim} düşmanı ısırdı! {dusman.isim} {gercek} hasar aldı.")


class Peri(Yoldas):
    GORUNEN_AD = "Peri"
    ACIKLAMA = "Her tur seni biraz iyileştirir."

    def yardim_et(self, sahip, dusman):
        iyilesen = sahip.iyiles(random.randint(4, 7))
        if iyilesen > 0:
            yaz(f"Perin {self.isim} sana ışık saçtı. +{iyilesen} can.", "iyi")


class Baykus(Yoldas):
    GORUNEN_AD = "Baykuş"
    ACIKLAMA = "Her tur sana mana getirir."

    def yardim_et(self, sahip, dusman):
        yenilenen = sahip.mana_yenile(6)
        if yenilenen > 0:
            yaz(f"Baykuşun {self.isim} sana büyülü bir tüy getirdi. +{yenilenen} mana.", "iyi")
