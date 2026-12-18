"""
macera.py
---------
Bölümler ve oyunun genel akışı.
"""

from oyun.dunya import Dunya
from oyun.dusmanlar import Goblin, Ork, Iskelet, Golge, Saman, Ejderha
from oyun.silahlar import EjderhaTufegi, BuyuluPompali, YildirimAsasi, KeskinArbalet, BuzAsasi
from oyun.zorluk import Normal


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
    Bolum(4, "Gölge Ormanı", "Gölgeler arkandan saldırır, şamanlar onları iyileştirir. Önce şamanı vur!",
          [[(Golge, 2), (Goblin, 6)], [(Saman, 2), (Golge, 2), (Goblin, 6)],
           [(Saman, 2), (Golge, 3), (Ork, 2), (Iskelet, 3)]],
          [BuzAsasi, BuyuluPompali], "mor"),
    Bolum(5, "Ejderhanın İni", "Kızıl Ejderha uyandı. Güvenli bölge daralıyor!",
          [[(Ejderha, 1)]],
          [EjderhaTufegi, KeskinArbalet], "kirmizi", bolge=True),
]


class Macera:
    BOLUM_BONUSU = 500
    ZAFER_BONUSU = 3000

    def __init__(self, kahraman, zorluk=None):
        self.kahraman = kahraman
        self.zorluk = zorluk or Normal()
        self.__sira = 0
        self.toplam_sure = 0.0
        self.biten_bolum = 0
        self.hasarsiz_bolumler = []          # hiç hasar almadan bitirilen bölümler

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
        return Dunya(self.kahraman, self.bolum, self.zorluk)

    def bolum_kazanildi(self):
        """Bölüm temizlenince çağrılır: bölüm puanını ekler."""
        self.biten_bolum += 1
        self.kahraman.istatistik["puan"] += int(self.BOLUM_BONUSU * self.bolum.no * self.zorluk.PUAN_CARPANI)

    def son_puan(self, kazandi):
        """Oyun sonu puanı: öldürme ve bölüm puanları + zafer ve isabet bonusu."""
        ist = self.kahraman.istatistik
        puan = ist["puan"]
        if kazandi:
            puan += int(self.ZAFER_BONUSU * self.zorluk.PUAN_CARPANI)
        if ist["atis"] >= 50:
            puan += int(1000 * ist["isabet"] / ist["atis"])
        return puan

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
