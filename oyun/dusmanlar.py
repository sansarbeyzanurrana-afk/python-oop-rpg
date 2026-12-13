"""
dusmanlar.py
------------
Oyundaki düşmanlar.

Kalıtım ağacı:
    Karakter (soyut)
       └── Dusman
              ├── Goblin
              ├── Ork
              ├── Iskelet
              └── Ejderha  (BOSS)

ÇOK BİÇİMLİLİK: Savas sınıfı sadece dusman.saldir(kahraman) çağırır.
Hangi düşman olduğunu bilmesine gerek yoktur; her düşman kendi
saldir() metodunu çalıştırır.
"""

import random

from oyun.karakter import Karakter
from oyun.gunluk import yaz


class Dusman(Karakter):
    GORUNEN_AD = "Düşman"
    ACIKLAMA = ""

    def __init__(self, isim, max_can, saldiri_gucu, savunma, tecrube_odulu):
        super().__init__(isim, max_can, saldiri_gucu, savunma)   # KALITIM
        self.tecrube_odulu = tecrube_odulu
        self.boss_mu = False

    def saldir(self, hedef):
        """Varsayılan düşman saldırısı. Alt sınıflar bunu ezer (override)."""
        hasar = random.randint(self.saldiri_gucu - 2, self.saldiri_gucu + 2)
        gercek = hedef.hasar_al(hasar)
        yaz(f"{self.isim} saldırdı! {hedef.isim} {gercek} hasar aldı.", "kotu")


class Goblin(Dusman):
    """Zayıf ama hızlı: %25 ihtimalle iki kez saldırır."""
    ACIKLAMA = "Sinsi ve hızlı. Bazen iki kez saldırır."

    def __init__(self):
        super().__init__("Goblin", max_can=45, saldiri_gucu=9, savunma=1, tecrube_odulu=30)

    def saldir(self, hedef):                                      # METOT EZME
        super().saldir(hedef)
        if random.random() < 0.25 and hedef.hayatta_mi:
            yaz("Goblin çok hızlı! Bir kez daha saldırıyor...", "kotu")
            super().saldir(hedef)


class Ork(Dusman):
    """Çok güçlü vurur ama %30 ihtimalle ıska geçer."""
    ACIKLAMA = "Baltası çok ağır, ama bazen ıska geçer."

    def __init__(self):
        super().__init__("Ork", max_can=75, saldiri_gucu=17, savunma=3, tecrube_odulu=50)

    def saldir(self, hedef):                                      # METOT EZME
        if random.random() < 0.30:
            yaz("Ork baltasını savurdu ama ISKA geçti!", "iyi")
            return
        super().saldir(hedef)


class Iskelet(Dusman):
    """Öldüğünde bir kez yarım canla geri dirilir."""
    ACIKLAMA = "Öldüğünde bir kez yeniden dirilir."

    def __init__(self):
        super().__init__("İskelet", max_can=60, saldiri_gucu=13, savunma=2, tecrube_odulu=45)
        self.__dirildi_mi = False

    def hasar_al(self, miktar):                                   # METOT EZME
        gercek = super().hasar_al(miktar)
        if not self.hayatta_mi and not self.__dirildi_mi:
            self.__dirildi_mi = True
            self.iyiles(self.max_can // 2)
            yaz("İskeletin kemikleri tekrar birleşti! YENİDEN DİRİLDİ!", "kotu")
        return gercek


class Ejderha(Dusman):
    """BOSS. Her 3. turda tüm gücüyle ateş püskürür."""
    ACIKLAMA = "Zindanın efendisi. Her 3 turda bir ateş püskürür."

    def __init__(self):
        super().__init__("Kızıl Ejderha", max_can=220, saldiri_gucu=19, savunma=4, tecrube_odulu=200)
        self.boss_mu = True
        self.__tur_sayaci = 0

    @property
    def ates_yakin_mi(self):
        """Bir sonraki saldırı ateş püskürme mi? (Arayüz uyarı göstermek için kullanır.)"""
        return (self.__tur_sayaci + 1) % 3 == 0

    def saldir(self, hedef):                                      # METOT EZME
        self.__tur_sayaci += 1
        if self.__tur_sayaci % 3 == 0:
            gercek = hedef.hasar_al(self.saldiri_gucu * 2)
            yaz(f"Ejderha ATEŞ PÜSKÜRDÜ! {hedef.isim} {gercek} hasar aldı!", "kotu")
        else:
            super().saldir(hedef)
            if self.__tur_sayaci % 3 == 2:
                yaz("Ejderhanın ağzında alevler parlıyor... Bir sonraki tura dikkat!", "ozel")
