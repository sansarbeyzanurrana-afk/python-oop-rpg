"""
dunya.py
--------
Bir bölümün tüm haritasını yöneten Dunya sınıfı:
engeller, düşman dalgaları, mermiler, ganimetler, güvenli bölge ve çarpışmalar.

Dunya, arayüzden tamamen bağımsızdır. Olan her şeyi olay() ile bir listeye
yazar; arayüz bu olayları okuyup ses çalar, efekt ve öldürme akışı gösterir.
"""

import math
import random

from oyun.bolge import GuvenliBolge
from oyun.ganimetler import CanIksiri, CephaneKutusu, ZirhYelegi, SilahGanimeti
from oyun.zorluk import Normal


def _yola_uzaklik(px, py, ax, ay, bx, by):
    """(px, py) noktasının A-B doğru parçasına en kısa uzaklığı.
    Mermi bir karede düşmanın üzerinden atlasa bile isabeti yakalamak için kullanılır."""
    dx, dy = bx - ax, by - ay
    uzunluk2 = dx * dx + dy * dy
    t = 0.0 if uzunluk2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / uzunluk2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


class Dunya:
    GENISLIK, YUKSEKLIK = 2400, 1600
    KENAR = 48                     # dış duvar kalınlığı

    def __init__(self, kahraman, bolum, zorluk=None):
        self.kahraman = kahraman
        self.bolum = bolum
        self.zorluk = zorluk or Normal()
        self.__rnd = random.Random(bolum.no * 97 + 3)
        self.dusmanlar, self.mermiler, self.ganimetler, self.olaylar = [], [], [], []
        self.sure = 0.0
        self.sonuc = None              # None, "kazandi", "kaybetti"
        self.__dalga = 0
        self.__dalga_sayaci = 2.5

        kahraman.x, kahraman.y = self.GENISLIK / 2, self.YUKSEKLIK / 2 + 250
        kahraman.tetik = False
        kahraman.nisan_x, kahraman.nisan_y = kahraman.x + 100, kahraman.y
        self.engeller = self.__engelleri_olustur()
        self.bolge = GuvenliBolge(self.GENISLIK / 2, self.YUKSEKLIK / 2, 1450) if bolum.bolge else None
        self.__baslangic_ganimetleri()

    # ================================================================ kurulum
    def __engelleri_olustur(self):
        engeller = []
        merkez = (self.kahraman.x, self.kahraman.y)
        deneme = 0
        while len(engeller) < 16 and deneme < 500:
            deneme += 1
            w, h = self.__rnd.choice([(80, 80), (120, 70), (70, 120), (100, 100), (160, 60)])
            x = self.__rnd.randint(self.KENAR + 120, self.GENISLIK - self.KENAR - 120 - w)
            y = self.__rnd.randint(self.KENAR + 120, self.YUKSEKLIK - self.KENAR - 120 - h)
            cx, cy = x + w / 2, y + h / 2
            if math.hypot(cx - merkez[0], cy - merkez[1]) < 260:
                continue
            if self.bolum.bolge and math.hypot(cx - self.GENISLIK / 2, cy - self.YUKSEKLIK / 2) < 300:
                continue   # ejderhaya yer kalsın
            if any(abs(cx - (ex + ew / 2)) < (w + ew) / 2 + 130 and abs(cy - (ey + eh / 2)) < (h + eh) / 2 + 130
                   for ex, ey, ew, eh in engeller):
                continue
            engeller.append((x, y, w, h))
        return engeller

    def bos_nokta(self, uzaklik_en_az=0, yaricap=30):
        """Engelsiz ve kahramandan yeterince uzak rastgele bir nokta bulur."""
        for _ in range(200):
            x = self.__rnd.uniform(self.KENAR + 80, self.GENISLIK - self.KENAR - 80)
            y = self.__rnd.uniform(self.KENAR + 80, self.YUKSEKLIK - self.KENAR - 80)
            if self.duvar_var_mi(x, y, yaricap):
                continue
            if math.hypot(x - self.kahraman.x, y - self.kahraman.y) < uzaklik_en_az:
                continue
            return x, y
        return self.GENISLIK / 2, self.KENAR + 120

    def __baslangic_ganimetleri(self):
        for silah_sinifi in self.bolum.silahlar:
            self.ganimet_ekle(SilahGanimeti(*self.bos_nokta(250), silah_sinifi()))
        for sinif in [CephaneKutusu, CephaneKutusu, CanIksiri] + ([ZirhYelegi] if self.bolum.no >= 2 else []):
            self.ganimet_ekle(sinif(*self.bos_nokta(200)))

    # ================================================================ ekleme / olaylar
    def olay(self, tur, **veri):
        self.olaylar.append((tur, veri))

    def olaylari_al(self):
        olaylar, self.olaylar = self.olaylar, []
        return olaylar

    def dusman_ekle(self, dusman):
        dusman.can_olcekle(self.zorluk.DUSMAN_CAN)        # zorluğa göre can
        self.dusmanlar.append(dusman)
        self.olay("dogdu", x=dusman.x, y=dusman.y, boss=dusman.BOSS)

    def mermi_ekle(self, mermi):
        self.mermiler.append(mermi)

    def ganimet_ekle(self, ganimet):
        self.ganimetler.append(ganimet)

    # ================================================================ çarpışma
    def duvar_var_mi(self, x, y, r=0):
        if x < self.KENAR + r or y < self.KENAR + r or x > self.GENISLIK - self.KENAR - r \
                or y > self.YUKSEKLIK - self.KENAR - r:
            return True
        for ex, ey, ew, eh in self.engeller:
            if ex - r < x < ex + ew + r and ey - r < y < ey + eh + r:
                yx = min(max(x, ex), ex + ew)
                yy = min(max(y, ey), ey + eh)
                if math.hypot(x - yx, y - yy) < r or (r == 0):
                    return True
        return False

    def hareket_ettir(self, v, dx, dy):
        """Varlığı hareket ettirir; duvarlara girmesini engeller (kayarak ilerler)."""
        r = v.YARICAP
        v.x += dx
        v.y += dy
        v.x = min(max(v.x, self.KENAR + r), self.GENISLIK - self.KENAR - r)
        v.y = min(max(v.y, self.KENAR + r), self.YUKSEKLIK - self.KENAR - r)
        for ex, ey, ew, eh in self.engeller:
            yx = min(max(v.x, ex), ex + ew)
            yy = min(max(v.y, ey), ey + eh)
            fx, fy = v.x - yx, v.y - yy
            mesafe = math.hypot(fx, fy)
            if mesafe < r:
                if mesafe == 0:   # merkez kutunun içinde: en yakın kenara it
                    sol, sag, ust, alt = v.x - ex, ex + ew - v.x, v.y - ey, ey + eh - v.y
                    en_az = min(sol, sag, ust, alt)
                    if en_az == sol:
                        v.x = ex - r
                    elif en_az == sag:
                        v.x = ex + ew + r
                    elif en_az == ust:
                        v.y = ey - r
                    else:
                        v.y = ey + eh + r
                else:
                    v.x = yx + fx / mesafe * r
                    v.y = yy + fy / mesafe * r

    # ================================================================ hasar
    def dusmana_hasar_ver(self, dusman, miktar, kaynak):
        if not dusman.hayatta_mi:
            return 0
        gercek = dusman.hasar_al(miktar)
        self.kahraman.istatistik["verilen_hasar"] += gercek
        if kaynak in ("Yanma", "Zehir"):
            self.olay("etki_vurus", x=dusman.x, y=dusman.y, miktar=gercek, tur=kaynak)
            if not dusman.hayatta_mi:
                self.__dusman_oldu(dusman, kaynak)
            return gercek
        self.olay("vurus", x=dusman.x, y=dusman.y, miktar=gercek, boss=dusman.BOSS, hedef=id(dusman))
        if not dusman.hayatta_mi:
            self.__dusman_oldu(dusman, kaynak)
        return gercek

    def __dusman_oldu(self, dusman, kaynak):
        dusman.silinecek = True
        self.kahraman.istatistik["oldurme"] += 1
        self.kahraman.istatistik["puan"] += int(dusman.TECRUBE * 10 * self.zorluk.PUAN_CARPANI)
        self.olay("olum", isim=dusman.isim, sinif=type(dusman).__name__, kaynak=kaynak,
                  x=dusman.x, y=dusman.y, boss=dusman.BOSS, sola=dusman.sola_bakiyor)
        self.kahraman.tecrube_kazan(dusman.TECRUBE, self)
        if self.__rnd.random() < dusman.GANIMET_SANSI:
            sinif = self.__rnd.choices([CephaneKutusu, CanIksiri, ZirhYelegi], [45, 30, 25])[0]
            self.ganimet_ekle(sinif(dusman.x, dusman.y))
        if dusman.BOSS:
            for d in self.dusmanlar:
                if d.hayatta_mi:
                    self.dusmana_hasar_ver(d, d.can, "Ejderhanın düşüşü")

    def kahramana_hasar_ver(self, miktar, kaynak):
        k = self.kahraman
        if not k.hayatta_mi or self.sonuc == "kazandi":
            return 0
        gercek = k.hasar_al(miktar * self.zorluk.DUSMAN_HASAR)
        if gercek:
            self.olay("kahraman_vuruldu", miktar=gercek, x=k.x, y=k.y)
        if not k.hayatta_mi and self.sonuc is None:
            self.sonuc = "kaybetti"
            self.olay("kahraman_oldu", kaynak=kaynak)
        return gercek

    def etki_hasari_ver(self, hedef, miktar, kaynak):
        """Yanma, zehir gibi durum etkilerinin hasarı (hedef kahraman da olabilir düşman da)."""
        if hedef is self.kahraman:
            return self.kahramana_hasar_ver(miktar, kaynak)
        return self.dusmana_hasar_ver(hedef, miktar, kaynak)

    # ================================================================ sorgular
    @property
    def canli_dusmanlar(self):
        return [d for d in self.dusmanlar if d.hayatta_mi]

    @property
    def hedeflenebilir_dusmanlar(self):
        """Görünür olan (vurulabilen) canlı düşmanlar. Gölge görünmezken bu listede olmaz."""
        return [d for d in self.dusmanlar if d.hayatta_mi and d.hedeflenebilir]

    @property
    def kalan_dusman(self):
        bekleyen = sum(adet for dalga in self.bolum.dalgalar[self.__dalga:] for _, adet in dalga)
        return len(self.canli_dusmanlar) + bekleyen

    @property
    def dalga_no(self):
        return self.__dalga

    @property
    def boss(self):
        for d in self.dusmanlar:
            if d.BOSS:
                return d
        return None

    def yakindaki_silah(self):
        en_yakin, mesafe = None, 75
        for g in self.ganimetler:
            if isinstance(g, SilahGanimeti):
                m = g.mesafe(self.kahraman)
                if m < mesafe:
                    en_yakin, mesafe = g, m
        return en_yakin

    def silah_topla(self):
        g = self.yakindaki_silah()
        if g and self.kahraman.hayatta_mi:
            mesaj = g.topla(self.kahraman, self)
            g.silinecek = True
            self.olay("toplandi", mesaj=mesaj, x=g.x, y=g.y, esya="silah")
            return True
        return False

    # ================================================================ her kare
    def guncelle(self, dt):
        self.sure += dt
        k = self.kahraman
        k.guncelle(dt, self)

        if self.sonuc != "kazandi":
            for d in self.dusmanlar:
                d.guncelle(dt, self)                 # ÇOK BİÇİMLİLİK: her düşman kendi yapay zekası
            self.__dusmanlari_ayir()
        self.__mermileri_guncelle(dt)
        self.__ganimetleri_guncelle(dt)
        if self.bolge and self.sonuc is None:
            self.bolge.guncelle(dt, self)
            if k.hayatta_mi and not self.bolge.icinde_mi(k.x, k.y):
                self.bolge.hasar_sayaci += dt
                if self.bolge.hasar_sayaci >= 0.5:
                    self.bolge.hasar_sayaci = 0
                    self.kahramana_hasar_ver(self.bolge.saniyelik_hasar * 0.5, "Güvenli bölge")
        if self.sonuc is None:
            self.__dalgalari_yonet(dt)

        self.dusmanlar = [d for d in self.dusmanlar if not d.silinecek]
        self.mermiler = [m for m in self.mermiler if not m.silinecek]
        self.ganimetler = [g for g in self.ganimetler if not g.silinecek]

    def __dusmanlari_ayir(self):
        """Düşmanların üst üste binmesini engeller."""
        canli = self.canli_dusmanlar
        for i, a in enumerate(canli):
            for b in canli[i + 1:]:
                dx, dy = b.x - a.x, b.y - a.y
                en_az = a.YARICAP + b.YARICAP
                if abs(dx) < en_az and abs(dy) < en_az:
                    m = math.hypot(dx, dy) or 0.01
                    if m < en_az:
                        it = (en_az - m) / 2
                        if not a.BOSS:
                            self.hareket_ettir(a, -dx / m * it, -dy / m * it)
                        if not b.BOSS:
                            self.hareket_ettir(b, dx / m * it, dy / m * it)

    def __mermileri_guncelle(self, dt):
        k = self.kahraman
        for m in self.mermiler:
            m.guncelle(dt, self)
            if m.silinecek and not m.duvara_carpti:
                continue
            if m.sahip == "kahraman":
                for d in self.dusmanlar:
                    if d.hayatta_mi and d.hedeflenebilir and id(d) not in m.vurulanlar and \
                            _yola_uzaklik(d.x, d.y - 10, m.onceki_x, m.onceki_y, m.x, m.y) < d.YARICAP + m.YARICAP + 4:
                        m.vurulanlar.add(id(d))
                        if not m.isabet_etti:
                            m.isabet_etti = True
                            k.istatistik["isabet"] += 1
                        hiz = math.hypot(m.vx, m.vy) or 1
                        if not d.BOSS:
                            d.it(m.vx / hiz, m.vy / hiz, m.itme)
                        if m.etki:
                            etki_sinifi, sure = m.etki
                            d.etki_ekle(etki_sinifi(sure))
                        self.dusmana_hasar_ver(d, m.hasar, m.kaynak or self.__silah_adi(m))
                        if not m.delici:
                            m.silinecek = True
                            break
            elif k.hayatta_mi and math.hypot(k.x - m.x, k.y - 8 - m.y) < k.YARICAP + m.YARICAP - 2:
                m.silinecek = True
                if self.kahramana_hasar_ver(m.hasar, m.kaynak or "mermi") and m.etki:
                    etki_sinifi, sure = m.etki
                    k.etki_ekle(etki_sinifi(sure))

    def __silah_adi(self, mermi):
        return {"sacma": "Büyülü Pompalı", "ok": "Keskin Arbalet", "yildirim": "Yıldırım Asası",
                "ates": "Ejderha Tüfeği", "buyu": "Büyü Tabancası", "buz": "Buz Asası"}.get(mermi.tur, "Büyü")

    def __ganimetleri_guncelle(self, dt):
        k = self.kahraman
        for g in self.ganimetler:
            g.guncelle(dt, self)
            if g.OTOMATIK and k.hayatta_mi and g.carpisiyor_mu(k) and g.alinabilir_mi(k):
                mesaj = g.topla(k, self)                            # ÇOK BİÇİMLİLİK
                g.silinecek = True
                self.olay("toplandi", mesaj=mesaj, x=g.x, y=g.y, esya=type(g).__name__)

    def __dalgalari_yonet(self, dt):
        canli = self.canli_dusmanlar
        if self.__dalga < len(self.bolum.dalgalar):
            if len(canli) <= 2:
                self.__dalga_sayaci -= dt
                if self.__dalga_sayaci <= 0:
                    for sinif, adet in self.bolum.dalgalar[self.__dalga]:
                        for _ in range(adet):
                            if sinif.BOSS:
                                x, y = self.GENISLIK / 2, self.YUKSEKLIK / 2 - 150
                            else:
                                x, y = self.bos_nokta(560)
                            self.dusman_ekle(sinif(x, y))
                    self.__dalga += 1
                    self.__dalga_sayaci = 3.0
                    self.olay("dalga", no=self.__dalga, toplam=len(self.bolum.dalgalar))
        elif not canli:
            self.sonuc = "kazandi"
            k = self.kahraman
            k.tetik = False
            self.olay("bolum_bitti")
