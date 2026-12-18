"""
karakter.py
-----------
Canı olan tüm varlıkların (kahramanlar ve düşmanlar) ortak atası.

  - KALITIM    : Karakter, Varlik sınıfından türer (konum, mesafe... miras alınır).
  - SOYUTLAMA  : Karakter de soyuttur; guncelle() hâlâ yazılmamıştır.
  - KAPSÜLLEME : Can değeri __can olarak gizlidir. Sadece hasar_al() ve
                 iyiles() ile değişir; asla 0'ın altına veya max_can'in
                 üstüne çıkamaz. Üzerindeki durum etkileri de (__etkiler)
                 gizlidir; yalnızca etki_ekle() ile eklenir.
  - KOMPOZİSYON : Karakter, DurumEtkisi nesnelerine SAHİPTİR (yanma, donma...).
"""

from oyun.varlik import Varlik


class Karakter(Varlik):
    GORUNEN_AD = "Karakter"
    YARICAP = 20
    ETKI_SURE_CARPANI = 1.0       # boss gibi güçlü karakterlerde etkiler daha kısa sürer

    def __init__(self, x, y, isim, max_can, hiz):
        super().__init__(x, y)                    # KALITIM
        self._isim = isim
        self.hiz = hiz                            # piksel / saniye
        self.__max_can = max_can                  # KAPSÜLLEME
        self.__can = max_can
        self.sola_bakiyor = False
        self.vurulma_efekti = 0.0                 # arayüz beyaz parlama için kullanır
        self._itme_x = self._itme_y = 0.0         # geri tepme hızı
        self.hareket_ediyor = False
        self.__etkiler = {}                       # etki sınıfı -> DurumEtkisi nesnesi

    # ---------- sadece okunabilir özellikler ----------
    @property
    def isim(self):
        return self._isim

    @property
    def can(self):
        return self.__can

    @property
    def max_can(self):
        return self.__max_can

    @property
    def hayatta_mi(self):
        return self.__can > 0

    # ---------- canı değiştirmenin TEK yolu ----------
    def hasar_al(self, miktar):
        miktar = max(1, int(round(miktar)))
        gercek = min(self.__can, miktar)
        self.__can -= gercek
        self.vurulma_efekti = 0.12
        return gercek

    def iyiles(self, miktar):
        onceki = self.__can
        self.__can = min(self.__max_can, self.__can + int(miktar))
        return self.__can - onceki

    def _max_can_arttir(self, ek):
        self.__max_can += ek
        self.__can += ek

    def can_olcekle(self, carpan):
        """Zorluk ayarı için azami canı oranla değiştirir (yalnızca doğarken çağrılır)."""
        self.__max_can = max(1, int(self.__max_can * carpan))
        self.__can = self.__max_can

    # ---------- durum etkileri ----------
    def etki_ekle(self, etki):
        """Donma, yanma gibi bir etki ekler. Aynı etki varsa süresini yeniler."""
        if not self.hayatta_mi:
            return
        if self.ETKI_SURE_CARPANI != 1.0:
            etki = type(etki)(etki.kalan * self.ETKI_SURE_CARPANI)
        mevcut = self.__etkiler.get(type(etki))
        if mevcut:
            mevcut.yenile(etki)
        else:
            self.__etkiler[type(etki)] = etki

    @property
    def etkiler(self):
        return list(self.__etkiler.values())

    def etkisi_var_mi(self, sinif):
        return sinif in self.__etkiler

    @property
    def hiz_carpani(self):
        carpan = 1.0
        for etki in self.__etkiler.values():
            carpan *= etki.hiz_carpani()                  # ÇOK BİÇİMLİLİK
        return carpan

    def _etkileri_guncelle(self, dt, dunya):
        for etki in list(self.__etkiler.values()):
            etki.guncelle(dt, self, dunya)               # ÇOK BİÇİMLİLİK
        self.__etkiler = {s: e for s, e in self.__etkiler.items() if not e.bitti_mi}

    # ---------- fizik ----------
    def it(self, yon_x, yon_y, guc):
        """Karakteri bir yöne doğru iter (geri tepme)."""
        self._itme_x += yon_x * guc
        self._itme_y += yon_y * guc

    def _itmeyi_uygula(self, dt, dunya):
        if abs(self._itme_x) + abs(self._itme_y) > 1:
            dunya.hareket_ettir(self, self._itme_x * dt, self._itme_y * dt)
            azalma = max(0.0, 1 - dt * 8)
            self._itme_x *= azalma
            self._itme_y *= azalma

    def _yuru(self, yx, yy, dt, dunya, hiz=None):
        hiz = (self.hiz if hiz is None else hiz) * self.hiz_carpani
        if yx or yy:
            dunya.hareket_ettir(self, yx * hiz * dt, yy * hiz * dt)
            self.hareket_ediyor = True
        else:
            self.hareket_ediyor = False

    def guncelle(self, dt, dunya):
        self.vurulma_efekti = max(0.0, self.vurulma_efekti - dt)
        self._itmeyi_uygula(dt, dunya)
        if self.hayatta_mi:
            self._etkileri_guncelle(dt, dunya)

    def __str__(self):
        return f"{self._isim} ({self.GORUNEN_AD})"
