"""
ekranlar.py
-----------
Oyunun tüm ekranları. Her ekran soyut Ekran sınıfından türer.

    Ekran (soyut)
      ├── BaslangicEkrani
      ├── KahramanSecimEkrani
      ├── YoldasSecimEkrani
      ├── SavasEkrani
      └── SonucEkrani

ÇOK BİÇİMLİLİK: Uygulama sınıfı hangi ekranda olduğunu bilmez.
Her karede sadece ekran.olay_isle(), ekran.guncelle() ve ekran.ciz()
çağırır; her ekran bunları kendi bildiği gibi yapar.
"""

import math
import random
from abc import ABC, abstractmethod

import pygame

from arayuz import varliklar as V
from arayuz.bilesenler import (Buton, Cubuk, MetinKutusu, YuzenYazi, Parcacik, patlama,
                               metin_ciz, panel_ciz, satirlara_bol, isik_yuzeyi)
from oyun.kahramanlar import Savasci, Buyucu, Okcu
from oyun.yoldaslar import Kurt, Peri, Baykus
from oyun.dusmanlar import Ejderha
from oyun.macera import Macera
from oyun import gunluk

GENISLIK, YUKSEKLIK = 1280, 720
KAHRAMAN_SINIFLARI = [Savasci, Buyucu, Okcu]
YOLDAS_SINIFLARI = [Kurt, Peri, Baykus]
SINIF_RENGI = {"Savasci": (190, 70, 70), "Buyucu": (130, 80, 200), "Okcu": (60, 150, 80),
               "Kurt": (120, 120, 140), "Peri": (200, 90, 170), "Baykus": (160, 110, 60)}


def sprite_olcegi(ad):
    return {"Ejderha": 11, "Ork": 10, "Kurt": 6, "Peri": 6, "Baykus": 6}.get(ad, 9)


# ======================================================================== SOYUT EKRAN
class Ekran(ABC):
    """Tüm ekranların atası. Alt sınıflar bu üç metodu yazmak zorundadır (SOYUTLAMA)."""

    def __init__(self, uygulama):
        self.uygulama = uygulama

    @abstractmethod
    def olay_isle(self, olay):
        pass

    @abstractmethod
    def guncelle(self, dt):
        pass

    @abstractmethod
    def ciz(self, yuzey):
        pass

    def baslik_ciz(self, yuzey, metin, y=34):
        font = V.yazi_tipi(46, kalin=True, baslik=True)
        metin_ciz(yuzey, metin, font, V.ALTIN, (GENISLIK // 2, y), "orta")
        w = font.size(metin)[0] // 2 + 40
        for yon in (-1, 1):
            x1 = GENISLIK // 2 + yon * w
            pygame.draw.line(yuzey, V.ALTIN_KOYU, (x1, y + 30), (x1 + yon * 120, y + 30), 2)
            pygame.draw.circle(yuzey, V.ALTIN, (x1 + yon * 128, y + 30), 4)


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
            "• Bir kahraman sınıfı ve yanında savaşacak bir yoldaş seç.",
            "• Goblin, Ork ve İskelet'i yen, sonunda Kızıl Ejderha ile yüzleş.",
            "• Saldır: mana harcamadan normal saldırı yapar.",
            "• Özel yetenek: mana harcar ama çok daha güçlüdür.",
            "• Çanta: iksir içerek can, mana veya güç kazan.",
            "• Her zaferden sonra ganimet bulur ve dinlenirsin.",
            "• Ejderha her 3 turda ateş püskürür, canını dolu tut!",
            "• Kısayollar: 1 Saldır  •  2 Yetenek  •  3 Çanta  •  4 Kaç",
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
            s = sprite(sinif.__name__, 8 if sprite_olcegi(sinif.__name__) == 9 else 10)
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
        degerler = [("Can", ornek.max_can, 140, V.KIRMIZI), ("Saldırı", ornek.saldiri_gucu, 18, V.TURUNCU),
                    ("Savunma", ornek.savunma, 6, (160, 170, 190)), ("Mana", ornek.max_mana, 100, V.MAVI)]
        for j, (ad, deger, en_fazla, cubuk_renk) in enumerate(degerler):
            y = r.y + 298 + j * 24
            metin_ciz(yuzey, ad, V.yazi_tipi(15, True), V.GRI, (r.x + 24, y - 2), golge=False)
            pygame.draw.rect(yuzey, (20, 18, 26), (r.x + 110, y + 2, 170, 10), border_radius=5)
            pygame.draw.rect(yuzey, cubuk_renk, (r.x + 110, y + 2, int(170 * deger / en_fazla), 10), border_radius=5)
            metin_ciz(yuzey, str(deger), V.yazi_tipi(15, True), V.BEYAZ, (r.right - 22, y - 2), "sag", False)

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
        rozet = {"Kurt": "SALDIRI", "Peri": "İYİLEŞTİRME", "Baykus": "MANA"}[sinif.__name__]
        font = V.yazi_tipi(16, True)
        g = font.size(rozet)[0] + 30
        rr = pygame.Rect(0, 0, g, 32)
        rr.center = (r.centerx, r.y + 330)
        pygame.draw.rect(yuzey, renk, rr, border_radius=16)
        metin_ciz(yuzey, rozet, font, V.BEYAZ, (rr.centerx, rr.y + 6), "orta")

    def ilerle(self):
        sinif = self.siniflar[self.secili]
        self.kahraman.yoldas = sinif(self.isim_kutusu.metin.strip() or sinif.GORUNEN_AD)
        macera = Macera(self.kahraman)
        self.uygulama.ekran_degistir(SavasEkrani(self.uygulama, macera))

    def geri_don(self):
        self.uygulama.ekran_degistir(KahramanSecimEkrani(self.uygulama))


# ======================================================================== SAVAŞ
class SavasEkrani(Ekran):
    KAHRAMAN_X, DUSMAN_X, ZEMIN_Y = 360, 900, 500

    def __init__(self, uygulama, macera):
        super().__init__(uygulama)
        self.macera = macera
        self.k = macera.kahraman
        self.gunluk = []
        gunluk.dinleyicileri_temizle()
        gunluk.dinleyici_ekle(self.gunluge_ekle)
        self.savas = macera.savasi_baslat()
        self.d = self.savas.dusman
        self.bolum_no = macera.bolum_no

        self.can_k, self.mana_k = Cubuk(V.KIRMIZI, 300), Cubuk(V.MAVI, 300, 14)
        self.can_d = Cubuk(V.KIRMIZI, 300)
        self.yazilar, self.parcaciklar = [], []
        self.sure = 0.0
        self.durum = "oyuncu"        # oyuncu -> yoldas -> dusman -> oyuncu / bitis
        self.bekleme = 0.0
        self.hamle_k = self.hamle_d = self.hamle_y = 0.0     # ileri atılma animasyonları
        self.sarsinti_k = self.sarsinti_d = 0.0
        self.parlama_d = self.parlama_k = 0.0
        self.ekran_sarsintisi = 0.0
        self.canta_acik = False
        self.sonuc_paneli = None

        bx, by = 760, 548
        self.butonlar = {
            "saldir": Buton((bx, by, 236, 66), "Saldır", (170, 70, 60), "Normal saldırı"),
            "yetenek": Buton((bx + 248, by, 236, 66), self.k.YETENEK_ADI, (110, 70, 190),
                             f"{self.k.YETENEK_MANA} mana", boyut=22),
            "canta": Buton((bx, by + 78, 236, 66), "Çanta", (150, 110, 50), ""),
            "kac": Buton((bx + 248, by + 78, 236, 66), "Kaç", (70, 70, 90), "Savaştan çekil"),
        }
        self.canta_butonlari, self.canta_indeksleri = [], []
        self.devam = Buton((0, 0, 280, 60), "Devam", (60, 130, 80), boyut=24)

    # ------------------------------------------------------------ günlük
    def gunluge_ekle(self, mesaj, tur):
        self.gunluk.append([mesaj, tur, 0.0])
        self.gunluk = self.gunluk[-6:]

    # ------------------------------------------------------------ olaylar
    def olay_isle(self, olay):
        if self.sonuc_paneli:
            if self.devam.olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_RETURN):
                self.sonraki_bolum()
            return
        if self.durum != "oyuncu":
            return
        if self.canta_acik:
            for i, b in enumerate(self.canta_butonlari):
                if b.olay_isle(olay):
                    if i == len(self.canta_butonlari) - 1:
                        self.canta_acik = False
                    else:
                        self.canta_acik = False
                        self.eylem_yap("esya", self.canta_indeksleri[i])
                    return
            if olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE:
                self.canta_acik = False
            return
        kisayol = {pygame.K_1: "saldir", pygame.K_2: "yetenek", pygame.K_3: "canta", pygame.K_4: "kac"}
        secim = None
        if olay.type == pygame.KEYDOWN and olay.key in kisayol and self.butonlar[kisayol[olay.key]].aktif:
            secim = kisayol[olay.key]
        for ad, b in self.butonlar.items():
            if b.olay_isle(olay):
                secim = ad
        if secim == "canta":
            self.canta_ac()
        elif secim:
            self.eylem_yap(secim)

    def canta_ac(self):
        """Aynı türdeki iksirleri tek butonda toplar: 'Can İksiri  x3'."""
        self.canta_acik = True
        self.canta_butonlari, self.canta_indeksleri = [], []
        gruplar = {}
        for i, esya in enumerate(self.k.envanter):
            gruplar.setdefault(type(esya), []).append(i)
        x, y = 760, 548 - 70 * (len(gruplar) + 1) - 10
        for j, indeksler in enumerate(gruplar.values()):
            esya = self.k.envanter[indeksler[0]]
            self.canta_butonlari.append(Buton((x, y + j * 70, 484, 60), f"{esya.isim}  ×{len(indeksler)}",
                                              esya.RENK, esya.aciklama, 20))
            self.canta_indeksleri.append(indeksler[0])
        self.canta_butonlari.append(Buton((x, y + len(gruplar) * 70, 484, 60), "Kapat", (60, 55, 75), boyut=20))

    # ------------------------------------------------------------ savaş adımları
    def anlik(self):
        return (self.k.can, self.k.mana, self.d.can)

    def farklari_goster(self, once):
        kc, km, dc = once
        if self.d.can < dc:
            self.vurus(False, dc - self.d.can)
        elif self.d.can > dc:
            self.yazilar.append(YuzenYazi(f"+{self.d.can - dc}", self.DUSMAN_X, self.ZEMIN_Y - 230, V.YESIL))
        if self.k.can < kc:
            self.vurus(True, kc - self.k.can)
        elif self.k.can > kc:
            self.yazilar.append(YuzenYazi(f"+{self.k.can - kc}", self.KAHRAMAN_X, self.ZEMIN_Y - 210, V.YESIL))
        if self.k.mana > km:
            self.yazilar.append(YuzenYazi(f"+{self.k.mana - km} mana", self.KAHRAMAN_X - 70,
                                          self.ZEMIN_Y - 170, (120, 180, 255), 24))

    def vurus(self, kahramana_mi, miktar):
        x = self.KAHRAMAN_X if kahramana_mi else self.DUSMAN_X
        y = self.ZEMIN_Y - (100 if kahramana_mi else 120)
        self.yazilar.append(YuzenYazi(f"-{miktar}", x, y - 110, (255, 80, 80), 40 if miktar >= 25 else 34))
        patlama(self.parcaciklar, x, y, (255, 230, 200), 12)
        if kahramana_mi:
            self.sarsinti_k, self.parlama_k = 0.35, 0.15
        else:
            self.sarsinti_d, self.parlama_d = 0.35, 0.15
        if miktar >= 25:
            self.ekran_sarsintisi = 0.35

    def eylem_yap(self, eylem, esya_no=None):
        once = self.anlik()
        if not self.savas.kahraman_eylemi(eylem, esya_no):
            return                      # mana yok vb. -> tur harcanmaz
        if eylem in ("saldir", "yetenek"):
            self.hamle_k = 1.0
        if eylem == "yetenek":
            renk = {"Savasci": (240, 240, 255), "Buyucu": (255, 140, 40), "Okcu": (120, 255, 140)}[type(self.k).__name__]
            patlama(self.parcaciklar, self.DUSMAN_X, self.ZEMIN_Y - 120, renk, 40, 340)
        if eylem == "esya":
            patlama(self.parcaciklar, self.KAHRAMAN_X, self.ZEMIN_Y - 90, (140, 255, 160), 25, 160)
        self.farklari_goster(once)
        self.sonraki_durum("yoldas", 0.55)

    def sonraki_durum(self, durum, bekleme):
        if self.savas.bitti_mi:
            self.durum, self.bekleme = "bitis", 1.1
            if self.savas.sonuc == "kazandi":
                patlama(self.parcaciklar, self.DUSMAN_X, self.ZEMIN_Y - 100, V.ALTIN, 60, 380)
        else:
            self.durum, self.bekleme = durum, bekleme

    def adim(self):
        if self.durum == "yoldas":
            once = self.anlik()
            self.savas.yoldas_eylemi()
            self.hamle_y = 1.0
            self.farklari_goster(once)
            self.sonraki_durum("dusman", 0.6)
        elif self.durum == "dusman":
            once = self.anlik()
            ates = isinstance(self.d, Ejderha) and self.d.ates_yakin_mi
            self.savas.dusman_eylemi()
            self.hamle_d = 1.0
            if ates:
                for _ in range(90):
                    self.parcaciklar.append(Parcacik(self.DUSMAN_X - 120, self.ZEMIN_Y - 200,
                                                     random.uniform(-700, -380), random.uniform(-60, 160),
                                                     random.choice([(255, 90, 30), (255, 170, 40), (255, 230, 120)]),
                                                     random.uniform(0.5, 0.9), random.randint(4, 9)))
            self.farklari_goster(once)
            self.sonraki_durum("oyuncu", 0.0)
        elif self.durum == "bitis":
            self.bitis_paneli()

    def bitis_paneli(self):
        sonuc = self.savas.sonuc
        self.durum = "panel"
        if sonuc == "kaybetti":
            gunluk.dinleyicileri_temizle()
            self.uygulama.ekran_degistir(SonucEkrani(self.uygulama, self.k, False))
            return
        once_seviye = self.k.seviye
        ganimet = self.macera.savasi_bitir()
        satirlar = []
        if sonuc == "kazandi":
            satirlar.append((f"+{self.d.tecrube_odulu} tecrübe puanı", V.YESIL))
            if self.k.seviye > once_seviye:
                satirlar.append((f"Seviye atladın! Artık {self.k.seviye}. seviyesin", V.ALTIN))
            if ganimet:
                satirlar.append((f"Ganimet: {ganimet.isim} ({ganimet.aciklama})", ganimet.RENK))
        if not self.macera.bitti_mi:
            satirlar.append(("Kamp ateşinde dinlendin: can ve mana yenilendi", (220, 200, 180)))
        baslik = "ZAFER!" if sonuc == "kazandi" else "KAÇTIN!"
        self.sonuc_paneli = (baslik, satirlar)
        self.devam.metin = "Son Savaşa Geç  ›" if self.macera.bolum_no == self.macera.bolum_sayisi else (
            "Bitir  ›" if self.macera.bitti_mi else "Sonraki Bölüm  ›")

    def sonraki_bolum(self):
        if self.durum == "gecis":
            return
        self.durum = "gecis"
        if self.macera.bitti_mi:
            gunluk.dinleyicileri_temizle()
            self.uygulama.ekran_degistir(SonucEkrani(self.uygulama, self.k, True))
        else:
            self.uygulama.ekran_degistir(SavasEkrani(self.uygulama, self.macera))

    # ------------------------------------------------------------ güncelleme
    def guncelle(self, dt):
        self.sure += dt
        for g in self.gunluk:
            g[2] += dt
        for ad in ("hamle_k", "hamle_d", "hamle_y"):
            setattr(self, ad, max(0, getattr(self, ad) - dt * 3.2))
        for ad in ("sarsinti_k", "sarsinti_d", "parlama_d", "parlama_k", "ekran_sarsintisi"):
            setattr(self, ad, max(0, getattr(self, ad) - dt))
        for liste in (self.yazilar, self.parcaciklar):
            for e in liste:
                e.guncelle(dt)
        self.yazilar = [y for y in self.yazilar if not y.bitti_mi]
        self.parcaciklar = [p for p in self.parcaciklar if not p.bitti_mi]

        if self.durum in ("yoldas", "dusman", "bitis"):
            self.bekleme -= dt
            if self.bekleme <= 0:
                self.adim()

        aktif = self.durum == "oyuncu" and not self.canta_acik
        self.butonlar["saldir"].aktif = aktif
        self.butonlar["yetenek"].aktif = aktif and self.k.mana >= self.k.YETENEK_MANA
        self.butonlar["canta"].aktif = aktif and len(self.k.envanter) > 0
        self.butonlar["canta"].alt_metin = f"{len(self.k.envanter)} eşya"
        self.butonlar["kac"].aktif = aktif and not self.d.boss_mu
        if self.d.boss_mu:
            self.butonlar["kac"].alt_metin = "Ejderhadan kaçılmaz!"
        for b in list(self.butonlar.values()) + self.canta_butonlari + [self.devam]:
            b.guncelle(dt)
        self.uygulama.arkaplan.guncelle(dt)

    # ------------------------------------------------------------ çizim
    def ciz(self, ana_yuzey):
        yuzey = pygame.Surface((GENISLIK, YUKSEKLIK))
        self.uygulama.arkaplan.ciz(yuzey)
        self.karakterleri_ciz(yuzey)
        for p in self.parcaciklar:
            p.ciz(yuzey)
        for y in self.yazilar:
            y.ciz(yuzey)
        self.ust_panelleri_ciz(yuzey)
        self.alt_paneli_ciz(yuzey)
        if self.canta_acik:
            for b in self.canta_butonlari:
                b.ciz(yuzey)
        if self.sonuc_paneli:
            self.sonuc_paneli_ciz(yuzey)

        dx = dy = 0
        if self.ekran_sarsintisi > 0:
            dx, dy = random.randint(-8, 8), random.randint(-6, 6)
        ana_yuzey.fill(V.ARKA)
        ana_yuzey.blit(yuzey, (dx, dy))

    def karakter_ciz(self, yuzey, ad, x, olcek, hamle, yon, sarsinti, parlama, olu=False):
        s = sprite(ad, olcek)
        ileri = math.sin(hamle * math.pi) * 70 * yon
        titre = math.sin(self.sure * 60) * 10 * (sarsinti / 0.35) if sarsinti > 0 else 0
        nefes = 3 * math.sin(self.sure * 2.2 + x)
        rect = s.get_rect(midbottom=(x + ileri + titre, self.ZEMIN_Y + nefes * 0.3))
        golge = pygame.Surface((s.get_width() * 0.8, 26), pygame.SRCALPHA)
        pygame.draw.ellipse(golge, (0, 0, 0, 140), golge.get_rect())
        yuzey.blit(golge, golge.get_rect(center=(x + ileri, self.ZEMIN_Y + 4)))
        if olu:
            s = s.copy()
            s.set_alpha(90)
        yuzey.blit(s, rect.move(0, -nefes))
        if parlama > 0:
            beyaz = sprite(ad, olcek, beyaz=True).copy()
            beyaz.set_alpha(int(230 * parlama / 0.15))
            yuzey.blit(beyaz, rect.move(0, -nefes))
        return rect

    def karakterleri_ciz(self, yuzey):
        kad, dad = type(self.k).__name__, type(self.d).__name__
        # yoldaş kahramanın arkasında havada süzülür
        if self.k.yoldas:
            yad = type(self.k.yoldas).__name__
            s = sprite(yad, sprite_olcegi(yad))
            ileri = math.sin(self.hamle_y * math.pi) * 120
            havada = 0 if yad == "Kurt" else 70 + 10 * math.sin(self.sure * 3)
            yuzey.blit(s, s.get_rect(midbottom=(self.KAHRAMAN_X - 150 + ileri, self.ZEMIN_Y - havada)))
        self.karakter_ciz(yuzey, kad, self.KAHRAMAN_X, sprite_olcegi(kad), self.hamle_k, 1,
                          self.sarsinti_k, self.parlama_k, not self.k.hayatta_mi)
        rect = self.karakter_ciz(yuzey, dad, self.DUSMAN_X, sprite_olcegi(dad), self.hamle_d, -1,
                                 self.sarsinti_d, self.parlama_d, not self.d.hayatta_mi)
        if isinstance(self.d, Ejderha) and self.d.ates_yakin_mi and self.d.hayatta_mi:
            alfa = 0.5 + 0.5 * math.sin(self.sure * 8)
            renk = (255, int(80 + 120 * alfa), 40)
            metin_ciz(yuzey, "ATEŞ GELİYOR!", V.yazi_tipi(26, True), renk, (rect.centerx, rect.y - 40), "orta")

    def bilgi_paneli(self, yuzey, rect, karakter, sag=False):
        panel_ciz(yuzey, rect, alfa=210)
        x = rect.x + 20
        metin_ciz(yuzey, karakter.isim, V.yazi_tipi(26, True, True), V.BEYAZ, (x, rect.y + 10))
        alt = f"{karakter.GORUNEN_AD}  •  Sv. {karakter.seviye}" if not sag else karakter.ACIKLAMA
        metin_ciz(yuzey, alt, V.yazi_tipi(15), V.GRI, (x, rect.y + 46), golge=False)

    def ust_panelleri_ciz(self, yuzey):
        dt = self.uygulama.dt
        r = pygame.Rect(30, 24, 340, 156)
        self.bilgi_paneli(yuzey, r, self.k)
        self.can_k.ciz(yuzey, r.x + 20, r.y + 76, self.k.can, self.k.max_can, dt, "Can")
        self.mana_k.ciz(yuzey, r.x + 20, r.y + 104, self.k.mana, self.k.max_mana, dt, "Mana")
        oran = self.k.tecrube / self.k.sonraki_seviye_tecrubesi
        pygame.draw.rect(yuzey, (20, 18, 26), (r.x + 20, r.y + 130, 300, 6), border_radius=3)
        pygame.draw.rect(yuzey, V.ALTIN, (r.x + 20, r.y + 130, int(300 * oran), 6), border_radius=3)
        metin_ciz(yuzey, f"Saldırı {self.k.saldiri_gucu}   Savunma {self.k.savunma}   "
                         f"Tecrübe {self.k.tecrube}/{self.k.sonraki_seviye_tecrubesi}",
                  V.yazi_tipi(13), V.SOLUK, (r.x + 20, r.y + 138), golge=False)

        r2 = pygame.Rect(GENISLIK - 370, 24, 340, 112)
        if self.d.boss_mu:
            panel_ciz(yuzey, r2.inflate(8, 8), (60, 10, 14), (220, 60, 60), 160)
        self.bilgi_paneli(yuzey, r2, self.d, sag=True)
        self.can_d.ciz(yuzey, r2.x + 20, r2.y + 76, self.d.can, self.d.max_can, dt, "Can")
        if self.d.boss_mu:
            rozet = pygame.Rect(r2.right - 82, r2.y + 12, 64, 26)
            pygame.draw.rect(yuzey, (200, 40, 40), rozet, border_radius=8)
            metin_ciz(yuzey, "BOSS", V.yazi_tipi(16, True), V.BEYAZ, (rozet.centerx, rozet.y + 3), "orta")

        bolum = f"BÖLÜM {self.bolum_no} / {self.macera.bolum_sayisi}"
        metin_ciz(yuzey, bolum, V.yazi_tipi(18, True), V.ALTIN_KOYU, (GENISLIK // 2, 30), "orta")
        metin_ciz(yuzey, f"Tur {self.savas.tur}", V.yazi_tipi(32, True, True), V.ALTIN, (GENISLIK // 2, 54), "orta")

    def alt_paneli_ciz(self, yuzey):
        r = pygame.Rect(30, 536, 710, 160)
        panel_ciz(yuzey, r, alfa=225)
        metin_ciz(yuzey, "SAVAŞ GÜNLÜĞÜ", V.yazi_tipi(14, True), V.ALTIN_KOYU, (r.x + 20, r.y + 12), golge=False)
        font = V.yazi_tipi(17)
        satirlar = []
        for mesaj, tur, yas in self.gunluk:
            for s in satirlara_bol(mesaj, font, r.width - 50):
                satirlar.append((s, tur, yas))
        satirlar = satirlar[-5:]
        for i, (s, tur, yas) in enumerate(satirlar):
            renk = V.GUNLUK_RENKLERI[tur]
            eski = i < len(satirlar) - 2
            if eski:
                renk = tuple(int(c * 0.6) for c in renk)
            kayma = max(0, 20 * (1 - yas * 6))
            metin_ciz(yuzey, ("› " if not eski else "  ") + s, font, renk, (r.x + 20 + kayma, r.y + 36 + i * 24), golge=False)
        if self.durum == "oyuncu" and not self.sonuc_paneli:
            nabiz = 0.6 + 0.4 * math.sin(self.sure * 4)
            metin_ciz(yuzey, "Sıra sende!", V.yazi_tipi(16, True), tuple(int(c * nabiz) for c in V.ALTIN),
                      (r.right - 20, r.y + 12), "sag", golge=False)
        for b in self.butonlar.values():
            b.ciz(yuzey)

    def sonuc_paneli_ciz(self, yuzey):
        karart = pygame.Surface((GENISLIK, YUKSEKLIK), pygame.SRCALPHA)
        karart.fill((0, 0, 0, 150))
        yuzey.blit(karart, (0, 0))
        baslik, satirlar = self.sonuc_paneli
        r = pygame.Rect(0, 0, 600, 200 + len(satirlar) * 38)
        r.center = (GENISLIK // 2, YUKSEKLIK // 2)
        panel_ciz(yuzey, r, kenar=V.ALTIN, alfa=245, kalinlik=3)
        metin_ciz(yuzey, baslik, V.yazi_tipi(56, True, True), V.ALTIN, (r.centerx, r.y + 18), "orta")
        for i, (s, renk) in enumerate(satirlar):
            metin_ciz(yuzey, s, V.yazi_tipi(21, True), renk, (r.centerx, r.y + 102 + i * 38), "orta")
        self.devam.rect.midbottom = (r.centerx, r.bottom - 24)
        self.devam.ciz(yuzey)


# ======================================================================== SONUÇ
class SonucEkrani(Ekran):
    def __init__(self, uygulama, kahraman, kazandi):
        super().__init__(uygulama)
        self.k = kahraman
        self.kazandi = kazandi
        self.sure = 0.0
        self.parcaciklar = []
        self.tekrar = Buton((GENISLIK // 2 - 330, 590, 300, 62), "Tekrar Oyna", (60, 130, 80), boyut=26)
        self.menu = Buton((GENISLIK // 2 + 30, 590, 300, 62), "Ana Menü", (70, 70, 120), boyut=26)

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
        yuzey.blit(golge, golge.get_rect(center=(GENISLIK // 2 + 4, 120 + 4)))
        yuzey.blit(resim, resim.get_rect(center=(GENISLIK // 2, 120)))
        alt = ("Kızıl Ejderha yenildi, zindan artık güvende!" if self.kazandi
               else "Zindanın karanlığı bu sefer galip geldi. Tekrar dene!")
        metin_ciz(yuzey, alt, V.yazi_tipi(26, baslik=True), BEYAZ_SOLUK, (GENISLIK // 2, 190), "orta")

        ad = type(self.k).__name__
        s = sprite(ad, 11)
        if not self.kazandi:
            s = pygame.transform.rotate(s, 90)
        zipla = 12 * abs(math.sin(self.sure * 3)) if self.kazandi else 0
        yuzey.blit(s, s.get_rect(midbottom=(GENISLIK // 2 - 230, 520 - zipla)))
        if self.k.yoldas:
            yad = type(self.k.yoldas).__name__
            ys = sprite(yad, 8)
            yuzey.blit(ys, ys.get_rect(midbottom=(GENISLIK // 2 - 400, 520 - zipla * 0.6)))

        r = pygame.Rect(GENISLIK // 2 - 60, 260, 440, 260)
        panel_ciz(yuzey, r, alfa=225)
        def ad_ve_tur(nesne):
            return nesne.isim if nesne.isim == nesne.GORUNEN_AD else f"{nesne.isim} ({nesne.GORUNEN_AD})"
        bilgiler = [("Kahraman", ad_ve_tur(self.k)),
                    ("Yoldaş", ad_ve_tur(self.k.yoldas) if self.k.yoldas else "-"),
                    ("Ulaşılan seviye", str(self.k.seviye)),
                    ("Saldırı / Savunma", f"{self.k.saldiri_gucu} / {self.k.savunma}"),
                    ("Kalan iksir", str(len(self.k.envanter)))]
        for i, (a, d) in enumerate(bilgiler):
            metin_ciz(yuzey, a, V.yazi_tipi(19), V.GRI, (r.x + 28, r.y + 26 + i * 44), golge=False)
            metin_ciz(yuzey, d, V.yazi_tipi(19, True), V.BEYAZ, (r.right - 28, r.y + 26 + i * 44), "sag")
        self.tekrar.ciz(yuzey)
        self.menu.ciz(yuzey)


BEYAZ_SOLUK = (225, 215, 205)
