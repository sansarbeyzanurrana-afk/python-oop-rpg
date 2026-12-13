"""
kahramanlar.py
--------------
Oyuncunun seçebileceği kahraman sınıfları.

Kalıtım ağacı:
    Karakter (soyut)
       └── Kahraman (soyut)
              ├── Savasci
              ├── Buyucu
              └── Okcu

Kullanılan OOP ilkeleri:
  - KALITIM        : Kahraman, Karakter'den; Savasci/Buyucu/Okcu da Kahraman'dan
                     türer. Can, hasar alma, iyileşme gibi özellikler tekrar
                     yazılmadan miras alınır.
  - SOYUTLAMA      : Kahraman da soyuttur; ozel_yetenek() soyut metottur.
  - KAPSÜLLEME     : Mana ve tecrübe puanı özel (__mana, __tecrube) tutulur.
  - ÇOK BİÇİMLİLİK : saldir() ve ozel_yetenek() her sınıfta farklı çalışır.
"""

import random
from abc import abstractmethod

from oyun.karakter import Karakter
from oyun.gunluk import yaz


class Kahraman(Karakter):
    YETENEK_ADI = "Özel Yetenek"
    YETENEK_MANA = 0
    ACIKLAMA = ""

    def __init__(self, isim, max_can, saldiri_gucu, savunma, max_mana):
        super().__init__(isim, max_can, saldiri_gucu, savunma)   # KALITIM
        self.__max_mana = max_mana
        self.__mana = max_mana
        self.__tecrube = 0
        self.seviye = 1
        self.envanter = []      # Esya nesneleri
        self.yoldas = None      # Yoldas nesnesi (varsa)

    # ---------- KAPSÜLLEME ----------
    @property
    def mana(self):
        return self.__mana

    @property
    def max_mana(self):
        return self.__max_mana

    @property
    def tecrube(self):
        return self.__tecrube

    @property
    def sonraki_seviye_tecrubesi(self):
        return self.seviye * 50

    def mana_harca(self, miktar):
        """Yeterli mana varsa harcar ve True döndürür, yoksa False."""
        if self.__mana < miktar:
            return False
        self.__mana -= miktar
        return True

    def mana_yenile(self, miktar):
        onceki = self.__mana
        self.__mana = min(self.__max_mana, self.__mana + miktar)
        return self.__mana - onceki

    def tecrube_kazan(self, miktar):
        self.__tecrube += miktar
        yaz(f"{self.isim} {miktar} tecrübe puanı kazandı.", "iyi")
        while self.__tecrube >= self.sonraki_seviye_tecrubesi:
            self.__tecrube -= self.sonraki_seviye_tecrubesi
            self.seviye += 1
            self._guclen(ek_can=15, ek_saldiri=3, ek_savunma=1)
            self.__max_mana += 10
            self.__mana = self.__max_mana
            yaz(f"SEVİYE ATLADIN! {self.isim} artık {self.seviye}. seviye!", "ozel")

    # ---------- SOYUTLAMA ----------
    @abstractmethod
    def ozel_yetenek(self, hedef):
        pass


class Savasci(Kahraman):
    """Yüksek can ve savunma. Özel yeteneği ağır bir kılıç darbesi."""
    GORUNEN_AD = "Savaşçı"
    YETENEK_ADI = "Kılıç Fırtınası"
    YETENEK_MANA = 20
    ACIKLAMA = "Yüksek can ve savunma. Ön safların yılmaz koruyucusu."

    def __init__(self, isim):
        super().__init__(isim, max_can=130, saldiri_gucu=16, savunma=5, max_mana=40)

    def saldir(self, hedef):                                      # ÇOK BİÇİMLİLİK
        hasar = random.randint(self.saldiri_gucu - 3, self.saldiri_gucu + 3)
        gercek = hedef.hasar_al(hasar)
        yaz(f"{self.isim} kılıcını savurdu! {hedef.isim} {gercek} hasar aldı.")

    def ozel_yetenek(self, hedef):
        if not self.mana_harca(self.YETENEK_MANA):
            yaz("Yeterli mana yok!", "kotu")
            return False
        gercek = hedef.hasar_al(self.saldiri_gucu * 2)
        yaz(f"{self.isim} KILIÇ FIRTINASI yaptı! {hedef.isim} {gercek} hasar aldı!", "ozel")
        return True


class Buyucu(Kahraman):
    """Düşük savunma, yüksek mana. Normal saldırısı mana yeniler."""
    GORUNEN_AD = "Büyücü"
    YETENEK_ADI = "Ateş Topu"
    YETENEK_MANA = 30
    ACIKLAMA = "Güçlü büyüler yapar. Her saldırıda mana toplar."

    def __init__(self, isim):
        super().__init__(isim, max_can=105, saldiri_gucu=14, savunma=3, max_mana=100)

    def saldir(self, hedef):                                      # ÇOK BİÇİMLİLİK
        hasar = random.randint(self.saldiri_gucu - 2, self.saldiri_gucu + 2)
        gercek = hedef.hasar_al(hasar)
        yenilenen = self.mana_yenile(12)
        yaz(f"{self.isim} asasından büyülü bir ışık fırlattı! "
            f"{hedef.isim} {gercek} hasar aldı. (+{yenilenen} mana)")

    def ozel_yetenek(self, hedef):
        if not self.mana_harca(self.YETENEK_MANA):
            yaz("Yeterli mana yok!", "kotu")
            return False
        gercek = hedef.hasar_al(int(self.saldiri_gucu * 3))
        yaz(f"{self.isim} dev bir ATEŞ TOPU fırlattı! {hedef.isim} {gercek} hasar aldı!", "ozel")
        return True


class Okcu(Kahraman):
    """Dengeli. Her saldırıda %30 kritik vuruş şansı var."""
    GORUNEN_AD = "Okçu"
    YETENEK_ADI = "Çifte Ok"
    YETENEK_MANA = 15
    ACIKLAMA = "Dengeli ve çevik. Her okta kritik vuruş şansı var."

    def __init__(self, isim):
        super().__init__(isim, max_can=105, saldiri_gucu=14, savunma=3, max_mana=60)

    def saldir(self, hedef):                                      # ÇOK BİÇİMLİLİK
        hasar = random.randint(self.saldiri_gucu - 2, self.saldiri_gucu + 2)
        kritik = random.random() < 0.30
        if kritik:
            hasar *= 2
        gercek = hedef.hasar_al(hasar)
        if kritik:
            yaz(f"KRİTİK VURUŞ! {self.isim} {hedef.isim} hedefini tam kalbinden vurdu: {gercek} hasar!", "ozel")
        else:
            yaz(f"{self.isim} bir ok attı! {hedef.isim} {gercek} hasar aldı.")

    def ozel_yetenek(self, hedef):
        if not self.mana_harca(self.YETENEK_MANA):
            yaz("Yeterli mana yok!", "kotu")
            return False
        yaz(f"{self.isim} aynı anda İKİ OK attı!", "ozel")
        for _ in range(2):
            self.saldir(hedef)
        return True
