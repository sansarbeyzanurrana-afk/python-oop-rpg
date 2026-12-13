"""
esyalar.py
----------
Envanterde taşınan eşyalar (iksirler).

  - SOYUTLAMA      : Esya soyut sınıf, kullan() soyut metot.
  - KALITIM        : CanIksiri, ManaIksiri ve GucIksiri, Esya'dan türer.
  - ÇOK BİÇİMLİLİK : Savaş ekranı sadece esya.kullan(kahraman) der;
                     hangi iksir olduğunu bilmesine gerek yoktur.
"""

from abc import ABC, abstractmethod

from oyun.gunluk import yaz


class Esya(ABC):
    RENK = (200, 200, 200)    # arayüzde iksir şişesinin rengi

    def __init__(self, isim, aciklama):
        self.isim = isim
        self.aciklama = aciklama

    @abstractmethod
    def kullan(self, kahraman):
        pass

    def __str__(self):
        return self.isim


class CanIksiri(Esya):
    RENK = (220, 50, 60)

    def __init__(self):
        super().__init__("Can İksiri", "+40 can")

    def kullan(self, kahraman):
        iyilesen = kahraman.iyiles(40)
        yaz(f"{kahraman.isim} Can İksiri içti. +{iyilesen} can.", "iyi")


class ManaIksiri(Esya):
    RENK = (60, 110, 235)

    def __init__(self):
        super().__init__("Mana İksiri", "+40 mana")

    def kullan(self, kahraman):
        yenilenen = kahraman.mana_yenile(40)
        yaz(f"{kahraman.isim} Mana İksiri içti. +{yenilenen} mana.", "iyi")


class GucIksiri(Esya):
    RENK = (240, 180, 40)

    def __init__(self):
        super().__init__("Güç İksiri", "kalıcı +3 saldırı")

    def kullan(self, kahraman):
        kahraman._saldiri_gucu += 3
        yaz(f"{kahraman.isim} Güç İksiri içti. Saldırı gücü artık {kahraman.saldiri_gucu}!", "ozel")
