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
            ├── Golge    -> görünmez olur, kahramanın arkasına ışınlanıp saldırır
            ├── Saman    -> uzakta durur, yaralı dostlarını iyileştirir, zehir atar
            └── Ejderha  -> BOSS: ateş nefesi, ateş halkası, goblin çağırma

  - SOYUTLAMA      : _yapay_zeka() soyut metottur.
  - ÇOK BİÇİMLİLİK : Dunya sınıfı sadece dusman.guncelle() çağırır; her düşman
                     kendi yapay zekasını çalıştırır.
  - KAPSÜLLEME     : Ork'un hücum durumu, Ejderha'nın saldırı sırası gibi
                     iç durumlar gizlidir (__durum, __sayac...).
  - METOT EZME     : Golge, hedeflenebilir ve gorunurluk özelliklerini ezer:
                     görünmezken mermiler içinden geçer.
"""

import math
import random
from abc import abstractmethod

from oyun.etkiler import Zehir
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

    @property
    def hedeflenebilir(self):
        """Mermiler bu düşmana çarpabilir mi? Gölge görünmezken False döndürür."""
        return True

    @property
    def gorunurluk(self):
        """0 = tamamen görünmez, 1 = tamamen görünür (arayüz saydamlık için kullanır)."""
        return 1.0

    def guncelle(self, dt, dunya):
        super().guncelle(dt, dunya)
        if not self.hayatta_mi:
            return
        self._zaman += dt
        self._temas_sayaci = max(0.0, self._temas_sayaci - dt)
        k = dunya.kahraman
        self.sola_bakiyor = k.x < self.x
        self._yapay_zeka(dt, dunya, k)                       # ÇOK BİÇİMLİLİK
        if k.hayatta_mi and self.hedeflenebilir and self._temas_sayaci <= 0 and self.carpisiyor_mu(k):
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


class Golge(Dusman):
    """Gölge Suikastçı: kaybolur, kahramanın arkasında belirir ve hızla saldırır."""
    GORUNEN_AD = "Gölge"
    TECRUBE = 28
    TEMAS_HASARI = 12
    GANIMET_SANSI = 0.55

    def __init__(self, x, y):
        super().__init__(x, y, "Gölge Suikastçı", 70, 150)
        self.__durum = "takip"
        self.__sayac = random.uniform(1.5, 3.0)
        self.__saldiri_yonu = (0.0, 0.0)

    # ---------- METOT EZME ----------
    @property
    def hedeflenebilir(self):
        return self.__durum not in ("kaybol", "gizli")

    @property
    def gorunurluk(self):
        if self.__durum == "kaybol":
            return max(0.0, self.__sayac / 0.45)
        if self.__durum == "gizli":
            return 0.0
        if self.__durum == "belir":
            return 1 - max(0.0, self.__sayac / 0.5) * 0.6
        return 1.0

    @property
    def hazirlaniyor(self):
        return self.__durum == "belir"

    def _temas_hasari(self):
        return 26 if self.__durum == "saldir" else self.TEMAS_HASARI

    def _yapay_zeka(self, dt, dunya, k):
        self.__sayac -= dt
        if self.__durum == "takip":
            yx, yy = self.yon(k)
            self._yuru(yx, yy, dt, dunya)
            if self.__sayac <= 0 and self.mesafe(k) < 600:
                self.__durum, self.__sayac = "kaybol", 0.45
                dunya.olay("golge_kayboldu", x=self.x, y=self.y)
        elif self.__durum == "kaybol":
            self.hareket_ediyor = False
            if self.__sayac <= 0:
                self.__durum, self.__sayac = "gizli", random.uniform(0.6, 1.0)
        elif self.__durum == "gizli":
            if self.__sayac <= 0:
                self.__arkasina_isinlan(dunya, k)
                self.__durum, self.__sayac = "belir", 0.5
                dunya.olay("golge_belirdi", x=self.x, y=self.y)
        elif self.__durum == "belir":
            self.hareket_ediyor = False
            self.__saldiri_yonu = self.yon(k)
            if self.__sayac <= 0:
                self.__durum, self.__sayac = "saldir", 0.32
        elif self.__durum == "saldir":
            self._yuru(*self.__saldiri_yonu, dt, dunya, hiz=600)
            if self.__sayac <= 0:
                self.__durum, self.__sayac = "takip", random.uniform(2.8, 4.0)

    def __arkasina_isinlan(self, dunya, k):
        """Kahramanın nişan aldığı yönün tersine, yani arkasına geçer."""
        arka = k.nisan_acisi + math.pi
        for sapma in (0, 0.6, -0.6, 1.2, -1.2, math.pi):
            aci = arka + sapma
            x, y = k.x + math.cos(aci) * 130, k.y + math.sin(aci) * 130
            if not dunya.duvar_var_mi(x, y, self.YARICAP + 4):
                self.x, self.y = x, y
                return


class Saman(Dusman):
    """Goblin Şamanı: savaşa girmez, arkadan dostlarını iyileştirir ve zehir atar."""
    GORUNEN_AD = "Şaman"
    TECRUBE = 32
    TEMAS_HASARI = 6
    GANIMET_SANSI = 0.9
    SIFA_MIKTARI = 30
    SIFA_MENZILI = 340

    def __init__(self, x, y):
        super().__init__(x, y, "Goblin Şamanı", 80, 105)
        self.__sifa_sayaci = random.uniform(1.5, 2.5)
        self.__zehir_sayaci = random.uniform(2.0, 3.5)
        self.__hazirlik = 0.0

    @property
    def hazirlaniyor(self):
        return self.__hazirlik > 0

    def _yapay_zeka(self, dt, dunya, k):
        mesafe = self.mesafe(k)
        yx, yy = self.yon(k)
        if mesafe > 520:
            self._yuru(yx, yy, dt, dunya)
        elif mesafe < 340:
            self._yuru(-yx, -yy, dt, dunya)
        else:
            self.hareket_ediyor = False

        # şifa: en çok yaralanmış dostunu iyileştirir
        self.__sifa_sayaci -= dt
        if self.__sifa_sayaci <= 0:
            self.__sifa_sayaci = 2.8
            yarali = [d for d in dunya.canli_dusmanlar
                      if d is not self and not d.BOSS and d.can < d.max_can and self.mesafe(d) < self.SIFA_MENZILI]
            if yarali:
                hedef = min(yarali, key=lambda d: d.can / d.max_can)
                iyilesen = hedef.iyiles(self.SIFA_MIKTARI)
                dunya.olay("sifa", x=hedef.x, y=hedef.y, kx=self.x, ky=self.y, miktar=iyilesen)

        # zehir topu: önce kısa bir hazırlık, sonra yavaş giden yeşil bir top
        if self.__hazirlik > 0:
            self.__hazirlik -= dt
            if self.__hazirlik <= 0 and k.hayatta_mi:
                mermi = Mermi(self.x, self.y - 14, self.aci(k), 300, 9, "dusman", "zehir", (130, 230, 90), 2.6,
                              etki=(Zehir, 4.0))
                mermi.kaynak = "Zehir Topu"
                dunya.mermi_ekle(mermi)
                dunya.olay("dusman_ates", x=self.x, y=self.y)
        else:
            self.__zehir_sayaci -= dt
            if self.__zehir_sayaci <= 0 and mesafe < 700:
                self.__zehir_sayaci = random.uniform(3.2, 4.2)
                self.__hazirlik = 0.45


class Ejderha(Dusman):
    TECRUBE = 400
    TEMAS_HASARI = 26
    TEMAS_BEKLEME = 0.9
    GANIMET_SANSI = 0.0
    BOSS = True
    YARICAP = 62
    ETKI_SURE_CARPANI = 0.35      # ejderha donmaya ve yanmaya dirençlidir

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
