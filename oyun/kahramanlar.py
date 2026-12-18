"""
kahramanlar.py
--------------
Oyuncunun seçebileceği kahramanlar.

Kalıtım ağacı:
    Varlik (soyut)
      └── Karakter (soyut)
            └── Kahraman (soyut)
                  ├── Savasci   -> Kalkan Hücumu  (ileri atılır, yoldakileri ezer)
                  ├── Buyucu    -> Ateş Halkası   (etrafına 20 ateş topu saçar)
                  └── Okcu      -> Ok Yağmuru     (3 dalga halinde 7'şer ok atar)

  - KALITIM        : Can, hareket, geri tepme Karakter'den miras alınır.
  - SOYUTLAMA      : _yetenegi_uygula() soyut metottur.
  - KAPSÜLLEME     : Zırh, tecrübe ve yetenek bekleme süresi gizlidir.
  - ÇOK BİÇİMLİLİK : Arayüz sadece kahraman.yetenegi_kullan() der; her sınıf
                     kendi yeteneğini uygular. hasar_al() da ezilmiştir:
                     zırh hasarın bir kısmını emer.
"""

import math
import random
from abc import abstractmethod

from oyun.karakter import Karakter
from oyun.silahlar import Mermi, BuyuTabancasi, BuyuluPompali, YildirimAsasi, KeskinArbalet


class Kahraman(Karakter):
    YETENEK_ADI = "Özel Yetenek"
    YETENEK_ACIKLAMA = ""
    YETENEK_BEKLEME = 6.0
    ACIKLAMA = ""
    ANA_SILAH = BuyuTabancasi
    MAX_ZIRH = 100
    ZIRH_EMME_ORANI = 0.55       # zırh hasarın %55'ini emer
    MAX_IKSIR = 5
    KORUNMA_SURESI = 0.18

    def __init__(self, isim, max_can, hiz):
        super().__init__(0, 0, isim, max_can, hiz)
        self.__zirh = 0
        self.__tecrube = 0
        self.__yetenek_bekleme = 0.0
        self.__korunma = 0.0          # vurulduktan sonraki kısa dokunulmazlık
        self.seviye = 1
        self.hasar_carpani = 1.0
        self.iksir = 2
        self.silahlar = [self.ANA_SILAH(), BuyuTabancasi(), None]
        self.aktif_slot = 0
        self.dokunulmaz = False
        # Girdi: arayüz (veya test botu) her karede bunları ayarlar
        self.hareket_x = self.hareket_y = 0.0
        self.nisan_x = self.nisan_y = 0.0
        self.tetik = False
        self.istatistik = {"oldurme": 0, "atis": 0, "isabet": 0, "verilen_hasar": 0, "alinan_hasar": 0,
                           "puan": 0}

    # ---------- KAPSÜLLEME ----------
    @property
    def zirh(self):
        return self.__zirh

    @property
    def tecrube(self):
        return self.__tecrube

    @property
    def sonraki_seviye(self):
        return self.seviye * 80

    @property
    def yetenek_hazir_mi(self):
        return self.__yetenek_bekleme <= 0

    @property
    def yetenek_orani(self):
        """0 = yeni kullanıldı, 1 = hazır."""
        return 1 - self.__yetenek_bekleme / self.YETENEK_BEKLEME

    @property
    def aktif_silah(self):
        return self.silahlar[self.aktif_slot]

    @property
    def nisan_acisi(self):
        return math.atan2(self.nisan_y - self.y, self.nisan_x - self.x)

    def zirh_ekle(self, miktar):
        onceki = self.__zirh
        self.__zirh = min(self.MAX_ZIRH, self.__zirh + miktar)
        return self.__zirh - onceki

    # ---------- METOT EZME: zırh hasarı emer ----------
    @property
    def korunuyor_mu(self):
        return self.__korunma > 0

    def hasar_al(self, miktar):
        if self.dokunulmaz or self.__korunma > 0 or not self.hayatta_mi:
            return 0
        self.__korunma = self.KORUNMA_SURESI
        emilen = min(self.__zirh, miktar * self.ZIRH_EMME_ORANI)
        self.__zirh -= emilen
        gercek = super().hasar_al(miktar - emilen) if miktar - emilen >= 0.5 else 0
        self.istatistik["alinan_hasar"] += gercek
        return gercek

    # ---------- silahlar ----------
    def silah_sec(self, slot):
        if 0 <= slot < len(self.silahlar) and self.silahlar[slot] and slot != self.aktif_slot:
            self.aktif_silah.dolumu_iptal_et()
            self.aktif_slot = slot
            return True
        return False

    def sonraki_silah(self, yon=1):
        for adim in range(1, len(self.silahlar)):
            slot = (self.aktif_slot + adim * yon) % len(self.silahlar)
            if self.silahlar[slot]:
                return self.silah_sec(slot)
        return False

    def silah_al(self, silah):
        """Silahı boş yuvaya koyar; yer yoksa elindekiyle değiştirir. Bırakılan silahı döndürür."""
        for i, s in enumerate(self.silahlar):
            if s is None:
                self.silahlar[i] = silah
                self.silah_sec(i)
                return None
        birakilan = self.aktif_silah
        birakilan.dolumu_iptal_et()
        self.silahlar[self.aktif_slot] = silah
        return birakilan

    def cephane_ekle(self, sarjor_sayisi):
        for s in self.silahlar:
            if s:
                s.cephane_ekle(sarjor_sayisi)

    def iksir_ic(self):
        if self.iksir <= 0 or self.can >= self.max_can:
            return 0
        self.iksir -= 1
        return self.iyiles(45)

    # ---------- tecrübe ----------
    def tecrube_kazan(self, miktar, dunya):
        self.__tecrube += miktar
        while self.__tecrube >= self.sonraki_seviye:
            self.__tecrube -= self.sonraki_seviye
            self.seviye += 1
            self._max_can_arttir(15)
            self.iyiles(30)
            self.hasar_carpani += 0.06
            dunya.olay("seviye", seviye=self.seviye, x=self.x, y=self.y)

    # ---------- yetenek ----------
    def yetenegi_kullan(self, dunya):
        if not self.yetenek_hazir_mi or not self.hayatta_mi:
            return False
        self.__yetenek_bekleme = self.YETENEK_BEKLEME
        self._yetenegi_uygula(dunya)                                  # ÇOK BİÇİMLİLİK
        dunya.olay("yetenek", sinif=type(self).__name__, x=self.x, y=self.y)
        return True

    @abstractmethod
    def _yetenegi_uygula(self, dunya):
        pass

    # ---------- her kare ----------
    def guncelle(self, dt, dunya):
        super().guncelle(dt, dunya)
        if not self.hayatta_mi:
            return
        self.__yetenek_bekleme = max(0.0, self.__yetenek_bekleme - dt)
        self.__korunma = max(0.0, self.__korunma - dt)
        self.aktif_silah.guncelle(dt)
        self.sola_bakiyor = self.nisan_x < self.x
        if not self._ozel_hareket(dt, dunya):
            uzunluk = math.hypot(self.hareket_x, self.hareket_y)
            if uzunluk > 0:
                self._yuru(self.hareket_x / uzunluk, self.hareket_y / uzunluk, dt, dunya)
            else:
                self.hareket_ediyor = False
        if self.tetik:
            self.ates_et(dunya)

    def _ozel_hareket(self, dt, dunya):
        """Alt sınıflar özel bir hareket yapıyorsa True döndürür (ör. atılma)."""
        return False

    def ates_et(self, dunya):
        silah = self.aktif_silah
        mermiler = silah.ates_et(self.x, self.y - 6, self.nisan_acisi, "kahraman", self.hasar_carpani)
        if mermiler is None:
            dunya.olay("bos_sarjor")
            if silah.dolduruluyor_mu:
                dunya.olay("sarjor", silah=silah.AD)
        elif mermiler:
            self.istatistik["atis"] += len(mermiler)
            for m in mermiler:
                dunya.mermi_ekle(m)
            dunya.olay("ates", silah=silah.TUR, x=self.x, y=self.y, aci=self.nisan_acisi)

    def sarjor_degistir(self, dunya):
        if self.aktif_silah.sarjor_degistir():
            dunya.olay("sarjor", silah=self.aktif_silah.AD)


class Savasci(Kahraman):
    GORUNEN_AD = "Savaşçı"
    YETENEK_ADI = "Kalkan Hücumu"
    YETENEK_ACIKLAMA = "İleri atılır, yoldaki düşmanları ezer. Atılırken hasar almaz."
    YETENEK_BEKLEME = 5.0
    ACIKLAMA = "Dayanıklı ve güçlü. Yakın dövüşün ustası."
    ANA_SILAH = BuyuluPompali

    def __init__(self, isim):
        super().__init__(isim, max_can=170, hiz=235)
        self.__atilma = 0.0
        self.__atilma_yonu = (1.0, 0.0)
        self.__ezilenler = set()

    def _yetenegi_uygula(self, dunya):
        aci = self.nisan_acisi
        self.__atilma_yonu = (math.cos(aci), math.sin(aci))
        self.__atilma = 0.28
        self.__ezilenler = set()

    def _ozel_hareket(self, dt, dunya):                               # METOT EZME
        if self.__atilma <= 0:
            self.dokunulmaz = False
            return False
        self.__atilma -= dt
        self.dokunulmaz = True
        yx, yy = self.__atilma_yonu
        dunya.hareket_ettir(self, yx * 980 * dt, yy * 980 * dt)
        self.hareket_ediyor = True
        for d in dunya.dusmanlar:
            if d.hayatta_mi and id(d) not in self.__ezilenler and self.mesafe(d) < self.YARICAP + d.YARICAP + 14:
                self.__ezilenler.add(id(d))
                dunya.dusmana_hasar_ver(d, 55 * self.hasar_carpani, "Kalkan Hücumu")
                d.it(yx, yy, 700)
        return True


class Buyucu(Kahraman):
    GORUNEN_AD = "Büyücü"
    YETENEK_ADI = "Ateş Halkası"
    YETENEK_ACIKLAMA = "Etrafına 20 ateş topu saçar ve yakındaki düşmanları savurur."
    YETENEK_BEKLEME = 7.0
    ACIKLAMA = "Büyü ustası. Yıldırım Asası ile çok hızlı ateş eder."
    ANA_SILAH = YildirimAsasi

    def __init__(self, isim):
        super().__init__(isim, max_can=120, hiz=250)

    def _yetenegi_uygula(self, dunya):                                # ÇOK BİÇİMLİLİK
        self.istatistik["atis"] += 20
        for i in range(20):
            aci = i / 20 * math.tau
            dunya.mermi_ekle(Mermi(self.x, self.y, aci, 700, 34 * self.hasar_carpani, "kahraman",
                                   "ates", (255, 140, 40), 0.9, itme=150))
        for d in dunya.dusmanlar:
            if d.hayatta_mi and self.mesafe(d) < 170:
                yx, yy = self.yon(d)
                d.it(yx, yy, 650)


class Okcu(Kahraman):
    GORUNEN_AD = "Okçu"
    YETENEK_ADI = "Ok Yağmuru"
    YETENEK_ACIKLAMA = "Nişan aldığı yöne 3 dalga halinde 7'şer ok yağdırır."
    YETENEK_BEKLEME = 6.0
    ACIKLAMA = "Çevik ve isabetli. Keskin Arbalet ile uzaktan avlar."
    ANA_SILAH = KeskinArbalet

    def __init__(self, isim):
        super().__init__(isim, max_can=135, hiz=275)
        self.__kalan_dalga = 0
        self.__dalga_sayaci = 0.0

    def _yetenegi_uygula(self, dunya):                                # ÇOK BİÇİMLİLİK
        self.__kalan_dalga = 3
        self.__dalga_sayaci = 0.0

    def guncelle(self, dt, dunya):                                    # METOT EZME
        super().guncelle(dt, dunya)
        if self.__kalan_dalga > 0 and self.hayatta_mi:
            self.__dalga_sayaci -= dt
            if self.__dalga_sayaci <= 0:
                self.__dalga_sayaci = 0.13
                self.__kalan_dalga -= 1
                temel = self.nisan_acisi
                self.istatistik["atis"] += 7
                for i in range(7):
                    aci = temel + math.radians((i - 3) * 6 + random.uniform(-2, 2))
                    dunya.mermi_ekle(Mermi(self.x, self.y - 6, aci, 1300, 24 * self.hasar_carpani,
                                           "kahraman", "ok", (150, 255, 150), 0.9, itme=90))
                dunya.olay("ates", silah="arbalet", x=self.x, y=self.y, aci=temel)


KAHRAMAN_SINIFLARI = [Savasci, Buyucu, Okcu]
