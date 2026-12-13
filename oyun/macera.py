"""
macera.py
---------
Oyunun genel akışını (hangi düşmanla savaşılacak, ganimet, dinlenme)
yöneten Macera sınıfı. Arayüzden bağımsızdır.
"""

import random

from oyun.dusmanlar import Goblin, Ork, Iskelet, Ejderha
from oyun.esyalar import CanIksiri, ManaIksiri, GucIksiri
from oyun.savas import Savas
from oyun.gunluk import yaz


class Macera:
    def __init__(self, kahraman):
        self.kahraman = kahraman
        self.kahraman.envanter = [CanIksiri(), CanIksiri(), ManaIksiri()]
        self.__dusmanlar = [Goblin(), Ork(), Iskelet(), Ejderha()]
        self.__sira = 0
        self.savas = None

    @property
    def bolum_no(self):
        return self.__sira + 1

    @property
    def bolum_sayisi(self):
        return len(self.__dusmanlar)

    @property
    def bitti_mi(self):
        return self.__sira >= len(self.__dusmanlar)

    def savasi_baslat(self):
        dusman = self.__dusmanlar[self.__sira]
        self.savas = Savas(self.kahraman, dusman)
        yaz(f"Karşına bir {dusman.isim} çıktı!", "ozel")
        return self.savas

    def savasi_bitir(self):
        """Savaş sonrası ödülleri verir. Kazanılan eşyayı (varsa) döndürür."""
        sonuc = self.savas.sonuc
        dusman = self.savas.dusman
        ganimet = None
        if sonuc == "kazandi" and not dusman.boss_mu:
            ganimet = random.choice([CanIksiri, CanIksiri, ManaIksiri, GucIksiri])()
            self.kahraman.envanter.append(ganimet)
        if sonuc in ("kazandi", "kacti"):
            self.kahraman.iyiles(self.kahraman.max_can // 4)
            self.kahraman.mana_yenile(self.kahraman.max_mana // 4)
            self.__sira += 1
        return ganimet
