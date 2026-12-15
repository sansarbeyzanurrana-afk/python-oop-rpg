"""
dusmanlar.py
------------
Düşmanlar ve yapay zekaları.

Kalıtım ağacı:
    Karakter (soyut)
      └── Dusman (soyut)
            ├── Goblin   -> hızlıca üstüne koşar
            ├── Ork      -> yavaş yürür, yaklaşınca hazırlanıp HÜCUM eder
            ├── Iskelet  -> mesafeyi korur, uzaktan kemik fırlatır
            └── Ejderha  -> BOSS: ateş nefesi, ateş halkası, goblin çağırma

  - SOYUTLAMA      : _yapay_zeka() soyut metottur.
  - ÇOK BİÇİMLİLİK : Dunya sınıfı sadece dusman.guncelle() çağırır; her düşman
                     kendi yapay zekasını çalıştırır.
  - KAPSÜLLEME     : Ork'un hücum durumu, Ejderha'nın saldırı sırası gibi
                     iç durumlar gizlidir (__durum, __sayac...).
"""

import math
import random
from abc import abstractmethod

from oyun.karakter import Karakter
from oyun.silahlar import Mermi


class Dusman(Karakter):
    GORUNEN_AD = "Düşman"
    TECRUBE = 10
    TEMAS_HASARI = 8
    TEMAS_BEKLEME = 0.7
    GANIMET_SANSI = 0.4
    BOSS = False

    def __init__(self, x, y, isim, max_can, hiz):
        super().__init__(x, y, isim, max_can, hiz)
        self._temas_sayaci = 0.0
        self._zaman = random.uniform(0, 10)

    @property
    def hazirlaniyor(self):
        """Saldırıya hazırlanıyorsa True (arayüz uyarı efekti gösterir)."""
        return False

    def guncelle(self, dt, dunya):
        super().guncelle(dt, dunya)
        if not self.hayatta_mi:
            return
        self._zaman += dt
        self._temas_sayaci = max(0.0, self._temas_sayaci - dt)
        k = dunya.kahraman
        self.sola_bakiyor = k.x < self.x
        self._yapay_zeka(dt, dunya, k)                       # ÇOK BİÇİMLİLİK
        if k.hayatta_mi and self._temas_sayaci <= 0 and self.carpisiyor_mu(k):
            self._temas_sayaci = self.TEMAS_BEKLEME
            dunya.kahramana_hasar_ver(self._temas_hasari(), self.isim)
            yx, yy = self.yon(k)
            k.it(yx, yy, 380)

    def _temas_hasari(self):
        return self.TEMAS_HASARI

    @abstractmethod
    def _yapay_zeka(self, dt, dunya, kahraman):
        pass


class Goblin(Dusman):
    TECRUBE = 12
    TEMAS_HASARI = 10
    GANIMET_SANSI = 0.35

    def __init__(self, x, y):
        super().__init__(x, y, "Goblin", 42, random.uniform(170, 200))

    def _yapay_zeka(self, dt, dunya, k):
        # zikzak çizerek koşar
        yx, yy = self.yon(k)
        dalga = math.sin(self._zaman * 6) * 0.45
        yx, yy = yx - yy * dalga, yy + yx * dalga
        u = math.hypot(yx, yy) or 1
        self._yuru(yx / u, yy / u, dt, dunya)


class Ork(Dusman):
    TECRUBE = 30
    TEMAS_HASARI = 14
    GANIMET_SANSI = 0.8
    YARICAP = 26

    def __init__(self, x, y):
        super().__init__(x, y, "Ork", 135, 100)
        self.__durum = "yuru"
        self.__sayac = random.uniform(1.0, 2.5)
        self.__hucum_yonu = (0.0, 0.0)

    @property
    def hazirlaniyor(self):
        return self.__durum == "hazirlan"

    @property
    def hucumda_mi(self):
        return self.__durum == "hucum"

    def _temas_hasari(self):
        return 24 if self.__durum == "hucum" else self.TEMAS_HASARI

    def _yapay_zeka(self, dt, dunya, k):
        self.__sayac -= dt
        if self.__durum == "yuru":
            yx, yy = self.yon(k)
            self._yuru(yx, yy, dt, dunya)
            if self.__sayac <= 0 and self.mesafe(k) < 380:
                self.__durum, self.__sayac = "hazirlan", 0.6
                dunya.olay("ork_hazirlaniyor", x=self.x, y=self.y)
        elif self.__durum == "hazirlan":
            self.hareket_ediyor = False
            self.__hucum_yonu = self.yon(k)
            if self.__sayac <= 0:
                self.__durum, self.__sayac = "hucum", 0.55
        elif self.__durum == "hucum":
            self._yuru(*self.__hucum_yonu, dt, dunya, hiz=560)
            if self.__sayac <= 0:
                self.__durum, self.__sayac = "yuru", random.uniform(2.5, 3.5)


class Iskelet(Dusman):
    TECRUBE = 20
    TEMAS_HASARI = 8
    GANIMET_SANSI = 0.5

    def __init__(self, x, y):
        super().__init__(x, y, "İskelet", 60, 115)
        self.__atis_sayaci = random.uniform(0.8, 2.0)

    def _yapay_zeka(self, dt, dunya, k):
        mesafe = self.mesafe(k)
        yx, yy = self.yon(k)
        yan = 1 if int(self._zaman / 2) % 2 else -1
        if mesafe > 430:
            self._yuru(yx, yy, dt, dunya)
        elif mesafe < 260:
            self._yuru(-yx, -yy, dt, dunya)
        else:  # yana doğru kayar
            self._yuru(-yy * yan, yx * yan, dt, dunya, hiz=self.hiz * 0.6)
        self.__atis_sayaci -= dt
        if self.__atis_sayaci <= 0 and mesafe < 650 and k.hayatta_mi:
            self.__atis_sayaci = random.uniform(1.1, 1.6)
            aci = self.aci(k) + math.radians(random.uniform(-4, 4))
            dunya.mermi_ekle(Mermi(self.x, self.y - 10, aci, 430, 10, "dusman", "kemik", (235, 230, 210), 2.2))
            dunya.olay("dusman_ates", x=self.x, y=self.y)


class Ejderha(Dusman):
    TECRUBE = 400
    TEMAS_HASARI = 26
    TEMAS_BEKLEME = 0.9
    GANIMET_SANSI = 0.0
    BOSS = True
    YARICAP = 62

    def __init__(self, x, y):
        super().__init__(x, y, "Kızıl Ejderha", 4200, 70)
        self.__durum = "bekle"
        self.__sayac = 2.5
        self.__saldiri_no = 0
        self.__nefes_sayaci = 0.0
        self.__nefes_acisi = 0.0
        self.__ikinci_evre = False

    @property
    def hazirlaniyor(self):
        return self.__durum == "hazirlan_nefes"

    @property
    def nefes_veriyor(self):
        return self.__durum == "nefes"

    @property
    def ikinci_evre_mi(self):
        return self.__ikinci_evre

    def _yapay_zeka(self, dt, dunya, k):
        if not self.__ikinci_evre and self.can < self.max_can / 2:
            self.__ikinci_evre = True
            dunya.olay("boss_ofkelendi", x=self.x, y=self.y)

        # mesafesini korur
        mesafe = self.mesafe(k)
        yx, yy = self.yon(k)
        if self.__durum in ("bekle", "halka", "cagir"):
            if mesafe > 360:
                self._yuru(yx, yy, dt, dunya)
            elif mesafe < 220:
                self._yuru(-yx, -yy, dt, dunya)
            else:
                self.hareket_ediyor = False

        self.__sayac -= dt
        if self.__durum == "bekle" and self.__sayac <= 0:
            self.__saldiri_sec(dunya)
        elif self.__durum == "hazirlan_nefes" and self.__sayac <= 0:
            self.__durum, self.__sayac = "nefes", 1.3
            self.__nefes_acisi = self.aci(k)
        elif self.__durum == "nefes":
            # nefes yavaşça oyuncuyu takip eder
            hedef = self.aci(k)
            fark = (hedef - self.__nefes_acisi + math.pi) % math.tau - math.pi
            self.__nefes_acisi += max(-1.2 * dt, min(1.2 * dt, fark))
            self.__nefes_sayaci -= dt
            if self.__nefes_sayaci <= 0:
                self.__nefes_sayaci = 0.045
                agiz_x = self.x + (-50 if self.sola_bakiyor else 50)
                aci = self.__nefes_acisi + math.radians(random.uniform(-14, 14))
                dunya.mermi_ekle(Mermi(agiz_x, self.y - 30, aci, random.uniform(420, 560), 11, "dusman",
                                       "ates", (255, 120, 40), 1.6))
            if self.__sayac <= 0:
                self.__bekle()

    def __bekle(self):
        self.__durum = "bekle"
        self.__sayac = 1.3 if self.__ikinci_evre else 2.0

    def __saldiri_sec(self, dunya):
        self.__saldiri_no += 1
        sira = self.__saldiri_no % 4
        if sira in (1, 3):
            self.__durum, self.__sayac = "hazirlan_nefes", 0.7
            dunya.olay("kukreme", x=self.x, y=self.y)
        elif sira == 2:
            sayi = 28 if self.__ikinci_evre else 20
            kayma = random.uniform(0, math.tau)
            for i in range(sayi):
                aci = kayma + i / sayi * math.tau
                dunya.mermi_ekle(Mermi(self.x, self.y - 20, aci, 330, 14, "dusman", "ates", (255, 90, 40), 3.0))
            if self.__ikinci_evre:
                for i in range(sayi):
                    aci = kayma + (i + 0.5) / sayi * math.tau
                    dunya.mermi_ekle(Mermi(self.x, self.y - 20, aci, 230, 14, "dusman", "ates",
                                           (255, 160, 60), 3.5))
            dunya.olay("dusman_ates", x=self.x, y=self.y)
            self.__bekle()
        else:
            canli_goblin = sum(1 for d in dunya.dusmanlar if isinstance(d, Goblin) and d.hayatta_mi)
            if canli_goblin < 4:
                for i in range(3 if self.__ikinci_evre else 2):
                    aci = random.uniform(0, math.tau)
                    dunya.dusman_ekle(Goblin(self.x + math.cos(aci) * 110, self.y + math.sin(aci) * 110))
                dunya.olay("cagri", x=self.x, y=self.y)
            self.__bekle()
