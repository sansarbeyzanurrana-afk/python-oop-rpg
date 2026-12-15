"""
ekranlar.py
-----------
Menü, seçim ve sonuç ekranları. Savaş ekranı arena_ekrani.py içindedir.

    Ekran (soyut)                      -> arayuz/ekran.py
      ├── BaslangicEkrani
      ├── SecimEkrani (soyut)
      │     ├── KahramanSecimEkrani
      │     └── YoldasSecimEkrani
      ├── ArenaEkrani                  -> arayuz/arena_ekrani.py
      └── SonucEkrani
"""

import math
import random
from abc import abstractmethod

import pygame

from arayuz import varliklar as V
from arayuz.bilesenler import (Buton, MetinKutusu, patlama, metin_ciz, panel_ciz, satirlara_bol, isik_yuzeyi)
from arayuz.ekran import Ekran, GENISLIK, YUKSEKLIK
from arayuz.arena_ekrani import ArenaEkrani
from oyun.kahramanlar import KAHRAMAN_SINIFLARI
from oyun.yoldaslar import YOLDAS_SINIFLARI
from oyun.macera import Macera

SINIF_RENGI = {"Savasci": (190, 70, 70), "Buyucu": (130, 80, 200), "Okcu": (60, 150, 80),
               "Kurt": (120, 120, 140), "Peri": (200, 90, 170), "Baykus": (160, 110, 60)}


def sprite_olcegi(ad):
    return {"Ejderha": 11, "Ork": 10, "Kurt": 6, "Peri": 6, "Baykus": 6}.get(ad, 9)


# ======================================================================== BAŞLANGIÇ
class BaslangicEkrani(Ekran):
    def __init__(self, uygulama):
        super().__init__(uygulama)
        self.butonlar = {
            "yeni": Buton((GENISLIK // 2 - 160, 430, 320, 64), "Yeni Oyun", (150, 60, 60), boyut=28),
            "nasil": Buton((GENISLIK // 2 - 160, 510, 320, 54), "Nasıl Oynanır?", (70, 70, 120)),
            "cikis": Buton((GENISLIK // 2 - 160, 580, 320, 54), "Çıkış", (60, 55, 75)),
        }
        self.yardim_acik = False
        self.yardim_kapat = Buton((GENISLIK // 2 - 90, 560, 180, 50), "Tamam", (70, 70, 120))
        self.sure = 0.0
        self.ejderha = sprite("Ejderha", 16).copy()
        self.ejderha.fill((70, 20, 30, 255), special_flags=pygame.BLEND_RGBA_MULT)
        self.parilti = isik_yuzeyi(330, (200, 60, 40))

    def olay_isle(self, olay):
        if self.yardim_acik:
            if self.yardim_kapat.olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE):
                self.yardim_acik = False
            return
        if self.butonlar["yeni"].olay_isle(olay):
            self.uygulama.ekran_degistir(KahramanSecimEkrani(self.uygulama))
        elif self.butonlar["nasil"].olay_isle(olay):
            self.yardim_acik = True
        elif self.butonlar["cikis"].olay_isle(olay):
            self.uygulama.calisiyor = False

    def guncelle(self, dt):
        self.sure += dt
        for b in self.butonlar.values():
            b.guncelle(dt)
        self.yardim_kapat.guncelle(dt)

    def ciz(self, yuzey):
        self.uygulama.arkaplan.ciz(yuzey)
        nefes = 1 + 0.04 * math.sin(self.sure * 1.5)
        p = pygame.transform.smoothscale_by(self.parilti, nefes)
        yuzey.blit(p, p.get_rect(center=(GENISLIK // 2, 230)), special_flags=pygame.BLEND_RGB_ADD)
        yuzey.blit(self.ejderha, self.ejderha.get_rect(center=(GENISLIK // 2 + 40, 235 + 8 * math.sin(self.sure))))

        font = V.yazi_tipi(78, kalin=True, baslik=True)
        metin = "ZINDANIN DERİNLİKLERİ"
        for kalinlik in (6, 4):
            golge = font.render(metin, True, (60, 10, 10))
            for dx in (-kalinlik, kalinlik):
                for dy in (-kalinlik, kalinlik):
                    yuzey.blit(golge, golge.get_rect(center=(GENISLIK // 2 + dx, 200 + dy)))
        metin_ciz(yuzey, metin, font, V.ALTIN, (GENISLIK // 2, 200 - font.get_height() // 2), "orta")
        metin_ciz(yuzey, "Bir Nesne Tabanlı Programlama Macerası", V.yazi_tipi(24, baslik=True),
                  (230, 210, 190), (GENISLIK // 2, 268), "orta")

        # kahramanlar menünün iki yanında
        for i, (ad, x, olcek) in enumerate([("Buyucu", 150, 8), ("Savasci", 280, 8),
                                            ("Okcu", 1000, 8), ("Kurt", 1140, 6)]):
            s = sprite(ad, olcek)
            zipla = 6 * abs(math.sin(self.sure * 2 + i))
            yuzey.blit(s, s.get_rect(midbottom=(x, 600 - zipla)))
        for b in self.butonlar.values():
            b.ciz(yuzey)
        metin_ciz(yuzey, "Beyzanur Rana Sansar  •  Python & Pygame", V.yazi_tipi(16), V.SOLUK,
                  (GENISLIK // 2, YUKSEKLIK - 34), "orta", golge=False)

        if self.yardim_acik:
            self.yardim_ciz(yuzey)

    def yardim_ciz(self, yuzey):
        karart = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
        karart.fill((0, 0, 0, 170))
        yuzey.blit(karart, (0, 0))
        r = pygame.Rect(0, 0, 680, 480)
        r.center = (GENISLIK // 2, YUKSEKLIK // 2)
        panel_ciz(yuzey, r, kenar=V.ALTIN_KOYU, alfa=250)
        metin_ciz(yuzey, "Nasıl Oynanır?", V.yazi_tipi(34, True, True), V.ALTIN, (r.centerx, r.y + 24), "orta")
        satirlar = [
            "• Bir kahraman ve yanında savaşacak bir yoldaş seç.",
            "• Ok tuşlarıyla yürü, X ile ateş et: nişan en yakın düşmana kilitlenir.",
            "• C özel yetenek, TAB silah değiştirir, R şarjör, Q iksir, E silah alır.",
            "• İstersen fareyle de oynayabilirsin: fareyle nişan al, sol tıkla ateş et.",
            "• Yerdeki silah, cephane, iksir ve zırhları topla.",
            "• Dalgalar halinde gelen düşmanları temizle, siper al!",
            "• Son bölümde güvenli bölge daralır: mavi alanda kalma!",
            "• ESC oyunu duraklatır, M sesi açar/kapatır.",
        ]
        for i, s in enumerate(satirlar):
            metin_ciz(yuzey, s, V.yazi_tipi(20), V.BEYAZ, (r.x + 40, r.y + 92 + i * 42))
        self.yardim_kapat.rect.midbottom = (r.centerx, r.bottom - 22)
        self.yardim_kapat.ciz(yuzey)


def sprite(ad, olcek, **kw):
    return V.sprite(ad, olcek, **kw)


# ======================================================================== SEÇİM KARTLARI (ortak)
class SecimEkrani(Ekran):
    """Kahraman ve yoldaş seçim ekranlarının ortak atası (KALITIM)."""
    BASLIK = ""
    IPUCU = ""
    ILERI_METNI = "Devam"

    def __init__(self, uygulama, siniflar):
        super().__init__(uygulama)
        self.siniflar = siniflar
        self.secili = None
        self.sure = 0.0
        kart_g, aralik = 340, 40
        bas = (GENISLIK - (kart_g * 3 + aralik * 2)) // 2
        self.kartlar = [pygame.Rect(bas + i * (kart_g + aralik), 110, kart_g, 400) for i in range(3)]
        self.isim_kutusu = MetinKutusu((GENISLIK // 2 - 240, 550, 340, 58), self.IPUCU)
        self.ileri = Buton((GENISLIK // 2 + 120, 550, 220, 58), self.ILERI_METNI + "  ›", (60, 130, 80), boyut=24)
        self.geri = Buton((40, 640, 150, 48), "‹  Geri", (60, 55, 75), boyut=20)
        self.ileri.aktif = False

    def olay_isle(self, olay):
        if olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
            for i, kart in enumerate(self.kartlar):
                if kart.collidepoint(olay.pos):
                    self.secili = i
                    self.ileri.aktif = True
        if olay.type == pygame.KEYDOWN and olay.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.secili is not None:
            self.ilerle()
        self.isim_kutusu.olay_isle(olay)
        if self.ileri.olay_isle(olay):
            self.ilerle()
        if self.geri.olay_isle(olay):
            self.geri_don()

    def guncelle(self, dt):
        self.sure += dt
        self.isim_kutusu.guncelle(dt)
        self.ileri.guncelle(dt)
        self.geri.guncelle(dt)

    def ciz(self, yuzey):
        self.uygulama.arkaplan.ciz(yuzey)
        self.baslik_ciz(yuzey, self.BASLIK)
        fare = pygame.mouse.get_pos()
        for i, (kart, sinif) in enumerate(zip(self.kartlar, self.siniflar)):
            secili = i == self.secili
            ustunde = kart.collidepoint(fare)
            r = kart.move(0, -10 if (secili or ustunde) else 0)
            renk = SINIF_RENGI[sinif.__name__]
            panel_ciz(yuzey, r, tuple(int(c * 0.25) + 18 for c in renk),
                      V.ALTIN if secili else (renk if ustunde else V.KENAR), 235, 18, 4 if secili else 2)
            if secili:
                parilti = isik_yuzeyi(150, renk)
                yuzey.blit(parilti, parilti.get_rect(center=(r.centerx, r.y + 110)), special_flags=pygame.BLEND_RGB_ADD)
            s = sprite(sinif.__name__, 8 if sinif in KAHRAMAN_SINIFLARI else 10)
            zipla = 8 * abs(math.sin(self.sure * 3)) if (secili or ustunde) else 0
            yuzey.blit(s, s.get_rect(midbottom=(r.centerx, r.y + 190 - zipla)))
            pygame.draw.ellipse(yuzey, (0, 0, 0), (r.centerx - 50, r.y + 186, 100, 14))
            metin_ciz(yuzey, sinif.GORUNEN_AD, V.yazi_tipi(30, True, True), V.BEYAZ, (r.centerx, r.y + 204), "orta")
            for j, satir in enumerate(satirlara_bol(sinif.ACIKLAMA, V.yazi_tipi(17), r.width - 40)):
                metin_ciz(yuzey, satir, V.yazi_tipi(17), (215, 205, 225), (r.centerx, r.y + 246 + j * 22), "orta")
            self.kart_ayrinti_ciz(yuzey, r, sinif, renk)
        self.isim_kutusu.ciz(yuzey)
        metin_ciz(yuzey, "İsim (isteğe bağlı)", V.yazi_tipi(16), V.GRI, (self.isim_kutusu.rect.x + 4, 528))
        self.ileri.ciz(yuzey)
        self.geri.ciz(yuzey)

    def kart_ayrinti_ciz(self, yuzey, r, sinif, renk):
        """Alt sınıflar karta kendi bilgilerini ekleyebilir (METOT EZME)."""
        pass

    @abstractmethod
    def ilerle(self):
        pass

    @abstractmethod
    def geri_don(self):
        pass


class KahramanSecimEkrani(SecimEkrani):
    BASLIK = "Kahramanını Seç"
    IPUCU = "Kahramanının adı..."
    ILERI_METNI = "Devam"

    def __init__(self, uygulama):
        super().__init__(uygulama, KAHRAMAN_SINIFLARI)
        # İstatistikleri göstermek için her sınıftan örnek bir nesne (ÇOK BİÇİMLİLİK)
        self.ornekler = [sinif("ornek") for sinif in self.siniflar]

    def kart_ayrinti_ciz(self, yuzey, r, sinif, renk):
        ornek = self.ornekler[self.siniflar.index(sinif)]
        degerler = [("Can", ornek.max_can, 180, V.KIRMIZI), ("Hız", ornek.hiz, 290, (120, 210, 255))]
        for j, (ad, deger, en_fazla, cubuk_renk) in enumerate(degerler):
            y = r.y + 296 + j * 24
            metin_ciz(yuzey, ad, V.yazi_tipi(15, True), V.GRI, (r.x + 24, y - 2), golge=False)
            pygame.draw.rect(yuzey, (20, 18, 26), (r.x + 92, y + 2, 188, 10), border_radius=5)
            pygame.draw.rect(yuzey, cubuk_renk, (r.x + 92, y + 2, int(188 * deger / en_fazla), 10), border_radius=5)
            metin_ciz(yuzey, str(deger), V.yazi_tipi(15, True), V.BEYAZ, (r.right - 22, y - 2), "sag", False)
        silah = ornek.ANA_SILAH
        s = sprite(silah.TUR, 2)
        yuzey.blit(s, (r.x + 24, r.y + 350))
        metin_ciz(yuzey, silah.AD, V.yazi_tipi(15, True), silah.RENK, (r.x + 24 + s.get_width() + 10, r.y + 346))
        metin_ciz(yuzey, f"Yetenek: {sinif.YETENEK_ADI}", V.yazi_tipi(15, True), V.ALTIN, (r.x + 24, r.y + 370))

    def ilerle(self):
        sinif = self.siniflar[self.secili]
        isim = self.isim_kutusu.metin.strip() or sinif.GORUNEN_AD
        kahraman = sinif(isim)
        self.uygulama.ekran_degistir(YoldasSecimEkrani(self.uygulama, kahraman))

    def geri_don(self):
        self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))


class YoldasSecimEkrani(SecimEkrani):
    BASLIK = "Yoldaşını Seç"
    IPUCU = "Yoldaşının adı..."
    ILERI_METNI = "Maceraya Başla"

    def __init__(self, uygulama, kahraman):
        super().__init__(uygulama, YOLDAS_SINIFLARI)
        self.kahraman = kahraman
        self.ileri.rect.width = 250

    def kart_ayrinti_ciz(self, yuzey, r, sinif, renk):
        rozet = sinif.ROZET
        font = V.yazi_tipi(16, True)
        g = font.size(rozet)[0] + 30
        rr = pygame.Rect(0, 0, g, 32)
        rr.center = (r.centerx, r.y + 330)
        pygame.draw.rect(yuzey, renk, rr, border_radius=16)
        metin_ciz(yuzey, rozet, font, V.BEYAZ, (rr.centerx, rr.y + 6), "orta")

    def ilerle(self):
        sinif = self.siniflar[self.secili]
        self.kahraman.yoldas = sinif(self.isim_kutusu.metin.strip() or sinif.GORUNEN_AD)
        self.uygulama.ekran_degistir(ArenaEkrani(self.uygulama, Macera(self.kahraman)))

    def geri_don(self):
        self.uygulama.ekran_degistir(KahramanSecimEkrani(self.uygulama))


# ======================================================================== SONUÇ
class SonucEkrani(Ekran):
    def __init__(self, uygulama, macera, kazandi):
        super().__init__(uygulama)
        self.macera = macera
        self.k = macera.kahraman
        self.kazandi = kazandi
        self.sure = 0.0
        self.parcaciklar = []
        self.tekrar = Buton((GENISLIK // 2 - 330, 610, 300, 62), "Tekrar Oyna", (60, 130, 80), boyut=26)
        self.menu = Buton((GENISLIK // 2 + 30, 610, 300, 62), "Ana Menü", (70, 70, 120), boyut=26)
        if kazandi:
            uygulama.sesler.cal("zafer", 0.8)

    def olay_isle(self, olay):
        if self.tekrar.olay_isle(olay):
            self.uygulama.ekran_degistir(KahramanSecimEkrani(self.uygulama))
        elif self.menu.olay_isle(olay):
            self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))

    def guncelle(self, dt):
        self.sure += dt
        self.uygulama.arkaplan.guncelle(dt)
        if self.kazandi and random.random() < dt * 4:
            patlama(self.parcaciklar, random.randint(200, 1080), random.randint(120, 380),
                    random.choice([V.ALTIN, (255, 120, 120), (140, 200, 255), (160, 255, 160)]), 30, 260)
        for p in self.parcaciklar:
            p.guncelle(dt)
        self.parcaciklar = [p for p in self.parcaciklar if not p.bitti_mi]
        self.tekrar.guncelle(dt)
        self.menu.guncelle(dt)

    def ciz(self, yuzey):
        self.uygulama.arkaplan.ciz(yuzey)
        for p in self.parcaciklar:
            p.ciz(yuzey)
        baslik = "ZAFER!" if self.kazandi else "YENİLDİN..."
        renk = V.ALTIN if self.kazandi else (220, 80, 80)
        font = V.yazi_tipi(96, True, True)
        olcek = 1 + 0.03 * math.sin(self.sure * 3)
        resim = pygame.transform.smoothscale_by(font.render(baslik, True, renk), olcek)
        golge = pygame.transform.smoothscale_by(font.render(baslik, True, (0, 0, 0)), olcek)
        yuzey.blit(golge, golge.get_rect(center=(GENISLIK // 2 + 4, 110 + 4)))
        yuzey.blit(resim, resim.get_rect(center=(GENISLIK // 2, 110)))
        alt = ("WINNER WINNER CHICKEN DINNER!  Kızıl Ejderha yenildi." if self.kazandi
               else f"Bölüm {self.macera.bolum.no}: {self.macera.bolum.ad} seni alt etti. Tekrar dene!")
        metin_ciz(yuzey, alt, V.yazi_tipi(24, True, True), BEYAZ_SOLUK, (GENISLIK // 2, 180), "orta")

        ad = type(self.k).__name__
        s = sprite(ad, 11)
        if not self.kazandi:
            s = pygame.transform.rotate(s, 90)
        zipla = 12 * abs(math.sin(self.sure * 3)) if self.kazandi else 0
        yuzey.blit(s, s.get_rect(midbottom=(GENISLIK // 2 - 260, 540 - zipla)))
        if self.k.yoldas:
            ys = sprite(type(self.k.yoldas).__name__, 8)
            yuzey.blit(ys, ys.get_rect(midbottom=(GENISLIK // 2 - 430, 540 - zipla * 0.6)))

        ist = self.k.istatistik
        oran = int(100 * ist["isabet"] / ist["atis"]) if ist["atis"] else 0
        sure = self.macera.toplam_sure

        def ad_ve_tur(nesne):
            return nesne.isim if nesne.isim == nesne.GORUNEN_AD else f"{nesne.isim} ({nesne.GORUNEN_AD})"
        bilgiler = [("Kahraman", ad_ve_tur(self.k)),
                    ("Yoldaş", ad_ve_tur(self.k.yoldas) if self.k.yoldas else "-"),
                    ("Öldürme", str(ist["oldurme"])),
                    ("İsabet oranı", f"%{oran}"),
                    ("Verilen hasar", str(ist["verilen_hasar"])),
                    ("Seviye", str(self.k.seviye)),
                    ("Süre", f"{int(sure // 60)}:{int(sure % 60):02d}")]
        r = pygame.Rect(GENISLIK // 2 - 80, 230, 460, 46 + len(bilgiler) * 44)
        panel_ciz(yuzey, r, alfa=225)
        for i, (a, d) in enumerate(bilgiler):
            metin_ciz(yuzey, a, V.yazi_tipi(19), V.GRI, (r.x + 28, r.y + 24 + i * 44), golge=False)
            metin_ciz(yuzey, d, V.yazi_tipi(19, True), V.BEYAZ, (r.right - 28, r.y + 24 + i * 44), "sag")
        self.tekrar.ciz(yuzey)
        self.menu.ciz(yuzey)


BEYAZ_SOLUK = (225, 215, 205)
