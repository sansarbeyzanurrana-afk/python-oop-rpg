"""
silahlar.py
-----------
Büyülü ateşli silahlar ve mermiler.

Kalıtım ağacı:
    Silah (soyut)
      ├── BuyuTabancasi     (tabanca, sınırsız yedek cephane)
      ├── EjderhaTufegi     (tarama tüfeği)
      ├── YildirimAsasi     (hafif makineli)
      ├── BuyuluPompali     (pompalı: tek atışta 7 saçma)
      ├── KeskinArbalet     (keskin nişancı: mermi düşmanları deler geçer)
      └── BuzAsasi          (vurduğu düşmanı dondurup yavaşlatır)

  - SOYUTLAMA      : Silah sınıfından nesne oluşturulamaz.
  - KAPSÜLLEME     : Şarjördeki ve yedekteki mermi sayısı gizlidir (__sarjordaki,
                     __yedek). Sadece ates_et(), sarjor_degistir() ve
                     cephane_ekle() ile değişir.
  - ÇOK BİÇİMLİLİK : Kahraman sadece silah.ates_et() çağırır. Pompalı 7 saçma,
                     arbalet delici ok, tabanca tek büyü mermisi üretir.
                     ETKI sınıf özelliği sayesinde Ejderha Tüfeği yakar,
                     Buz Asası dondurur.
"""

import math
import random
from abc import ABC

from oyun.etkiler import Yanma, Yavaslama
from oyun.varlik import Varlik


class Mermi(Varlik):
    YARICAP = 6

    def __init__(self, x, y, aci, hiz, hasar, sahip, tur, renk, omur=1.4, delici=False, itme=60, etki=None):
        super().__init__(x, y)
        self.vx = math.cos(aci) * hiz
        self.vy = math.sin(aci) * hiz
        self.aci = aci
        self.hasar = hasar
        self.sahip = sahip          # "kahraman" veya "dusman"
        self.tur = tur              # "buyu", "ok", "sacma", "ates", "kemik", "yildirim"
        self.renk = renk
        self.omur = omur
        self.delici = delici
        self.itme = itme
        self.vurulanlar = set()     # delici mermi aynı düşmana iki kez vurmasın
        self.isabet_etti = False
        self.etki = etki            # (EtkiSinifi, süre) ya da None: vurduğu karaktere yapışır
        self.onceki_x, self.onceki_y = self.x, self.y   # bir önceki karedeki konum (çarpışma için)
        self.duvara_carpti = False
        self.__ilk_kare = True
        self.kaynak = None          # öldürme akışında görünecek silah adı

    def guncelle(self, dt, dunya):
        if self.__ilk_kare:
            self.__ilk_kare = False          # ilk karede yol, tetiği çekenden başlar
        else:
            self.onceki_x, self.onceki_y = self.x, self.y
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.omur -= dt
        if self.omur <= 0:
            self.silinecek = True
        elif dunya.duvar_var_mi(self.x, self.y, 2):
            self.silinecek = True
            self.duvara_carpti = True    # bu karede yine de yolundaki düşmana çarpabilir
            dunya.olay("duvara_carpti", x=self.x, y=self.y, renk=self.renk)


class Silah(ABC):
    AD = "Silah"
    TUR = "tabanca"           # arayüzdeki çizim için
    HASAR = 10
    ATIS_HIZI = 4.0           # saniyede atış
    SARJOR = 10
    YEDEK = 60                # None = sınırsız
    DOLUM_SURESI = 1.5
    MERMI_HIZI = 900
    SACILMA = 3               # derece
    MENZIL = 1.2              # merminin yaşam süresi (saniye)
    MERMI_TURU = "buyu"
    RENK = (190, 120, 255)
    ITME = 60
    ACIKLAMA = ""
    ETKI = None               # vurulana yapışacak DurumEtkisi sınıfı
    ETKI_SURESI = 0.0

    def __init__(self):
        self.__sarjordaki = self.SARJOR
        self.__yedek = self.YEDEK
        self.__bekleme = 0.0
        self.__dolum = 0.0

    # ---------- KAPSÜLLEME ----------
    @property
    def sarjordaki(self):
        return self.__sarjordaki

    @property
    def yedek(self):
        return self.__yedek

    @property
    def sinirsiz_mi(self):
        return self.__yedek is None

    @property
    def dolduruluyor_mu(self):
        return self.__dolum > 0

    @property
    def dolum_orani(self):
        return 1 - self.__dolum / self.DOLUM_SURESI if self.__dolum > 0 else 1.0

    def guncelle(self, dt):
        self.__bekleme = max(0.0, self.__bekleme - dt)
        if self.__dolum > 0:
            self.__dolum -= dt
            if self.__dolum <= 0:
                self.__dolum = 0.0
                gereken = self.SARJOR - self.__sarjordaki
                alinan = gereken if self.__yedek is None else min(gereken, self.__yedek)
                self.__sarjordaki += alinan
                if self.__yedek is not None:
                    self.__yedek -= alinan

    def sarjor_degistir(self):
        """Şarjör değiştirmeye başlar. Başladıysa True döndürür."""
        if self.__dolum > 0 or self.__sarjordaki >= self.SARJOR:
            return False
        if self.__yedek is not None and self.__yedek <= 0:
            return False
        self.__dolum = self.DOLUM_SURESI
        return True

    def dolumu_iptal_et(self):
        self.__dolum = 0.0

    def cephane_ekle(self, sarjor_sayisi):
        if self.__yedek is not None:
            self.__yedek += int(self.SARJOR * sarjor_sayisi)

    def ates_et(self, x, y, aci, sahip, hasar_carpani=1.0):
        """
        Ateş eder ve oluşan mermileri liste olarak döndürür.
        Şarjör boşsa None döndürür (arayüz 'tık' sesi çalar).
        """
        if self.__dolum > 0 or self.__bekleme > 0:
            return []
        if self.__sarjordaki <= 0:
            self.sarjor_degistir()
            return None
        self.__sarjordaki -= 1
        self.__bekleme = 1.0 / self.ATIS_HIZI
        # namlu ucundan çıksın
        nx, ny = x + math.cos(aci) * 34, y + math.sin(aci) * 34
        mermiler = self._mermileri_olustur(nx, ny, aci, sahip, hasar_carpani)
        for m in mermiler:
            m.kaynak = self.AD
            m.onceki_x, m.onceki_y = x, y          # namludan değil, tetiği çekenden başlasın
            if self.ETKI:
                m.etki = (self.ETKI, self.ETKI_SURESI)
        return mermiler

    def _mermileri_olustur(self, x, y, aci, sahip, carpan):
        """Varsayılan: tek mermi. Alt sınıflar bunu ezer (METOT EZME)."""
        sapma = math.radians(random.uniform(-self.SACILMA, self.SACILMA))
        return [Mermi(x, y, aci + sapma, self.MERMI_HIZI, self.HASAR * carpan, sahip,
                      self.MERMI_TURU, self.RENK, self.MENZIL, itme=self.ITME)]


class BuyuTabancasi(Silah):
    AD = "Büyü Tabancası"
    TUR = "tabanca"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 16, 4.5, 12, None, 1.0
    MERMI_HIZI, SACILMA, MENZIL = 950, 2, 1.0
    RENK = (200, 130, 255)
    ACIKLAMA = "Yedek cephanesi hiç bitmez."


class EjderhaTufegi(Silah):
    AD = "Ejderha Tüfeği"
    TUR = "tufek"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 13, 10.0, 30, 90, 1.8
    MERMI_HIZI, SACILMA, MENZIL = 1150, 5, 1.1
    MERMI_TURU = "ates"
    RENK = (255, 150, 50)
    ACIKLAMA = "Hızlı tarama. Vurduğunu yakar."
    ETKI, ETKI_SURESI = Yanma, 1.6


class YildirimAsasi(Silah):
    AD = "Yıldırım Asası"
    TUR = "asa"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 9, 13.0, 36, 144, 1.5
    MERMI_HIZI, SACILMA, MENZIL = 1050, 8, 0.9
    MERMI_TURU = "yildirim"
    RENK = (110, 220, 255)
    ACIKLAMA = "Çok hızlı ateş eder ama dağınık."


class BuyuluPompali(Silah):
    AD = "Büyülü Pompalı"
    TUR = "pompali"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 10, 1.5, 6, 30, 2.0
    MERMI_HIZI, SACILMA, MENZIL = 900, 24, 0.38
    MERMI_TURU = "sacma"
    RENK = (255, 220, 120)
    ITME = 130
    SACMA_SAYISI = 7
    ACIKLAMA = "Yakın mesafede yıkıcı, düşmanı geri iter."

    def _mermileri_olustur(self, x, y, aci, sahip, carpan):        # ÇOK BİÇİMLİLİK
        mermiler = []
        for i in range(self.SACMA_SAYISI):
            oran = i / (self.SACMA_SAYISI - 1) - 0.5
            sapma = math.radians(oran * self.SACILMA + random.uniform(-3, 3))
            hiz = self.MERMI_HIZI * random.uniform(0.85, 1.1)
            mermiler.append(Mermi(x, y, aci + sapma, hiz, self.HASAR * carpan, sahip,
                                  self.MERMI_TURU, self.RENK, self.MENZIL, itme=self.ITME))
        return mermiler


class KeskinArbalet(Silah):
    AD = "Keskin Arbalet"
    TUR = "arbalet"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 75, 1.1, 5, 20, 2.3
    MERMI_HIZI, SACILMA, MENZIL = 1900, 0, 1.0
    MERMI_TURU = "ok"
    RENK = (150, 255, 150)
    ITME = 160
    ACIKLAMA = "Ağır hasar. Oku düşmanları delip geçer."

    def _mermileri_olustur(self, x, y, aci, sahip, carpan):        # ÇOK BİÇİMLİLİK
        return [Mermi(x, y, aci, self.MERMI_HIZI, self.HASAR * carpan, sahip, self.MERMI_TURU,
                      self.RENK, self.MENZIL, delici=True, itme=self.ITME)]


class BuzAsasi(Silah):
    AD = "Buz Asası"
    TUR = "buzasa"
    HASAR, ATIS_HIZI, SARJOR, YEDEK, DOLUM_SURESI = 22, 3.2, 14, 56, 1.6
    MERMI_HIZI, SACILMA, MENZIL = 820, 2, 1.1
    MERMI_TURU = "buz"
    RENK = (150, 220, 255)
    ITME = 40
    ACIKLAMA = "Vurduğu düşmanı dondurup yavaşlatır."
    ETKI, ETKI_SURESI = Yavaslama, 2.2


TUM_SILAHLAR = [BuyuTabancasi, EjderhaTufegi, YildirimAsasi, BuyuluPompali, KeskinArbalet, BuzAsasi]
