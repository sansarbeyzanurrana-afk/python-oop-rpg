"""
savas.py
--------
Bir kahraman ile bir düşman arasındaki savaşı yöneten Savas sınıfı.
Savaş adım adım ilerler; oyun penceresi her adımı sırayla çağırır
ve arada animasyon oynatır.

Bu sınıf ÇOK BİÇİMLİLİĞİN en net görüldüğü yerdir:
    self.kahraman.saldir(...)            -> Savaşçı mı, Büyücü mü, Okçu mu bilmez
    self.dusman.saldir(...)              -> Goblin mi, Ejderha mı bilmez
    self.kahraman.yoldas.yardim_et(...)  -> Kurt mu, Peri mi bilmez
    esya.kullan(...)                     -> hangi iksir olduğunu bilmez
Her nesne kendi davranışını sergiler.
"""

from oyun.gunluk import yaz


class Savas:
    def __init__(self, kahraman, dusman):
        self.kahraman = kahraman
        self.dusman = dusman
        self.tur = 1
        self.sonuc = None          # None, "kazandi", "kaybetti", "kacti"

    @property
    def bitti_mi(self):
        return self.sonuc is not None

    def kahraman_eylemi(self, eylem, esya_no=None):
        """
        eylem: "saldir", "yetenek", "esya", "kac"
        Eylem yapıldıysa True, yapılamadıysa (mana yok vb.) False döndürür.
        """
        k = self.kahraman
        if eylem == "saldir":
            k.saldir(self.dusman)
        elif eylem == "yetenek":
            if not k.ozel_yetenek(self.dusman):
                return False
        elif eylem == "esya":
            if esya_no is None or not (0 <= esya_no < len(k.envanter)):
                return False
            k.envanter.pop(esya_no).kullan(k)
        elif eylem == "kac":
            if self.dusman.boss_mu:
                yaz("Ejderhadan kaçamazsın!", "kotu")
                return False
            yaz(f"{k.isim} savaştan kaçtı!", "kotu")
            self.sonuc = "kacti"
            return True
        self._kontrol_et()
        return True

    def yoldas_eylemi(self):
        if self.bitti_mi or not self.kahraman.yoldas:
            return
        self.kahraman.yoldas.yardim_et(self.kahraman, self.dusman)
        self._kontrol_et()

    def dusman_eylemi(self):
        if self.bitti_mi:
            return
        self.dusman.saldir(self.kahraman)
        self._kontrol_et()
        if not self.bitti_mi:
            self.tur += 1

    def _kontrol_et(self):
        if self.sonuc:
            return
        if not self.dusman.hayatta_mi:
            self.sonuc = "kazandi"
            yaz(f"{self.dusman.isim} yenildi!", "ozel")
            self.kahraman.tecrube_kazan(self.dusman.tecrube_odulu)
        elif not self.kahraman.hayatta_mi:
            self.sonuc = "kaybetti"
            yaz(f"{self.kahraman.isim} yere yığıldı...", "kotu")
