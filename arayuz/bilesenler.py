"""
bilesenler.py
-------------
Ekranlarda tekrar tekrar kullanılan arayüz parçaları:
Buton, Cubuk (can/mana çubuğu), MetinKutusu, YuzenYazi, Parcacik ve Arkaplan.
"""

import math
import random

import pygame

from arayuz import varliklar as V


# ---------------------------------------------------------------- yardımcı çizimler
def metin_ciz(yuzey, metin, font, renk, konum, hiza="sol", golge=True):
    """Metni gölgeli çizer. hiza: 'sol', 'orta', 'sag'."""
    resim = font.render(metin, True, renk)
    x, y = konum
    if hiza == "orta":
        x -= resim.get_width() // 2
    elif hiza == "sag":
        x -= resim.get_width()
    if golge:
        g = font.render(metin, True, (0, 0, 0))
        g.set_alpha(150)
        yuzey.blit(g, (x + 2, y + 2))
    yuzey.blit(resim, (x, y))
    return resim.get_rect(topleft=(x, y))


def panel_ciz(yuzey, rect, renk=V.PANEL, kenar=V.KENAR, alfa=225, yaricap=14, kalinlik=2):
    katman = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(katman, (*renk, alfa), katman.get_rect(), border_radius=yaricap)
    pygame.draw.rect(katman, (*kenar, 255), katman.get_rect(), kalinlik, border_radius=yaricap)
    yuzey.blit(katman, rect.topleft)


def satirlara_bol(metin, font, genislik):
    kelimeler, satirlar, satir = metin.split(), [], ""
    for kelime in kelimeler:
        deneme = (satir + " " + kelime).strip()
        if font.size(deneme)[0] <= genislik:
            satir = deneme
        else:
            satirlar.append(satir)
            satir = kelime
    if satir:
        satirlar.append(satir)
    return satirlar


_isik_onbellek = {}


def isik_yuzeyi(yaricap, renk):
    """Ortası parlak, kenarları sönen dairesel ışık (meşale, büyü parıltısı). Önbelleklidir."""
    anahtar = (int(yaricap), tuple(renk))
    if anahtar not in _isik_onbellek:
        _isik_onbellek[anahtar] = _isik_olustur(int(yaricap), renk)
    return _isik_onbellek[anahtar]


def _isik_olustur(yaricap, renk):
    # Toplamalı (ADD) karıştırmada kullanılır: siyah = etkisiz, renk = parlama
    yuzey = pygame.Surface((yaricap * 2, yaricap * 2))
    yuzey.fill((0, 0, 0))
    for r in range(yaricap, 0, -2):
        guc = 0.38 * (1 - r / yaricap) ** 2
        pygame.draw.circle(yuzey, tuple(int(c * guc) for c in renk), (yaricap, yaricap), r)
    return yuzey


# ---------------------------------------------------------------- Buton
class Buton:
    """Fareyle üzerine gelince parlayan, tıklanınca hafifçe içeri basan buton."""

    def __init__(self, rect, metin, renk=(120, 70, 170), alt_metin="", boyut=24):
        self.rect = pygame.Rect(rect)
        self.metin = metin
        self.alt_metin = alt_metin
        self.renk = renk
        self.boyut = boyut
        self.aktif = True
        self.__parlaklik = 0.0         # 0..1, fare üstündeyken artar (KAPSÜLLEME)
        self.__basili = False

    def olay_isle(self, olay):
        """Butona tıklandıysa True döndürür."""
        if not self.aktif:
            return False
        if olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1 and self.rect.collidepoint(olay.pos):
            self.__basili = True
        elif olay.type == pygame.MOUSEBUTTONUP and olay.button == 1:
            tiklandi = self.__basili and self.rect.collidepoint(olay.pos)
            self.__basili = False
            return tiklandi
        return False

    def guncelle(self, dt):
        ustunde = self.aktif and self.rect.collidepoint(pygame.mouse.get_pos())
        hedef = 1.0 if ustunde else 0.0
        self.__parlaklik += (hedef - self.__parlaklik) * min(1, dt * 12)

    def ciz(self, yuzey):
        r = self.rect.move(0, 3 if self.__basili else 0)
        p = self.__parlaklik
        if self.aktif:
            ust = tuple(min(255, int(c * 1.25 + 40 * p)) for c in self.renk)
            alt = tuple(int(c * 0.6 + 20 * p) for c in self.renk)
            kenar = tuple(int(a + (b - a) * p) for a, b in zip(V.KENAR, V.ALTIN))
            yazi_renk = V.BEYAZ
        else:
            ust, alt, kenar, yazi_renk = (60, 56, 70), (40, 37, 48), (70, 66, 80), V.SOLUK

        # gölge
        pygame.draw.rect(yuzey, (0, 0, 0), self.rect.move(0, 5), border_radius=12)
        # dikey renk geçişi
        katman = pygame.Surface(r.size, pygame.SRCALPHA)
        for y in range(r.height):
            t = y / max(1, r.height - 1)
            renk = tuple(int(a + (b - a) * t) for a, b in zip(ust, alt))
            pygame.draw.line(katman, renk, (0, y), (r.width, y))
        maske = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(maske, (255, 255, 255), maske.get_rect(), border_radius=12)
        katman.blit(maske, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        yuzey.blit(katman, r.topleft)
        pygame.draw.rect(yuzey, kenar, r, 2, border_radius=12)

        font = V.yazi_tipi(self.boyut, kalin=True)
        if self.alt_metin:
            metin_ciz(yuzey, self.metin, font, yazi_renk, (r.centerx, r.y + 8), "orta")
            metin_ciz(yuzey, self.alt_metin, V.yazi_tipi(15), (220, 210, 240) if self.aktif else V.SOLUK,
                      (r.centerx, r.bottom - 26), "orta")
        else:
            y = r.centery - font.get_height() // 2
            metin_ciz(yuzey, self.metin, font, yazi_renk, (r.centerx, y), "orta")


# ---------------------------------------------------------------- Cubuk
class Cubuk:
    """Değer değişince akıcı şekilde kayan can / mana çubuğu."""

    def __init__(self, renk, genislik, yukseklik=18):
        self.renk = renk
        self.genislik = genislik
        self.yukseklik = yukseklik
        self.__gorunen = None      # ekranda gösterilen (animasyonlu) değer
        self.__iz = None           # kırmızı "hasar izi"

    def ciz(self, yuzey, x, y, deger, en_fazla, dt, etiket=""):
        if self.__gorunen is None:
            self.__gorunen = self.__iz = float(deger)
        self.__gorunen += (deger - self.__gorunen) * min(1, dt * 10)
        if deger < self.__iz:
            self.__iz += (deger - self.__iz) * min(1, dt * 2.5)
        else:
            self.__iz = self.__gorunen

        dis = pygame.Rect(x, y, self.genislik, self.yukseklik)
        pygame.draw.rect(yuzey, (10, 8, 14), dis.inflate(4, 4), border_radius=6)
        pygame.draw.rect(yuzey, (45, 40, 55), dis, border_radius=5)
        oran_iz = max(0, self.__iz / en_fazla)
        oran = max(0, self.__gorunen / en_fazla)
        if oran_iz > oran:
            pygame.draw.rect(yuzey, (250, 230, 200), (x, y, int(self.genislik * oran_iz), self.yukseklik),
                             border_radius=5)
        if oran > 0:
            dolu = pygame.Rect(x, y, max(6, int(self.genislik * oran)), self.yukseklik)
            pygame.draw.rect(yuzey, self.renk, dolu, border_radius=5)
            parlak = tuple(min(255, c + 60) for c in self.renk)
            pygame.draw.rect(yuzey, parlak, (x + 3, y + 3, dolu.width - 6, 4), border_radius=2)
        font = V.yazi_tipi(14, kalin=True)
        yazi = f"{etiket}  {int(round(deger))} / {en_fazla}" if etiket else f"{int(round(deger))} / {en_fazla}"
        metin_ciz(yuzey, yazi, font, V.BEYAZ, (dis.centerx, y + self.yukseklik // 2 - font.get_height() // 2), "orta")


# ---------------------------------------------------------------- MetinKutusu
class MetinKutusu:
    """Klavyeden isim yazmak için kutu. Türkçe karakterleri destekler."""

    def __init__(self, rect, ipucu="", en_uzun=14):
        self.rect = pygame.Rect(rect)
        self.ipucu = ipucu
        self.en_uzun = en_uzun
        self.metin = ""
        self.__sure = 0.0

    def olay_isle(self, olay):
        if olay.type == pygame.TEXTINPUT:
            if len(self.metin) < self.en_uzun and olay.text.isprintable():
                self.metin += olay.text
        elif olay.type == pygame.KEYDOWN and olay.key == pygame.K_BACKSPACE:
            self.metin = self.metin[:-1]

    def guncelle(self, dt):
        self.__sure += dt

    def ciz(self, yuzey):
        panel_ciz(yuzey, self.rect, (20, 17, 28), V.ALTIN_KOYU, 255, 10)
        font = V.yazi_tipi(26, kalin=True)
        x, y = self.rect.x + 16, self.rect.centery - font.get_height() // 2
        if self.metin:
            r = metin_ciz(yuzey, self.metin, font, V.BEYAZ, (x, y))
            imlec_x = r.right + 3
        else:
            metin_ciz(yuzey, self.ipucu, font, V.SOLUK, (x, y), golge=False)
            imlec_x = x
        if int(self.__sure * 2) % 2 == 0:
            pygame.draw.rect(yuzey, V.ALTIN, (imlec_x, y + 4, 3, font.get_height() - 8))


# ---------------------------------------------------------------- Efektler
class YuzenYazi:
    """Karakterin üstünden yukarı süzülüp kaybolan hasar / iyileşme sayısı."""

    def __init__(self, metin, x, y, renk, boyut=34):
        self.metin, self.x, self.y, self.renk, self.boyut = metin, x, y, renk, boyut
        self.omur = 1.2
        self.__vx = random.uniform(-25, 25)

    @property
    def bitti_mi(self):
        return self.omur <= 0

    def guncelle(self, dt):
        self.omur -= dt
        self.y -= 70 * dt
        self.x += self.__vx * dt

    def ciz(self, yuzey):
        font = V.yazi_tipi(self.boyut, kalin=True)
        resim = font.render(self.metin, True, self.renk)
        alfa = int(255 * min(1, self.omur / 0.5))
        olcek = 1 + max(0, (self.omur - 1.0)) * 2.5      # ilk anda büyük görünür
        if olcek != 1:
            resim = pygame.transform.smoothscale_by(resim, olcek)
        cerceve = font.render(self.metin, True, (0, 0, 0))
        if olcek != 1:
            cerceve = pygame.transform.smoothscale_by(cerceve, olcek)
        x, y = int(self.x - resim.get_width() / 2), int(self.y - resim.get_height() / 2)
        cerceve.set_alpha(alfa)
        resim.set_alpha(alfa)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            yuzey.blit(cerceve, (x + dx, y + dy))
        yuzey.blit(resim, (x, y))


class Parcacik:
    """Kıvılcım, kor ve büyü parçacıkları."""

    def __init__(self, x, y, vx, vy, renk, omur, boyut=3, yercekimi=0.0):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.renk, self.omur, self.toplam_omur = renk, omur, omur
        self.boyut, self.yercekimi = boyut, yercekimi

    @property
    def bitti_mi(self):
        return self.omur <= 0

    def guncelle(self, dt):
        self.omur -= dt
        self.vy += self.yercekimi * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def ciz(self, yuzey):
        t = max(0, self.omur / self.toplam_omur)
        r = max(1, int(self.boyut * t + 0.5))
        pygame.draw.circle(yuzey, self.renk, (int(self.x), int(self.y)), r)


def patlama(liste, x, y, renk, adet=18, hiz=220):
    for _ in range(adet):
        aci = random.uniform(0, math.tau)
        h = random.uniform(hiz * 0.3, hiz)
        liste.append(Parcacik(x, y, math.cos(aci) * h, math.sin(aci) * h - 60, renk,
                              random.uniform(0.35, 0.8), random.randint(2, 5), yercekimi=400))


# ---------------------------------------------------------------- Arkaplan
class Arkaplan:
    """Taş duvarlı, meşaleli zindan arka planı. Duvar bir kez çizilir, meşaleler titrer."""

    def __init__(self, boyut, mesaleler=((210, 250), (1070, 250))):
        self.boyut = boyut
        self.mesaleler = mesaleler
        self.__duvar = self.__duvar_ciz()
        self.__isik = isik_yuzeyi(260, (255, 150, 60))
        self.__karartma = self.__vinyet_ciz()
        self.__korlar = []
        self.__sure = 0.0

    def __duvar_ciz(self):
        g, y = self.boyut
        yuzey = pygame.Surface(self.boyut)
        rnd = random.Random(7)
        # gökyüzü yerine koyu tavan geçişi
        for satir in range(y):
            t = satir / y
            pygame.draw.line(yuzey, (int(20 + 18 * t), int(16 + 12 * t), int(28 + 14 * t)), (0, satir), (g, satir))
        # tuğlalar
        tugla_y, tugla_g = 44, 96
        zemin = int(y * 0.70)
        for sira, ty in enumerate(range(0, zemin, tugla_y)):
            kayma = (tugla_g // 2) if sira % 2 else 0
            for tx in range(-kayma, g, tugla_g):
                ton = rnd.randint(-8, 8)
                isik = 1 - abs((ty / zemin) - 0.55) * 0.6
                renk = tuple(max(0, int((c + ton) * isik)) for c in (52, 46, 62))
                r = pygame.Rect(tx + 2, ty + 2, tugla_g - 4, tugla_y - 4)
                pygame.draw.rect(yuzey, renk, r, border_radius=4)
                pygame.draw.line(yuzey, tuple(min(255, c + 14) for c in renk), r.topleft, r.topright, 2)
                if rnd.random() < 0.12:   # çatlak
                    cx = r.x + rnd.randint(10, r.width - 10)
                    pygame.draw.line(yuzey, (25, 22, 30), (cx, r.y + 4), (cx + rnd.randint(-10, 10), r.bottom - 6), 2)
        # zemin
        for satir in range(zemin, y):
            t = (satir - zemin) / (y - zemin)
            pygame.draw.line(yuzey, (int(42 - 22 * t), int(34 - 18 * t), int(40 - 18 * t)), (0, satir), (g, satir))
        for i in range(0, g, 120):
            pygame.draw.line(yuzey, (30, 25, 32), (i, zemin), (i - 160, y), 2)
        pygame.draw.line(yuzey, (80, 68, 84), (0, zemin), (g, zemin), 3)
        # meşale tutucuları
        for mx, my in self.mesaleler:
            pygame.draw.rect(yuzey, (60, 45, 35), (mx - 6, my, 12, 46), border_radius=3)
            pygame.draw.rect(yuzey, (90, 90, 100), (mx - 12, my + 4, 24, 8), border_radius=3)
        return yuzey

    def __vinyet_ciz(self):
        g, y = self.boyut
        yuzey = pygame.Surface(self.boyut, pygame.SRCALPHA)
        for i in range(60):
            alfa = int(170 * (1 - i / 60) ** 2.2)
            pygame.draw.rect(yuzey, (0, 0, 0, alfa), (i * 3, i * 3, g - i * 6, y - i * 6), 4, border_radius=40)
        return yuzey

    def guncelle(self, dt):
        self.__sure += dt
        for mx, my in self.mesaleler:
            if random.random() < dt * 14:
                self.__korlar.append(Parcacik(mx + random.uniform(-6, 6), my - 14, random.uniform(-15, 15),
                                              random.uniform(-90, -40), random.choice([(255, 190, 80), (255, 120, 40)]),
                                              random.uniform(0.6, 1.4), 2))
        for k in self.__korlar:
            k.guncelle(dt)
        self.__korlar = [k for k in self.__korlar if not k.bitti_mi]

    def ciz(self, yuzey):
        yuzey.blit(self.__duvar, (0, 0))
        for i, (mx, my) in enumerate(self.mesaleler):
            titreme = 1 + 0.08 * math.sin(self.__sure * 9 + i * 2) + 0.05 * math.sin(self.__sure * 23 + i)
            isik = pygame.transform.smoothscale_by(self.__isik, titreme)
            yuzey.blit(isik, isik.get_rect(center=(mx, my - 10)), special_flags=pygame.BLEND_RGB_ADD)
            # alev
            for k, renk in enumerate(((255, 110, 30), (255, 180, 60), (255, 240, 170))):
                h = int((26 - k * 7) * titreme)
                w = 14 - k * 4
                pygame.draw.ellipse(yuzey, renk, (mx - w // 2, my - h + 2, w, h))
        for k in self.__korlar:
            k.ciz(yuzey)
        yuzey.blit(self.__karartma, (0, 0))
