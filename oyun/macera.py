"""
macera.py
---------
Bölümler ve oyunun genel akışı.
"""

from oyun.dunya import Dunya
from oyun.dusmanlar import Goblin, Ork, Iskelet, Ejderha
from oyun.silahlar import EjderhaTufegi, BuyuluPompali, YildirimAsasi, KeskinArbalet


class Bolum:
    def __init__(self, no, ad, aciklama, dalgalar, silahlar, tema, bolge=False):
        self.no = no
        self.ad = ad
        self.aciklama = aciklama
        self.dalgalar = dalgalar       # [[(DusmanSinifi, adet), ...], ...]
        self.silahlar = silahlar       # haritaya dağıtılacak silahlar
        self.tema = tema               # zemin rengi teması
        self.bolge = bolge             # güvenli bölge daralsın mı?


BOLUMLER = [
    Bolum(1, "Goblin Mağarası", "Goblinler her yerden saldırıyor!",
          [[(Goblin, 6)], [(Goblin, 9)], [(Goblin, 12)]],
          [EjderhaTufegi], "yesil"),
    Bolum(2, "Ork Kampı", "Orkların hücumuna dikkat: yere eğilip koşarlar!",
          [[(Goblin, 6), (Ork, 1)], [(Ork, 2), (Goblin, 8)], [(Ork, 3), (Goblin, 8)]],
          [BuyuluPompali, YildirimAsasi], "kahve"),
    Bolum(3, "Kemik Mezarlığı", "İskeletler uzaktan kemik fırlatır. Siper al!",
          [[(Iskelet, 5), (Goblin, 4)], [(Iskelet, 6), (Ork, 2), (Goblin, 3)], [(Iskelet, 8), (Ork, 2), (Goblin, 5)]],
          [KeskinArbalet, EjderhaTufegi], "mavi"),
    Bolum(4, "Ejderhanın İni", "Kızıl Ejderha uyandı. Güvenli bölge daralıyor!",
          [[(Ejderha, 1)]],
          [EjderhaTufegi, KeskinArbalet], "kirmizi", bolge=True),
]


class Macera:
    def __init__(self, kahraman):
        self.kahraman = kahraman
        self.__sira = 0
        self.toplam_sure = 0.0

    @property
    def bolum(self):
        return BOLUMLER[self.__sira]

    @property
    def bolum_sayisi(self):
        return len(BOLUMLER)

    @property
    def son_bolum_mu(self):
        return self.__sira == len(BOLUMLER) - 1

    def dunya_olustur(self):
        return Dunya(self.kahraman, self.bolum)

    def bolumu_bitir(self, dunya):
        """Bölüm aralarında dinlenme: can ve cephane yenilenir."""
        self.toplam_sure += dunya.sure
        k = self.kahraman
        iyilesen = k.iyiles(k.max_can * 0.35)
        k.cephane_ekle(1)
        for s in k.silahlar:
            if s:
                s.dolumu_iptal_et()
        self.__sira += 1
        return iyilesen
