"""
arena_ekrani.py
---------------
Gerçek zamanlı savaş ekranı: kamera, çizim, HUD, mini harita, öldürme akışı,
ses ve efektler. Oyun kuralları oyun/dunya.py içindedir; bu dosya yalnızca
oyuncunun girdisini Dunya'ya iletir ve Dunya'nın olaylarını ekrana yansıtır.
"""

import math
import random

import pygame

from arayuz import varliklar as V
from arayuz.bilesenler import (Buton, YuzenYazi, Parcacik, patlama, metin_ciz, panel_ciz, isik_yuzeyi)
from arayuz.ekran import Ekran, GENISLIK, YUKSEKLIK
from oyun.basarimlar import BasarimDenetleyici, bos_durum
from oyun.dusmanlar import Ork
from oyun.etkiler import Yavaslama, Yanma, Zehir
from oyun.ganimetler import SilahGanimeti, CanIksiri, CephaneKutusu, ZirhYelegi

OLCEK = {"Ejderha": 7, "Ork": 5}
ESYA_SPRITE = {CanIksiri: "iksir", CephaneKutusu: "cephane", ZirhYelegi: "zirh"}
TEMALAR = {
    "yesil": ((46, 54, 44), (66, 92, 52)),
    "kahve": ((58, 48, 40), (100, 74, 46)),
    "mavi": ((42, 46, 58), (70, 80, 110)),
    "kirmizi": ((54, 36, 36), (120, 50, 36)),
    "mor": ((40, 34, 52), (84, 60, 120)),
}
ETKI_SIMGESI = {Yavaslama: "DONMUŞ", Yanma: "YANIYOR", Zehir: "ZEHİRLİ"}
KISAYOL_YARDIMI = [("Ok tuşları / WASD", "Yürü"), ("X  (veya sol tık)", "Ateş et"),
                   ("C  (veya Boşluk)", "Özel yetenek"), ("TAB / 1 2 3", "Silah değiştir"),
                   ("R", "Şarjör değiştir"), ("Q", "İksir iç"), ("E", "Yerdeki silahı al"),
                   ("Fare", "Elle nişan (isteğe bağlı)"), ("M", "Sesi aç/kapat"), ("ESC", "Duraklat")]


def sprite_adi(nesne):
    return type(nesne).__name__


# ======================================================================== zemin
def zemin_ciz(dunya, tema):
    """Bölümün zeminini bir kez büyük bir yüzeye çizer."""
    G, Y = dunya.GENISLIK, dunya.YUKSEKLIK
    taban, vurgu = TEMALAR[tema]
    yuzey = pygame.Surface((G, Y))
    rnd = random.Random(dunya.bolum.no * 31)
    karo = 64
    for ty in range(0, Y, karo):
        for tx in range(0, G, karo):
            ton = rnd.randint(-7, 7)
            renk = tuple(max(0, min(255, c + ton)) for c in taban)
            pygame.draw.rect(yuzey, renk, (tx, ty, karo, karo))
            pygame.draw.line(yuzey, tuple(max(0, c - 14) for c in taban), (tx, ty), (tx + karo, ty), 2)
            pygame.draw.line(yuzey, tuple(max(0, c - 14) for c in taban), (tx, ty), (tx, ty + karo), 2)
            pygame.draw.line(yuzey, tuple(min(255, c + 8) for c in renk), (tx + 2, ty + 2), (tx + karo - 2, ty + 2))
            r = rnd.random()
            if r < 0.10:   # çatlak
                x0, y0 = tx + rnd.randint(8, 56), ty + rnd.randint(8, 56)
                for _ in range(3):
                    x1, y1 = x0 + rnd.randint(-14, 14), y0 + rnd.randint(-14, 14)
                    pygame.draw.line(yuzey, tuple(max(0, c - 22) for c in taban), (x0, y0), (x1, y1), 2)
                    x0, y0 = x1, y1
            elif r < 0.16:  # yosun / leke
                pygame.draw.circle(yuzey, tuple(int(a * 0.7 + b * 0.3) for a, b in zip(renk, vurgu)),
                                   (tx + rnd.randint(10, 54), ty + rnd.randint(10, 54)), rnd.randint(6, 16))
            elif r < 0.19:  # küçük taşlar
                for _ in range(3):
                    pygame.draw.circle(yuzey, tuple(min(255, c + 18) for c in taban),
                                       (tx + rnd.randint(6, 58), ty + rnd.randint(6, 58)), 2)
    # dekor: kemikler / kafatasları
    for _ in range(40):
        x, y = rnd.randint(80, G - 80), rnd.randint(80, Y - 80)
        if rnd.random() < 0.5:
            pygame.draw.line(yuzey, (190, 184, 166), (x, y), (x + 14, y + 6), 3)
            pygame.draw.circle(yuzey, (190, 184, 166), (x, y), 3)
            pygame.draw.circle(yuzey, (190, 184, 166), (x + 14, y + 6), 3)
        else:
            pygame.draw.circle(yuzey, (200, 194, 176), (x, y), 7)
            pygame.draw.circle(yuzey, (30, 26, 30), (x - 3, y - 1), 2)
            pygame.draw.circle(yuzey, (30, 26, 30), (x + 3, y - 1), 2)
    # dış duvar
    k = dunya.KENAR
    for (x, y, w, h) in [(0, 0, G, k), (0, Y - k, G, k), (0, 0, k, Y), (G - k, 0, k, Y)]:
        pygame.draw.rect(yuzey, (30, 26, 36), (x, y, w, h))
    for bx in range(0, G, 48):
        for by in (0, 24, Y - k, Y - k + 24):
            pygame.draw.rect(yuzey, (52, 46, 60), (bx + (12 if by % 48 else 0), by + 2, 44, 20), border_radius=3)
    for by in range(0, Y, 24):
        for bx in (2, G - k + 2):
            pygame.draw.rect(yuzey, (52, 46, 60), (bx, by + 2, k - 4, 20), border_radius=3)
    pygame.draw.rect(yuzey, (90, 80, 100), (k, k, G - 2 * k, Y - 2 * k), 3)
    return yuzey


def karanlik_maskesi():
    """Kahramanın etrafını aydınlık, uzakları karanlık gösteren katman."""
    g, y = GENISLIK * 2, YUKSEKLIK * 2
    yuzey = pygame.Surface((g, y), pygame.SRCALPHA)
    yuzey.fill((5, 3, 10, 175))
    for r in range(760, 200, -8):
        alfa = int(175 * ((r - 200) / 560) ** 1.5)
        pygame.draw.circle(yuzey, (5, 3, 10, alfa), (g // 2, y // 2), r)
    pygame.draw.circle(yuzey, (0, 0, 0, 0), (g // 2, y // 2), 200)
    return yuzey


# ======================================================================== ARENA
class ArenaEkrani(Ekran):
    IMLEC_GORUNUR = False

    def __init__(self, uygulama, macera):
        super().__init__(uygulama)
        self.macera = macera
        self.k = macera.kahraman
        self.dunya = macera.dunya_olustur()
        self.ses = uygulama.sesler
        self.zemin = zemin_ciz(self.dunya, self.dunya.bolum.tema)
        if not hasattr(uygulama, "karanlik"):
            uygulama.karanlik = karanlik_maskesi()
        self.kamera_x = self.k.x - GENISLIK / 2
        self.kamera_y = self.k.y - YUKSEKLIK / 2
        self.sure = 0.0
        self.parcaciklar, self.yazilar, self.olumler = [], [], []
        self.akis = []               # öldürme akışı [metin parçaları, yaş]
        self.hasar_toplami = {}      # hızlı silahlarda hasar sayıları birleştirilir
        self.klavye_modu = True      # True: nişan en yakın düşmana otomatik kilitlenir
        self.kilitli_hedef = None
        self.son_yon = (1.0, 0.0)
        self.onceki_konum = {}       # düşmanların hızını tahmin etmek için
        self.bildirim = None         # (başlık, alt yazı, renk, kalan süre)
        self.vurus_isareti = 0.0
        self.namlu = 0.0
        self.geri_tepme = 0.0
        self.sarsinti = 0.0
        self.kirmizi_flas = 0.0
        self.durum = "oyun"          # oyun, duraklat, bitti, olum
        self.bitis_sayaci = 0.0
        self.giris = 3.2
        self.bolum_oldurme = self.k.istatistik["oldurme"]
        self.bolum_atis, self.bolum_isabet = self.k.istatistik["atis"], self.k.istatistik["isabet"]
        self.bolum_alinan_hasar = self.k.istatistik["alinan_hasar"]
        self.denetleyici = BasarimDenetleyici(uygulama.kayit)
        self.basarim_kuyrugu = []    # [başarım, geçen süre]
        self.panel = None
        self.devam = Buton((0, 0, 300, 60), "Sonraki Bölüm  ›", (60, 130, 80), boyut=24)
        self.duraklat_butonlari = [Buton((GENISLIK // 2 - 150, 300, 300, 58), "Devam Et", (60, 130, 80)),
                                   Buton((GENISLIK // 2 - 150, 372, 300, 58), "Ana Menü", (120, 60, 60))]

    def imlec_gorunur_mu(self):                       # METOT EZME
        return self.durum != "oyun"

    # ------------------------------------------------------------ dönüşümler
    def ekrana(self, x, y):
        return int(x - self.kamera_x), int(y - self.kamera_y)

    def dunyaya(self, sx, sy):
        return sx + self.kamera_x, sy + self.kamera_y

    # ------------------------------------------------------------ girdi
    def olay_isle(self, olay):
        if self.durum == "duraklat":
            if self.duraklat_butonlari[0].olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE):
                self.durum = "oyun"
            elif self.duraklat_butonlari[1].olay_isle(olay):
                from arayuz.ekranlar import BaslangicEkrani
                self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))
            return
        if self.durum == "bitti":
            if self.panel and (self.devam.olay_isle(olay) or
                               (olay.type == pygame.KEYDOWN and olay.key in (pygame.K_RETURN, pygame.K_SPACE))):
                self.sonraki_bolum()
            return
        if self.durum != "oyun":
            return
        k, d = self.k, self.dunya
        if olay.type == pygame.MOUSEMOTION and (abs(olay.rel[0]) + abs(olay.rel[1])) > 3:
            self.klavye_modu = False
        if olay.type == pygame.KEYDOWN and olay.key in (pygame.K_x, pygame.K_UP, pygame.K_DOWN,
                                                        pygame.K_LEFT, pygame.K_RIGHT):
            self.klavye_modu = True
        if olay.type == pygame.KEYDOWN:
            if olay.key == pygame.K_ESCAPE:
                self.durum = "duraklat"
                k.tetik = False
            elif olay.key == pygame.K_r:
                k.sarjor_degistir(d)
            elif olay.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                if k.silah_sec(olay.key - pygame.K_1):
                    self.ses.cal("bos", 0.6)
            elif olay.key == pygame.K_e:
                d.silah_topla()
            elif olay.key == pygame.K_q:
                if k.iksir_ic():
                    self.ses.cal("iksir")
                    patlama(self.parcaciklar, *self.ekrana(k.x, k.y - 20), (120, 255, 140), 20, 140)
            elif olay.key in (pygame.K_SPACE, pygame.K_c):
                k.yetenegi_kullan(d)
            elif olay.key == pygame.K_TAB:
                if k.sonraki_silah(1):
                    self.ses.cal("bos", 0.6)
            elif olay.key == pygame.K_m:
                self.ses.sessiz = not self.ses.sessiz
                self.uygulama.kayit.ayar_degistir("ses", not self.ses.sessiz)
        elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 3:
            k.yetenegi_kullan(d)
        elif olay.type == pygame.MOUSEWHEEL:
            if k.sonraki_silah(-1 if olay.y > 0 else 1):
                self.ses.cal("bos", 0.6)

    def girdiyi_oku(self):
        k = self.k
        tuslar = pygame.key.get_pressed()
        k.hareket_x = (tuslar[pygame.K_d] or tuslar[pygame.K_RIGHT]) - (tuslar[pygame.K_a] or tuslar[pygame.K_LEFT])
        k.hareket_y = (tuslar[pygame.K_s] or tuslar[pygame.K_DOWN]) - (tuslar[pygame.K_w] or tuslar[pygame.K_UP])
        if k.hareket_x or k.hareket_y:
            u = math.hypot(k.hareket_x, k.hareket_y)
            self.son_yon = (k.hareket_x / u, k.hareket_y / u)
        fare_tetik = pygame.mouse.get_pressed()[0]
        if fare_tetik:
            self.klavye_modu = False
        if self.klavye_modu:
            # OTOMATİK NİŞAN: görüş alanındaki en yakın düşmana kilitlen
            hedef, en_yakin = None, 750
            for d in self.dunya.hedeflenebilir_dusmanlar:
                m = d.mesafe(k)
                if m < en_yakin:
                    hedef, en_yakin = d, m
            self.kilitli_hedef = hedef
            if hedef:
                # ÖNDEN NİŞAN: düşmanın hızını tahmin edip merminin varacağı ana göre nişan al
                ox, oy = self.onceki_konum.get(id(hedef), (hedef.x, hedef.y))
                dt = max(self.uygulama.dt, 1e-3)
                vx, vy = (hedef.x - ox) / dt, (hedef.y - oy) / dt
                sure = en_yakin / k.aktif_silah.MERMI_HIZI
                k.nisan_x = hedef.x + vx * sure * 0.8
                k.nisan_y = hedef.y - (40 if hedef.BOSS else 12) + vy * sure * 0.8
            else:
                k.nisan_x, k.nisan_y = k.x + self.son_yon[0] * 200, k.y + self.son_yon[1] * 200
            self.onceki_konum = {id(d): (d.x, d.y) for d in self.dunya.canli_dusmanlar}
        else:
            self.kilitli_hedef = None
            mx, my = pygame.mouse.get_pos()
            k.nisan_x, k.nisan_y = self.dunyaya(mx, my)
        k.tetik = fare_tetik or tuslar[pygame.K_x]

    # ------------------------------------------------------------ güncelleme
    def guncelle(self, dt):
        self.sure += dt
        if self.durum == "duraklat":
            for b in self.duraklat_butonlari:
                b.guncelle(dt)
            return
        if self.durum == "olum":
            dt *= 0.35   # ağır çekim
        if self.durum == "oyun":
            self.girdiyi_oku()
        self.dunya.guncelle(dt)
        self.olaylari_isle()

        # kamera: kahramanı ve biraz da nişan yönünü takip eder
        hx = self.k.x + (self.k.nisan_x - self.k.x) * 0.18 - GENISLIK / 2
        hy = self.k.y + (self.k.nisan_y - self.k.y) * 0.18 - YUKSEKLIK / 2
        self.kamera_x += (hx - self.kamera_x) * min(1, dt * 7)
        self.kamera_y += (hy - self.kamera_y) * min(1, dt * 7)
        self.kamera_x = max(-60, min(self.dunya.GENISLIK - GENISLIK + 60, self.kamera_x))
        self.kamera_y = max(-60, min(self.dunya.YUKSEKLIK - YUKSEKLIK + 60, self.kamera_y))

        for liste in (self.parcaciklar, self.yazilar):
            for e in liste:
                e.guncelle(dt)
        self.parcaciklar = [p for p in self.parcaciklar if not p.bitti_mi]
        self.yazilar = [y for y in self.yazilar if not y.bitti_mi]
        for hedef, kayit in list(self.hasar_toplami.items()):
            kayit[1] += dt
            if kayit[1] >= 0.12:
                miktar = kayit[0]
                sx, sy = self.ekrana(kayit[2], kayit[3])
                renk = (255, 230, 120) if miktar >= 40 else V.BEYAZ
                self.yazilar.append(YuzenYazi(str(miktar), sx + random.randint(-12, 12), sy - 50, renk,
                                              min(44, 24 + miktar // 6)))
                del self.hasar_toplami[hedef]
        for o in self.olumler:
            o[3] += dt
        self.olumler = [o for o in self.olumler if o[3] < 0.8]
        for a in self.akis:
            a[1] += dt
        self.akis = [a for a in self.akis if a[1] < 6]
        if self.bildirim:
            b = self.bildirim
            self.bildirim = (b[0], b[1], b[2], b[3] - dt) if b[3] > dt else None
        self.giris = max(0.0, self.giris - dt)
        for ad in ("vurus_isareti", "namlu", "sarsinti", "kirmizi_flas"):
            setattr(self, ad, max(0.0, getattr(self, ad) - dt))
        self.geri_tepme = max(0.0, self.geri_tepme - dt * 40)
        self.devam.guncelle(dt)

        if self.dunya.sonuc == "kazandi" and self.durum == "oyun":
            self.durum, self.bitis_sayaci = "bitti", 1.6
            self.k.tetik = False
            self.macera.bolum_kazanildi()
            self.basarimlari_denetle(bolum_bitti=self.dunya.bolum.no)
        for kayit in self.basarim_kuyrugu[:1]:
            kayit[1] += dt
        if self.basarim_kuyrugu and self.basarim_kuyrugu[0][1] > 3.4:
            self.basarim_kuyrugu.pop(0)
        elif self.dunya.sonuc == "kaybetti" and self.durum == "oyun":
            self.durum, self.bitis_sayaci = "olum", 2.2
        if self.durum in ("bitti", "olum") and self.bitis_sayaci > 0:
            self.bitis_sayaci -= dt / (0.35 if self.durum == "olum" else 1)
            if self.bitis_sayaci <= 0:
                if self.durum == "olum":
                    self.oyunu_bitir(False)
                else:
                    self.paneli_hazirla()

    def bildir(self, baslik, alt="", renk=V.ALTIN, sure=2.2):
        self.bildirim = (baslik, alt, renk, sure)

    def basarim_durumu(self, bolum_bitti=None, kazandi=False):
        """Başarımların koşullarını denetlemek için oyunun anlık durumunu hazırlar."""
        k = self.k
        atis = k.istatistik["atis"] - self.bolum_atis
        isabet = k.istatistik["isabet"] - self.bolum_isabet
        return bos_durum(oldurme=k.istatistik["oldurme"], seviye=k.seviye,
                         dolu_slot=sum(1 for s in k.silahlar if s), bolum_bitti=bolum_bitti,
                         bolum_hasarsiz=k.istatistik["alinan_hasar"] == self.bolum_alinan_hasar,
                         bolum_atis=atis, bolum_isabet_orani=100 * isabet / atis if atis else 0,
                         kazandi=kazandi, zorluk=self.macera.zorluk.KIMLIK)

    def basarimlari_denetle(self, bolum_bitti=None):
        for b in self.denetleyici.denetle(self.basarim_durumu(bolum_bitti)):
            self.basarim_kuyrugu.append([b, 0.0])
            self.ses.cal("seviye", 0.7)

    def olaylari_isle(self):
        k = self.k
        for tur, v in self.dunya.olaylari_al():
            if "x" in v:
                sx, sy = self.ekrana(v["x"], v["y"])
            if tur == "ates":
                silah = v["silah"]
                self.ses.cal({"tabanca": "tabanca", "tufek": "tufek", "asa": "asa", "pompali": "pompali",
                              "arbalet": "arbalet", "buzasa": "asa"}.get(silah, "tabanca"), 0.55)
                self.namlu = 0.06
                self.geri_tepme = {"pompali": 14, "arbalet": 12, "tufek": 5, "asa": 3}.get(silah, 6)
                if silah in ("pompali", "arbalet"):
                    self.sarsinti = max(self.sarsinti, 0.12)
            elif tur == "bos_sarjor":
                self.ses.cal("bos", 0.5, 0.25)
            elif tur == "sarjor":
                self.ses.cal("sarjor", 0.6)
            elif tur == "duvara_carpti":
                for _ in range(4):
                    a = random.uniform(0, math.tau)
                    self.parcaciklar.append(Parcacik(sx, sy, math.cos(a) * 90, math.sin(a) * 90, v["renk"], 0.25, 2))
            elif tur == "vurus":
                kayit = self.hasar_toplami.setdefault(v["hedef"], [0, 0.0, 0, 0])
                kayit[0] += v["miktar"]
                kayit[2], kayit[3] = v["x"], v["y"]
                self.vurus_isareti = 0.15
                self.ses.cal("vurus", 0.35, 0.04)
                for _ in range(5):
                    a = random.uniform(0, math.tau)
                    self.parcaciklar.append(Parcacik(sx, sy - 10, math.cos(a) * 140, math.sin(a) * 140,
                                                     (200, 40, 50) if not v.get("boss") else (255, 140, 40),
                                                     0.4, 3, 300))
            elif tur == "olum":
                self.basarimlari_denetle()
                self.olumler.append([v["sinif"], v["x"], v["y"], 0.0, v["sola"]])
                self.akis.append([(k.isim, v["kaynak"], v["isim"]), 0.0])
                self.akis = self.akis[-5:]
                patlama(self.parcaciklar, sx, sy - 20, (170, 30, 40), 22, 230)
                self.leke_birak(v["x"], v["y"], 30 if not v["boss"] else 120)
                self.ses.cal("olum", 0.5)
                if v["boss"]:
                    self.sarsinti = 1.0
                    self.ses.cal("patlama", 0.9)
                    for _ in range(6):
                        patlama(self.parcaciklar, sx + random.randint(-80, 80), sy - random.randint(0, 120),
                                random.choice([(255, 140, 40), (255, 220, 120), (200, 40, 40)]), 30, 420)
            elif tur == "kahraman_vuruldu":
                self.yazilar.append(YuzenYazi(f"-{v['miktar']}", sx, sy - 70, (255, 80, 80), 28))
                self.kirmizi_flas = 0.3
                self.sarsinti = max(self.sarsinti, 0.18)
                self.ses.cal("hasar", 0.7, 0.08)
            elif tur == "kahraman_oldu":
                self.ses.cal("olum", 0.9)
                self.bildir("ÖLDÜN", f"{v['kaynak']} seni alt etti", (230, 70, 70), 4)
            elif tur == "toplandi":
                if v["esya"] == "silah":
                    self.basarimlari_denetle()
                self.yazilar.append(YuzenYazi(v["mesaj"], sx, sy - 30, (255, 240, 170), 22))
                self.ses.cal("topla", 0.6)
            elif tur == "seviye":
                self.basarimlari_denetle()
                self.bildir(f"SEVİYE {v['seviye']}!", "Can ve hasar arttı", V.ALTIN, 2.0)
                self.ses.cal("seviye", 0.6)
                patlama(self.parcaciklar, sx, sy - 30, V.ALTIN, 40, 300)
            elif tur == "yetenek":
                self.ses.cal("yetenek", 0.7)
                renk = {"Savasci": (220, 220, 255), "Buyucu": (255, 140, 40), "Okcu": (140, 255, 150)}[v["sinif"]]
                patlama(self.parcaciklar, sx, sy - 20, renk, 35, 320)
            elif tur == "dalga":
                self.bildir(f"DALGA {v['no']} / {v['toplam']}", "Düşmanlar geliyor!", (240, 120, 100), 2.0)
                self.ses.cal("dalga", 0.6)
            elif tur == "bolum_bitti":
                self.ses.cal("zafer", 0.7)
            elif tur == "dogdu":
                for _ in range(14):
                    a = random.uniform(0, math.tau)
                    self.parcaciklar.append(Parcacik(sx + math.cos(a) * 30, sy + math.sin(a) * 30 - 20,
                                                     -math.cos(a) * 60, -math.sin(a) * 60 - 40,
                                                     (170, 90, 255), 0.6, 4))
                self.ses.cal("dogdu", 0.35, 0.1)
                if v.get("boss"):
                    self.sarsinti = 0.8
                    self.ses.cal("kukreme", 0.9)
                    self.bildir("KIZIL EJDERHA", "Zindanın efendisi uyandı!", (255, 90, 60), 3)
            elif tur == "ork_hazirlaniyor":
                self.ses.cal("ork", 0.5, 0.2)
            elif tur == "kukreme":
                self.ses.cal("kukreme", 0.6)
                self.sarsinti = max(self.sarsinti, 0.4)
            elif tur == "boss_ofkelendi":
                self.bildir("EJDERHA ÖFKELENDİ!", "Saldırıları hızlandı", (255, 80, 60), 2.5)
                self.ses.cal("kukreme", 1.0)
                self.sarsinti = 0.7
            elif tur == "cagri":
                patlama(self.parcaciklar, sx, sy, (170, 90, 255), 30, 260)
            elif tur == "bolge_daraliyor":
                self.bildir("GÜVENLİ BÖLGE DARALIYOR!", "Mavi alanın dışında kalma!", (110, 170, 255), 2.5)
                self.ses.cal("alarm", 0.5)
            elif tur == "dusman_ates":
                self.ses.cal("dusman_ates", 0.3, 0.05)
            elif tur == "etki_vurus":
                renk = (255, 150, 60) if v["tur"] == "Yanma" else (140, 240, 100)
                self.yazilar.append(YuzenYazi(str(v["miktar"]), sx + random.randint(-14, 14), sy - 46, renk, 18))
            elif tur == "golge_kayboldu":
                patlama(self.parcaciklar, sx, sy - 20, (90, 60, 140), 18, 160)
                self.ses.cal("dogdu", 0.3, 0.1)
            elif tur == "golge_belirdi":
                patlama(self.parcaciklar, sx, sy - 20, (200, 130, 255), 22, 200)
                self.ses.cal("ork", 0.45, 0.1)
            elif tur == "sifa":
                ksx, ksy = self.ekrana(v["kx"], v["ky"])
                for i in range(12):
                    t = i / 11
                    self.parcaciklar.append(Parcacik(ksx + (sx - ksx) * t, ksy - 30 + (sy - ksy) * t,
                                                     random.uniform(-20, 20), random.uniform(-60, -20),
                                                     (120, 255, 140), 0.5, 3))
                if v["miktar"]:
                    self.yazilar.append(YuzenYazi(f"+{v['miktar']}", sx, sy - 60, (120, 255, 140), 20))

    def leke_birak(self, x, y, boyut):
        """Ölen düşmanın yerine zemine kalıcı bir leke çizer."""
        rnd = random.Random(int(x * 7 + y))
        for _ in range(6):
            r = rnd.randint(boyut // 4, boyut // 2)
            pygame.draw.circle(self.zemin, (52, 14, 20), (int(x + rnd.randint(-boyut // 2, boyut // 2)),
                                                          int(y + rnd.randint(-boyut // 4, boyut // 4))), r)

    # ------------------------------------------------------------ bölüm sonu
    def paneli_hazirla(self):
        k = self.k
        atis = k.istatistik["atis"] - self.bolum_atis
        isabet = k.istatistik["isabet"] - self.bolum_isabet
        oran = int(100 * isabet / atis) if atis else 0
        satirlar = [("Süre", f"{int(self.dunya.sure // 60)}:{int(self.dunya.sure % 60):02d}"),
                    ("Öldürme", str(k.istatistik["oldurme"] - self.bolum_oldurme)),
                    ("İsabet oranı", f"%{oran}"),
                    ("Seviye", str(k.seviye))]
        if not self.macera.son_bolum_mu:
            satirlar.append(("Kamp ateşi", "+%35 can, +cephane"))
        self.panel = satirlar
        self.devam.metin = "Zaferi Gör  ›" if self.macera.son_bolum_mu else "Sonraki Bölüm  ›"
        pygame.mouse.set_visible(True)

    def sonraki_bolum(self):
        if self.macera.son_bolum_mu:
            self.macera.toplam_sure += self.dunya.sure
            self.oyunu_bitir(True)
        else:
            self.macera.bolumu_bitir(self.dunya)
            self.panel = None
            self.uygulama.ekran_degistir(ArenaEkrani(self.uygulama, self.macera))

    def oyunu_bitir(self, kazandi):
        from arayuz.ekranlar import SonucEkrani
        if not kazandi:
            self.macera.toplam_sure += self.dunya.sure
        self.durum = "gecis"
        self.uygulama.ekran_degistir(SonucEkrani(self.uygulama, self.macera, kazandi))

    # ============================================================ ÇİZİM
    def ciz(self, ana):
        yuzey = self.uygulama.tuval
        yuzey.fill((14, 12, 20))
        kx, ky = int(self.kamera_x), int(self.kamera_y)
        yuzey.blit(self.zemin, (max(0, -kx), max(0, -ky)), pygame.Rect(max(0, kx), max(0, ky), GENISLIK, YUKSEKLIK))
        self.bolge_ciz(yuzey)
        self.ganimetleri_ciz(yuzey)
        self.dunya_nesnelerini_ciz(yuzey)
        self.mermileri_ciz(yuzey)
        for p in self.parcaciklar:
            p.ciz(yuzey)
        # karanlık
        kx, ky = self.ekrana(self.k.x, self.k.y - 20)
        yuzey.blit(self.uygulama.karanlik, (kx - GENISLIK, ky - YUKSEKLIK))
        for y in self.yazilar:
            y.ciz(yuzey)
        if self.kirmizi_flas > 0:
            katman = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
            a = int(120 * self.kirmizi_flas / 0.3)
            for i in range(18):
                pygame.draw.rect(katman, (200, 20, 30, int(a * (1 - i / 18))), (i * 6, i * 6, GENISLIK - i * 12,
                                                                               YUKSEKLIK - i * 12), 6)
            yuzey.blit(katman, (0, 0))
        self.hud_ciz(yuzey)
        if self.durum == "oyun":
            if self.klavye_modu:
                self.kilit_ciz(yuzey)
            else:
                self.nisangah_ciz(yuzey)
        if self.durum == "duraklat":
            self.duraklat_ciz(yuzey)
        if self.panel:
            self.panel_ciz(yuzey)

        dx = dy = 0
        if self.sarsinti > 0:
            g = min(12, self.sarsinti * 22)
            dx, dy = random.uniform(-g, g), random.uniform(-g, g)
        ana.fill((0, 0, 0))
        ana.blit(yuzey, (dx, dy))

    # ------------------------------------------------------------ dünya
    def bolge_ciz(self, yuzey):
        b = self.dunya.bolge
        if not b:
            return
        katman = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
        katman.fill((40, 90, 230, 70))
        merkez = self.ekrana(b.x, b.y)
        pygame.draw.circle(katman, (0, 0, 0, 0), merkez, int(b.yaricap))
        yuzey.blit(katman, (0, 0))
        pygame.draw.circle(yuzey, (120, 180, 255), merkez, int(b.yaricap), 4)
        if b.daraliyor_mu or not b.bitti_mi:
            pygame.draw.circle(yuzey, (240, 240, 255), merkez, int(b.hedef_yaricap), 2)

    def ganimetleri_ciz(self, yuzey):
        for g in self.dunya.ganimetler:
            sx, sy = self.ekrana(g.x, g.y)
            if not (-60 < sx < GENISLIK + 60 and -60 < sy < YUKSEKLIK + 60):
                continue
            zipla = math.sin(g.zaman * 3 + g.x) * 4
            isik = isik_yuzeyi(34, g.RENK)
            yuzey.blit(isik, isik.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.ellipse(yuzey, (10, 8, 14), (sx - 18, sy + 8, 36, 10))
            if isinstance(g, SilahGanimeti):
                s = V.sprite(g.silah.TUR, 3)
                yuzey.blit(s, s.get_rect(center=(sx, sy - 6 + zipla)))
                if g.mesafe(self.k) < 220:
                    metin_ciz(yuzey, g.silah.AD, V.yazi_tipi(14, True), g.RENK, (sx, sy - 40 + zipla), "orta")
            else:
                s = V.sprite(ESYA_SPRITE[type(g)], 3)
                yuzey.blit(s, s.get_rect(center=(sx, sy - 6 + zipla)))

    def dunya_nesnelerini_ciz(self, yuzey):
        cizilecek = []
        for e in self.dunya.engeller:
            cizilecek.append((e[1] + e[3], "engel", e))
        for d in self.dunya.dusmanlar:
            cizilecek.append((d.y, "karakter", d))
        if self.k.hayatta_mi:
            cizilecek.append((self.k.y, "kahraman", self.k))
        for o in self.olumler:
            cizilecek.append((o[2], "olum", o))
        cizilecek.sort(key=lambda c: c[0])
        for _, tur, nesne in cizilecek:
            if tur == "engel":
                self.engel_ciz(yuzey, nesne)
            elif tur == "olum":
                self.olum_ciz(yuzey, nesne)
            else:
                self.karakter_ciz(yuzey, nesne)
        if not self.k.hayatta_mi:
            sx, sy = self.ekrana(self.k.x, self.k.y)
            s = pygame.transform.rotate(V.sprite(sprite_adi(self.k), 4), 90)
            yuzey.blit(s, s.get_rect(midbottom=(sx, sy + 10)))

    def engel_ciz(self, yuzey, e):
        x, y, w, h = e
        sx, sy = self.ekrana(x, y)
        if not (-200 < sx < GENISLIK + 50 and -200 < sy < YUKSEKLIK + 100):
            return
        yuk = 54
        pygame.draw.rect(yuzey, (8, 6, 12), (sx + 6, sy + 10, w, h), border_radius=6)        # gölge
        pygame.draw.rect(yuzey, (52, 46, 62), (sx, sy + h - yuk, w, yuk), border_radius=4)  # ön yüz
        for by in range(sy + h - yuk + 4, sy + h - 6, 16):
            pygame.draw.line(yuzey, (40, 35, 48), (sx + 4, by), (sx + w - 4, by), 2)
        pygame.draw.rect(yuzey, (88, 80, 100), (sx, sy - yuk, w, h), border_radius=6)        # üst yüz
        pygame.draw.rect(yuzey, (110, 100, 124), (sx + 4, sy - yuk + 4, w - 8, 6), border_radius=3)
        pygame.draw.rect(yuzey, (30, 26, 36), (sx, sy - yuk, w, h + yuk), 2, border_radius=6)

    def karakter_ciz(self, yuzey, c):
        sx, sy = self.ekrana(c.x, c.y)
        if not (-200 < sx < GENISLIK + 200 and -200 < sy < YUKSEKLIK + 250):
            return
        ad = sprite_adi(c)
        olcek = OLCEK.get(ad, 4)
        zipla = -abs(math.sin(self.sure * 13 + c.x * 0.01)) * 5 if c.hareket_ediyor else math.sin(self.sure * 2.5) * 1.5
        gorunurluk = getattr(c, "gorunurluk", 1.0)
        s = V.sprite(ad, olcek, yansit=(c.sola_bakiyor if ad != "Ejderha" else not c.sola_bakiyor))
        rect = s.get_rect(midbottom=(sx, sy + 10 + zipla))
        if gorunurluk <= 0.02:
            # tamamen görünmez Gölge: sadece havada hafif bir titreşim belli olur
            if random.random() < 0.3:
                self.parcaciklar.append(Parcacik(sx + random.randint(-14, 14), sy - random.randint(5, 50),
                                                 0, -30, (70, 50, 110), 0.35, 2))
            return
        if gorunurluk < 1:
            s = s.copy()
            s.set_alpha(int(255 * gorunurluk))
        golge_g = 44 if olcek <= 4 else olcek * 14
        pygame.draw.ellipse(yuzey, (8, 6, 12), (sx - golge_g // 2, sy + 4, golge_g, golge_g // 3))

        # hazırlanan düşman (Ork hücumu, Ejderha nefesi) kırmızı yanıp söner
        if getattr(c, "hazirlaniyor", False):
            parilti = isik_yuzeyi(int(olcek * 18), (255, 60, 40))
            yuzey.blit(parilti, parilti.get_rect(center=rect.center), special_flags=pygame.BLEND_RGB_ADD)
            metin_ciz(yuzey, "!", V.yazi_tipi(34, True), (255, 70, 60), (sx, rect.y - 40), "orta")
        if isinstance(c, Ork) and c.hucumda_mi:
            for i in range(3):
                pygame.draw.line(yuzey, (200, 200, 220), (sx - 30 - i * 8, rect.y + 20 + i * 14),
                                 (sx - 60 - i * 8, rect.y + 20 + i * 14), 2)
        korunuyor = c is self.k and getattr(c, "korunuyor_mu", False)
        if not (korunuyor and int(self.sure * 30) % 2):
            yuzey.blit(s, rect)
        if c.vurulma_efekti > 0:
            beyaz = V.sprite(ad, olcek, yansit=(c.sola_bakiyor if ad != "Ejderha" else not c.sola_bakiyor),
                             beyaz=True).copy()
            beyaz.set_alpha(int((70 if getattr(c, "BOSS", False) else 210) * c.vurulma_efekti / 0.12))
            yuzey.blit(beyaz, rect)
        self.etkileri_ciz(yuzey, c, ad, olcek, rect)
        if c is self.k:
            self.silah_ciz(yuzey, sx, sy)
            if c.dokunulmaz:
                pygame.draw.circle(yuzey, (180, 200, 255), (sx, sy - 30), 46, 3)
        elif not c.BOSS and c.can < c.max_can:
            gen = 46
            oran = c.can / c.max_can
            pygame.draw.rect(yuzey, (10, 8, 14), (sx - gen // 2 - 1, rect.y - 12, gen + 2, 7))
            pygame.draw.rect(yuzey, (220, 60, 60), (sx - gen // 2, rect.y - 11, int(gen * oran), 5))

    def etkileri_ciz(self, yuzey, c, ad, olcek, rect):
        """Donmuş karakter buz mavisine, yanan karakter turuncuya boyanır; üstünden parçacık çıkar."""
        for etki in c.etkiler:
            renkli = V.sprite(ad, olcek, yansit=(c.sola_bakiyor if ad != "Ejderha" else not c.sola_bakiyor),
                              beyaz=True).copy()
            renkli.fill((*etki.RENK, 255), special_flags=pygame.BLEND_RGBA_MULT)
            renkli.set_alpha(int(60 + 25 * math.sin(self.sure * 8)))
            yuzey.blit(renkli, rect)
            if random.random() < (0.5 if isinstance(etki, Yanma) else 0.2):
                x = rect.centerx + random.randint(-rect.width // 3, rect.width // 3)
                y = rect.y + random.randint(rect.height // 4, rect.height - 6)
                vy = -90 if isinstance(etki, Yanma) else (-40 if isinstance(etki, Zehir) else 30)
                self.parcaciklar.append(Parcacik(x, y, random.uniform(-15, 15), vy, etki.RENK, 0.45, 3))

    def silah_ciz(self, yuzey, sx, sy):
        k = self.k
        silah = k.aktif_silah
        aci = k.nisan_acisi
        s = V.sprite(silah.TUR, 3)
        if k.sola_bakiyor:
            s = pygame.transform.flip(s, False, True)
        geri = self.geri_tepme
        merkez_x = sx + math.cos(aci) * (22 - geri)
        merkez_y = sy - 26 + math.sin(aci) * (22 - geri)
        donmus = pygame.transform.rotate(s, -math.degrees(aci))
        yuzey.blit(donmus, donmus.get_rect(center=(merkez_x, merkez_y)))
        if self.namlu > 0:
            ux = merkez_x + math.cos(aci) * (s.get_width() / 2 + 6)
            uy = merkez_y + math.sin(aci) * (s.get_width() / 2 + 6)
            parilti = isik_yuzeyi(46, silah.RENK)
            yuzey.blit(parilti, parilti.get_rect(center=(ux, uy)), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.circle(yuzey, (255, 250, 220), (int(ux), int(uy)), 7)
            pygame.draw.circle(yuzey, silah.RENK, (int(ux), int(uy)), 11, 3)
        if silah.dolduruluyor_mu:
            r = pygame.Rect(sx - 24, sy - 104, 48, 48)
            pygame.draw.arc(yuzey, (60, 56, 70), r, 0, math.tau, 4)
            pygame.draw.arc(yuzey, V.BEYAZ, r, math.pi / 2, math.pi / 2 + math.tau * silah.dolum_orani, 4)

    def olum_ciz(self, yuzey, o):
        ad, x, y, t, sola = o
        sx, sy = self.ekrana(x, y)
        olcek = OLCEK.get(ad, 4)
        s = V.sprite(ad, olcek, yansit=(sola if ad != "Ejderha" else not sola)).copy()
        s = pygame.transform.rotate(s, (-90 if sola else 90) * min(1, t * 4))
        s.set_alpha(int(255 * max(0, 1 - t / 0.8)))
        yuzey.blit(s, s.get_rect(midbottom=(sx, sy + 12)))

    def mermileri_ciz(self, yuzey):
        for m in self.dunya.mermiler:
            sx, sy = self.ekrana(m.x, m.y)
            if not (-30 < sx < GENISLIK + 30 and -30 < sy < YUKSEKLIK + 30):
                continue
            hiz = math.hypot(m.vx, m.vy) or 1
            yx, yy = m.vx / hiz, m.vy / hiz
            if m.tur in ("ok",):
                pygame.draw.line(yuzey, (230, 220, 200), (sx - yx * 24, sy - yy * 24), (sx, sy), 3)
                pygame.draw.circle(yuzey, m.renk, (sx, sy), 4)
            elif m.tur == "kemik":
                a = self.sure * 15
                ux, uy = math.cos(a) * 8, math.sin(a) * 8
                pygame.draw.line(yuzey, m.renk, (sx - ux, sy - uy), (sx + ux, sy + uy), 4)
                pygame.draw.circle(yuzey, m.renk, (int(sx - ux), int(sy - uy)), 3)
                pygame.draw.circle(yuzey, m.renk, (int(sx + ux), int(sy + uy)), 3)
            elif m.tur == "yildirim":
                parilti = isik_yuzeyi(16, m.renk)
                yuzey.blit(parilti, parilti.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
                pygame.draw.line(yuzey, (230, 250, 255), (sx - yx * 14, sy - yy * 14), (sx, sy), 3)
            elif m.tur == "sacma":
                pygame.draw.circle(yuzey, m.renk, (sx, sy), 4)
            elif m.tur == "buz":
                parilti = isik_yuzeyi(22, m.renk)
                yuzey.blit(parilti, parilti.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
                a = self.sure * 10
                for i in range(3):    # dönen kar tanesi
                    ux, uy = math.cos(a + i * math.pi / 3) * 8, math.sin(a + i * math.pi / 3) * 8
                    pygame.draw.line(yuzey, (230, 250, 255), (sx - ux, sy - uy), (sx + ux, sy + uy), 2)
            elif m.tur == "zehir":
                parilti = isik_yuzeyi(30, m.renk)
                yuzey.blit(parilti, parilti.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
                pygame.draw.circle(yuzey, (60, 140, 40), (sx, sy), 10)
                pygame.draw.circle(yuzey, m.renk, (sx, sy), 7)
                pygame.draw.circle(yuzey, (220, 255, 200), (sx - 3, sy - 3), 2)
            else:   # buyu, ates
                boyut = 7 if m.sahip == "dusman" else 5
                parilti = isik_yuzeyi(boyut * 4, m.renk)
                yuzey.blit(parilti, parilti.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
                pygame.draw.line(yuzey, m.renk, (sx - yx * boyut * 2.5, sy - yy * boyut * 2.5), (sx, sy), boyut)
                pygame.draw.circle(yuzey, (255, 250, 230), (sx, sy), boyut - 2)

    # ------------------------------------------------------------ HUD
    def hud_ciz(self, yuzey):
        k, d = self.k, self.dunya
        # --- üst orta: bölüm + kalan düşman
        z = self.macera.zorluk
        metin_ciz(yuzey, f"BÖLÜM {d.bolum.no}  •  {d.bolum.ad.upper()}", V.yazi_tipi(15, True), (220, 210, 200),
                  (GENISLIK // 2, 12), "orta")
        if z.KIMLIK != "normal":
            metin_ciz(yuzey, z.AD.upper(), V.yazi_tipi(13, True), z.RENK, (GENISLIK // 2 + 150, 46), "sol", False)
        kutu = pygame.Rect(GENISLIK // 2 - 60, 34, 120, 40)
        panel_ciz(yuzey, kutu, (15, 12, 20), (90, 80, 100), 190, 8)
        metin_ciz(yuzey, str(d.kalan_dusman), V.yazi_tipi(24, True), V.BEYAZ, (kutu.x + 40, kutu.y + 5), "orta")
        metin_ciz(yuzey, "KALAN", V.yazi_tipi(13, True), V.GRI, (kutu.x + 84, kutu.y + 12), "orta", False)
        y_alt = 82
        if d.bolge and d.sonuc is None:
            b = d.bolge
            if b.daraliyor_mu:
                yazi, renk = "BÖLGE DARALIYOR!", (140, 190, 255)
            elif not b.bitti_mi:
                yazi, renk = f"Bölge {int(b.kalan_sure // 60)}:{int(b.kalan_sure % 60):02d} sonra daralacak", (170, 200, 240)
            else:
                yazi, renk = "", V.BEYAZ
            if yazi:
                metin_ciz(yuzey, yazi, V.yazi_tipi(17, True), renk, (GENISLIK // 2, y_alt), "orta")
                y_alt += 26
            if not b.icinde_mi(k.x, k.y) and k.hayatta_mi:
                nabiz = 0.6 + 0.4 * math.sin(self.sure * 10)
                metin_ciz(yuzey, "BÖLGENİN DIŞINDASIN!", V.yazi_tipi(20, True),
                          (int(255 * nabiz), 90, 90), (GENISLIK // 2, y_alt), "orta")
                y_alt += 28
        boss = d.boss
        if boss and boss.hayatta_mi:
            gen = 560
            x = GENISLIK // 2 - gen // 2
            metin_ciz(yuzey, boss.isim.upper() + ("  •  ÖFKELİ" if boss.ikinci_evre_mi else ""),
                      V.yazi_tipi(16, True, True), (255, 170, 150), (GENISLIK // 2, y_alt), "orta")
            pygame.draw.rect(yuzey, (10, 8, 14), (x - 3, y_alt + 24, gen + 6, 18), border_radius=4)
            pygame.draw.rect(yuzey, (200, 40, 40), (x, y_alt + 27, int(gen * boss.can / boss.max_can), 12),
                             border_radius=3)

        # --- sağ üst: mini harita + öldürme akışı
        self.mini_harita_ciz(yuzey)
        y = 186
        for (oldiren, silah, olen), yas in reversed(self.akis):
            alfa = 1.0 if yas < 5 else max(0, 6 - yas)
            parcalar = [(oldiren, (255, 255, 255)), (f"  [{silah}]  ", (170, 165, 180)), (olen, (255, 120, 110))]
            font = V.yazi_tipi(15, True)
            toplam = sum(font.size(p)[0] for p, _ in parcalar)
            x = GENISLIK - 16 - toplam
            arka = pygame.Surface((toplam + 16, 24), pygame.SRCALPHA)
            arka.fill((0, 0, 0, int(130 * alfa)))
            yuzey.blit(arka, (x - 8, y - 2))
            for p, renk in parcalar:
                r = font.render(p, True, renk)
                r.set_alpha(int(255 * alfa))
                yuzey.blit(r, (x, y))
                x += r.get_width()
            y += 28

        # --- alt orta: can ve zırh
        gen, x, y = 380, GENISLIK // 2 - 190, YUKSEKLIK - 46
        oran = k.can / k.max_can
        renk = (235, 235, 235) if oran > 0.3 else (230, 70, 70)
        pygame.draw.rect(yuzey, (10, 8, 14), (x - 3, y - 3, gen + 6, 24), border_radius=5)
        pygame.draw.rect(yuzey, (45, 40, 52), (x, y, gen, 18), border_radius=4)
        pygame.draw.rect(yuzey, renk, (x, y, int(gen * oran), 18), border_radius=4)
        metin_ciz(yuzey, f"{k.can} / {k.max_can}", V.yazi_tipi(14, True), (30, 26, 36) if oran > 0.5 else V.BEYAZ,
                  (GENISLIK // 2, y + 1), "orta", golge=False)
        if k.zirh > 0:
            pygame.draw.rect(yuzey, (10, 8, 14), (x - 3, y - 15, gen + 6, 10), border_radius=4)
            pygame.draw.rect(yuzey, (80, 140, 240), (x, y - 13, int(gen * k.zirh / k.MAX_ZIRH), 6), border_radius=3)
            zs = V.sprite("zirh", 2)
            yuzey.blit(zs, zs.get_rect(midright=(x - 8, y - 10)))
        # kahramanın üzerindeki etkiler (DONMUŞ, ZEHİRLİ...)
        ex = x
        for etki in k.etkiler:
            yazi = ETKI_SIMGESI.get(type(etki), etki.AD.upper())
            font = V.yazi_tipi(13, True)
            g = font.size(yazi)[0] + 16
            ey = y - 44
            pygame.draw.rect(yuzey, tuple(c // 3 for c in etki.RENK), (ex, ey, g, 22), border_radius=11)
            pygame.draw.rect(yuzey, etki.RENK, (ex, ey, g, 22), 2, border_radius=11)
            metin_ciz(yuzey, yazi, font, etki.RENK, (ex + g // 2, ey + 3), "orta", False)
            ex += g + 6
        # seviye / tecrübe
        metin_ciz(yuzey, f"Sv. {k.seviye}", V.yazi_tipi(14, True), V.ALTIN, (x, y + 22))
        pygame.draw.rect(yuzey, (30, 26, 36), (x + 52, y + 29, gen - 52, 4))
        pygame.draw.rect(yuzey, V.ALTIN, (x + 52, y + 29, int((gen - 52) * k.tecrube / k.sonraki_seviye), 4))
        # etkileşim ipucu
        yakin = d.yakindaki_silah()
        if yakin and k.hayatta_mi:
            metin_ciz(yuzey, f"[E]  {yakin.silah.AD} al", V.yazi_tipi(20, True), (255, 240, 180),
                      (GENISLIK // 2, y - 64), "orta")
        elif k.aktif_silah.sarjordaki == 0 and not k.aktif_silah.dolduruluyor_mu and not k.tetik:
            yazi = "[R] Şarjör değiştir" if (k.aktif_silah.sinirsiz_mi or k.aktif_silah.yedek > 0) else "Cephane bitti! Silah değiştir"
            metin_ciz(yuzey, yazi, V.yazi_tipi(20, True), (255, 150, 120), (GENISLIK // 2, y - 64), "orta")

        # --- sol alt: yetenek + iksir
        merkez = (70, YUKSEKLIK - 70)
        pygame.draw.circle(yuzey, (20, 17, 28), merkez, 40)
        renk = {"Savasci": (190, 70, 70), "Buyucu": (130, 80, 200), "Okcu": (60, 150, 80)}[sprite_adi(k)]
        if k.yetenek_hazir_mi:
            parilti = isik_yuzeyi(70, renk)
            yuzey.blit(parilti, parilti.get_rect(center=merkez), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.circle(yuzey, renk, merkez, 36)
        else:
            pygame.draw.circle(yuzey, tuple(c // 3 for c in renk), merkez, 36)
            r = pygame.Rect(0, 0, 76, 76)
            r.center = merkez
            pygame.draw.arc(yuzey, renk, r, math.pi / 2, math.pi / 2 + math.tau * k.yetenek_orani, 5)
        pygame.draw.circle(yuzey, V.ALTIN if k.yetenek_hazir_mi else (90, 80, 100), merkez, 40, 3)
        ks = V.sprite(sprite_adi(k), 2)
        yuzey.blit(ks, ks.get_rect(center=merkez))
        metin_ciz(yuzey, k.YETENEK_ADI, V.yazi_tipi(15, True), V.BEYAZ, (118, YUKSEKLIK - 96))
        metin_ciz(yuzey, "[C]" if k.yetenek_hazir_mi else "bekleniyor...", V.yazi_tipi(13, True),
                  V.ALTIN if k.yetenek_hazir_mi else V.SOLUK, (118, YUKSEKLIK - 76), golge=False)
        iks = V.sprite("iksir", 3)
        yuzey.blit(iks, (120, YUKSEKLIK - 54))
        metin_ciz(yuzey, f"x{k.iksir}", V.yazi_tipi(18, True), V.BEYAZ, (150, YUKSEKLIK - 50))
        metin_ciz(yuzey, "[Q]", V.yazi_tipi(13, True), V.SOLUK, (186, YUKSEKLIK - 46), golge=False)

        # --- sağ alt: silah yuvaları
        for i, silah in enumerate(k.silahlar):
            aktif = i == k.aktif_slot
            r = pygame.Rect(GENISLIK - 3 * 132 - 14 + i * 132, YUKSEKLIK - 84 - (8 if aktif else 0), 124, 70)
            panel_ciz(yuzey, r, (20, 17, 28), V.ALTIN if aktif else (70, 64, 80), 210 if aktif else 150, 8,
                      3 if aktif else 1)
            metin_ciz(yuzey, str(i + 1), V.yazi_tipi(12, True), V.SOLUK, (r.x + 7, r.y + 4), golge=False)
            if silah:
                s = V.sprite(silah.TUR, 3)
                yuzey.blit(s, s.get_rect(center=(r.centerx, r.y + 28)))
                if aktif:
                    yedek = "∞" if silah.sinirsiz_mi else str(silah.yedek)
                    yazi = f"{silah.sarjordaki} / {yedek}"
                    renk = (255, 110, 100) if silah.sarjordaki == 0 else V.BEYAZ
                    metin_ciz(yuzey, yazi, V.yazi_tipi(17, True), renk, (r.centerx, r.bottom - 25), "orta")
                else:
                    metin_ciz(yuzey, silah.AD, V.yazi_tipi(11), V.GRI, (r.centerx, r.bottom - 20), "orta", False)
        aktif_silah = k.aktif_silah
        metin_ciz(yuzey, aktif_silah.AD, V.yazi_tipi(16, True), aktif_silah.RENK,
                  (GENISLIK - 14, YUKSEKLIK - 118), "sag")

        self.basarim_bildirimi_ciz(yuzey)

        # --- bildirim ve bölüm girişi
        if self.bildirim:
            baslik, alt, renk, kalan = self.bildirim
            alfa = min(1, kalan / 0.4)
            font = V.yazi_tipi(46, True, True)
            r = font.render(baslik, True, renk)
            g = font.render(baslik, True, (0, 0, 0))
            r.set_alpha(int(255 * alfa))
            g.set_alpha(int(200 * alfa))
            yuzey.blit(g, g.get_rect(center=(GENISLIK // 2 + 3, 213)))
            yuzey.blit(r, r.get_rect(center=(GENISLIK // 2, 210)))
            if alt:
                a = V.yazi_tipi(20, True).render(alt, True, V.BEYAZ)
                a.set_alpha(int(255 * alfa))
                yuzey.blit(a, a.get_rect(center=(GENISLIK // 2, 252)))
        if self.giris > 0:
            alfa = min(1, self.giris / 0.6)
            katman = pygame.Surface((GENISLIK, 150), pygame.SRCALPHA)
            katman.fill((0, 0, 0, int(150 * alfa)))
            yuzey.blit(katman, (0, YUKSEKLIK // 2 - 110))
            for metin, font, renk, yy in [(f"BÖLÜM {d.bolum.no}", V.yazi_tipi(22, True), V.ALTIN_KOYU, -96),
                                          (d.bolum.ad, V.yazi_tipi(52, True, True), V.ALTIN, -66),
                                          (d.bolum.aciklama, V.yazi_tipi(19), V.BEYAZ, 0)]:
                r = font.render(metin, True, renk)
                r.set_alpha(int(255 * alfa))
                yuzey.blit(r, r.get_rect(midtop=(GENISLIK // 2, YUKSEKLIK // 2 + yy)))

    def basarim_bildirimi_ciz(self, yuzey):
        """Yeni açılan başarım sol üstten kayarak gelir."""
        if not self.basarim_kuyrugu:
            return
        b, t = self.basarim_kuyrugu[0]
        giris = min(1.0, t / 0.35)
        cikis = min(1.0, max(0.0, (3.4 - t) / 0.35))
        kayma = (1 - min(giris, cikis)) ** 2
        r = pygame.Rect(int(16 - 360 * kayma), 16, 330, 70)
        panel_ciz(yuzey, r, (24, 20, 30), b.RENK, 235, 12, 2)
        parilti = isik_yuzeyi(40, b.RENK)
        yuzey.blit(parilti, parilti.get_rect(center=(r.x + 38, r.centery)), special_flags=pygame.BLEND_RGB_ADD)
        kupa = V.sprite("kupa", 4)
        yuzey.blit(kupa, kupa.get_rect(center=(r.x + 38, r.centery)))
        metin_ciz(yuzey, "BAŞARIM AÇILDI", V.yazi_tipi(12, True), V.ALTIN, (r.x + 72, r.y + 10), golge=False)
        metin_ciz(yuzey, b.AD, V.yazi_tipi(19, True), V.BEYAZ, (r.x + 72, r.y + 25))
        metin_ciz(yuzey, b.ACIKLAMA, V.yazi_tipi(13), V.GRI, (r.x + 72, r.y + 48), golge=False)

    def mini_harita_ciz(self, yuzey):
        d = self.dunya
        gen, yuk = 230, 153
        x0, y0 = GENISLIK - gen - 16, 16
        o = gen / d.GENISLIK
        harita = pygame.Surface((gen, yuk), pygame.SRCALPHA)
        harita.fill((10, 8, 16, 190))
        for ex, ey, ew, eh in d.engeller:
            pygame.draw.rect(harita, (90, 82, 104), (ex * o, ey * o, max(2, ew * o), max(2, eh * o)))
        if d.bolge:
            pygame.draw.circle(harita, (120, 180, 255), (d.bolge.x * o, d.bolge.y * o), d.bolge.yaricap * o, 2)
            pygame.draw.circle(harita, (240, 240, 255), (d.bolge.x * o, d.bolge.y * o), d.bolge.hedef_yaricap * o, 1)
        for g in d.ganimetler:
            pygame.draw.rect(harita, (255, 220, 120) if isinstance(g, SilahGanimeti) else (200, 180, 120),
                             (g.x * o - 1, g.y * o - 1, 3, 3))
        for dsm in d.hedeflenebilir_dusmanlar:
            pygame.draw.circle(harita, (255, 70, 60), (dsm.x * o, dsm.y * o), 5 if dsm.BOSS else 2)
        k = self.k
        kx, ky = k.x * o, k.y * o
        a = k.nisan_acisi
        uc = [(kx + math.cos(a) * 7, ky + math.sin(a) * 7), (kx + math.cos(a + 2.5) * 5, ky + math.sin(a + 2.5) * 5),
              (kx + math.cos(a - 2.5) * 5, ky + math.sin(a - 2.5) * 5)]
        pygame.draw.polygon(harita, V.BEYAZ, uc)
        pygame.draw.rect(harita, (255, 255, 255, 70), (self.kamera_x * o, self.kamera_y * o, GENISLIK * o, YUKSEKLIK * o), 1)
        yuzey.blit(harita, (x0, y0))
        pygame.draw.rect(yuzey, (110, 100, 124), (x0, y0, gen, yuk), 2)

    def kilit_ciz(self, yuzey):
        """Klavye modunda kilitlenilen düşmanın etrafında dönen hedef işareti."""
        h = self.kilitli_hedef
        if not h or not h.hayatta_mi or not h.hedeflenebilir:
            return
        sx, sy = self.ekrana(h.x, h.y - (40 if h.BOSS else 18))
        r = (h.YARICAP + 16) * (1 + 0.08 * math.sin(self.sure * 8))
        renk = (255, 90, 80) if self.vurus_isareti > 0 else (255, 220, 120)
        for i in range(4):
            a = self.sure * 2 + i * math.pi / 2
            kutu = pygame.Rect(0, 0, r * 2, r * 2)
            kutu.center = (sx, sy)
            pygame.draw.arc(yuzey, (0, 0, 0), kutu.inflate(4, 4), a, a + 0.8, 6)
            pygame.draw.arc(yuzey, renk, kutu, a, a + 0.8, 3)
        silah = self.k.aktif_silah
        if silah.dolduruluyor_mu:
            kutu = pygame.Rect(0, 0, 30, 30)
            kutu.center = (sx, sy)
            pygame.draw.arc(yuzey, V.BEYAZ, kutu, math.pi / 2, math.pi / 2 + math.tau * silah.dolum_orani, 3)

    def nisangah_ciz(self, yuzey):
        mx, my = pygame.mouse.get_pos()
        silah = self.k.aktif_silah
        bosluk = 8 + silah.SACILMA * 0.9 + self.geri_tepme * 1.4
        renk = V.BEYAZ
        for yx, yy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            bas = (mx + yx * bosluk, my + yy * bosluk)
            son = (mx + yx * (bosluk + 10), my + yy * (bosluk + 10))
            pygame.draw.line(yuzey, (0, 0, 0), bas, son, 5)
            pygame.draw.line(yuzey, renk, bas, son, 2)
        pygame.draw.circle(yuzey, renk, (mx, my), 2)
        if self.vurus_isareti > 0:
            g = 7 + 6 * (self.vurus_isareti / 0.15)
            for yx, yy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                pygame.draw.line(yuzey, (255, 90, 80), (mx + yx * 5, my + yy * 5), (mx + yx * g, my + yy * g), 3)
        if silah.dolduruluyor_mu:
            r = pygame.Rect(mx - 22, my - 22, 44, 44)
            pygame.draw.arc(yuzey, V.BEYAZ, r, math.pi / 2, math.pi / 2 + math.tau * silah.dolum_orani, 3)

    # ------------------------------------------------------------ katmanlar
    def duraklat_ciz(self, yuzey):
        karart = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
        karart.fill((0, 0, 0, 170))
        yuzey.blit(karart, (0, 0))
        metin_ciz(yuzey, "DURAKLATILDI", V.yazi_tipi(52, True, True), V.ALTIN, (GENISLIK // 2, 190), "orta")
        for b in self.duraklat_butonlari:
            b.ciz(yuzey)
        for i, (tus, aciklama) in enumerate(KISAYOL_YARDIMI):
            x = GENISLIK // 2 - 300 + (i % 2) * 320
            y = 470 + (i // 2) * 32
            metin_ciz(yuzey, tus, V.yazi_tipi(16, True), V.ALTIN, (x, y))
            metin_ciz(yuzey, aciklama, V.yazi_tipi(16), V.BEYAZ, (x + 150, y), golge=False)

    def panel_ciz(self, yuzey):
        karart = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
        karart.fill((0, 0, 0, 150))
        yuzey.blit(karart, (0, 0))
        r = pygame.Rect(0, 0, 520, 190 + len(self.panel) * 40)
        r.center = (GENISLIK // 2, YUKSEKLIK // 2)
        panel_ciz(yuzey, r, kenar=V.ALTIN, alfa=245, kalinlik=3)
        metin_ciz(yuzey, "BÖLÜM TAMAMLANDI", V.yazi_tipi(38, True, True), V.ALTIN, (r.centerx, r.y + 22), "orta")
        for i, (ad, deger) in enumerate(self.panel):
            yy = r.y + 90 + i * 40
            metin_ciz(yuzey, ad, V.yazi_tipi(20), V.GRI, (r.x + 50, yy), golge=False)
            metin_ciz(yuzey, deger, V.yazi_tipi(20, True), V.BEYAZ, (r.right - 50, yy), "sag")
        self.devam.rect.midbottom = (r.centerx, r.bottom - 22)
        self.devam.ciz(yuzey)
