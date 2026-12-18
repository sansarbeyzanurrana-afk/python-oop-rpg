"""
zorluk.py
---------
Oyunun zorluk seviyeleri.

    Zorluk (soyut)
      ├── Kolay   -> düşmanlar daha az canlı ve daha az acıtır
      ├── Normal  -> oyunun tasarlandığı denge
      └── Zor     -> düşmanlar daha dayanıklı ve daha tehlikeli, puan da yüksek

Dunya sınıfı hangi zorlukta oynandığını bilmez; sadece zorluk nesnesinin
çarpanlarını kullanır (ÇOK BİÇİMLİLİK). Yeni bir zorluk eklemek için
yeni bir alt sınıf yazmak yeterlidir.
"""

from abc import ABC


class Zorluk(ABC):
    KIMLIK = ""
    AD = ""
    ACIKLAMA = ""
    DUSMAN_CAN = 1.0          # düşmanların canı bu oranla çarpılır
    DUSMAN_HASAR = 1.0        # kahramana verilen hasar bu oranla çarpılır
    PUAN_CARPANI = 1.0
    RENK = (200, 200, 200)

    def __str__(self):
        return self.AD


class Kolay(Zorluk):
    KIMLIK, AD = "kolay", "Kolay"
    ACIKLAMA = "Düşmanlar %25 daha zayıf. Hikâyenin tadını çıkar."
    DUSMAN_CAN, DUSMAN_HASAR, PUAN_CARPANI = 0.75, 0.7, 0.75
    RENK = (110, 200, 120)


class Normal(Zorluk):
    KIMLIK, AD = "normal", "Normal"
    ACIKLAMA = "Oyunun tasarlandığı denge."
    RENK = (240, 196, 90)


class Zor(Zorluk):
    KIMLIK, AD = "zor", "Zor"
    ACIKLAMA = "Düşmanlar daha dayanıklı ve acıtıyor. Puanlar 1,5 kat!"
    DUSMAN_CAN, DUSMAN_HASAR, PUAN_CARPANI = 1.35, 1.4, 1.5
    RENK = (230, 80, 80)


ZORLUKLAR = [Kolay(), Normal(), Zor()]


def zorluk_bul(kimlik):
    for z in ZORLUKLAR:
        if z.KIMLIK == kimlik:
            return z
    return ZORLUKLAR[1]
