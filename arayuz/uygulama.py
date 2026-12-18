"""
uygulama.py
-----------
Oyun penceresini açan ve ana döngüyü çalıştıran Uygulama sınıfı.
Ekranlar arasında yumuşak (kararıp açılan) geçiş yapar.
"""

import os

import pygame

from arayuz import varliklar as V
from arayuz.bilesenler import Arkaplan
from arayuz.ekran import GENISLIK, YUKSEKLIK
from arayuz.ekranlar import BaslangicEkrani
from arayuz.sesler import Sesler
from oyun.kayit import KayitYoneticisi
from oyun.zorluk import zorluk_bul


class Uygulama:
    FPS = 60

    def __init__(self):
        pygame.init()
        V.onbellegi_temizle()
        pygame.display.set_caption("Zindanın Derinlikleri")
        bayraklar = 0 if os.environ.get("SDL_VIDEODRIVER") == "dummy" else pygame.SCALED
        try:
            self.pencere = pygame.display.set_mode((GENISLIK, YUKSEKLIK), bayraklar, vsync=1)
        except pygame.error:
            self.pencere = pygame.display.set_mode((GENISLIK, YUKSEKLIK), bayraklar)
        pygame.display.set_icon(V.sprite("Savasci", 2))
        pygame.key.start_text_input()

        self.saat = pygame.time.Clock()
        self.tuval = pygame.Surface((GENISLIK, YUKSEKLIK))    # sarsıntı efekti için ara yüzey
        self.kayit = KayitYoneticisi()
        self.sesler = Sesler()
        self.sesler.sessiz = not self.kayit.ayar("ses")
        self.sesler.ana_ses = self.kayit.ayar("ses_seviyesi")
        self.arkaplan = Arkaplan((GENISLIK, YUKSEKLIK))
        self.calisiyor = True
        self.dt = 1 / self.FPS
        self.__ekran = BaslangicEkrani(self)
        self.__siradaki = None
        self.__gecis = 0.0          # >0 kararıyor, <0 açılıyor

    @property
    def zorluk(self):
        """Ayarlarda seçili zorluk nesnesi (Kolay / Normal / Zor)."""
        return zorluk_bul(self.kayit.ayar("zorluk"))

    @property
    def ekran(self):
        return self.__ekran

    def ekran_degistir(self, yeni_ekran):
        """Yeni ekrana kararıp açılan bir geçişle geçer."""
        self.__siradaki = yeni_ekran
        self.__gecis = 0.001

    def calistir(self):
        while self.calisiyor:
            self.dt = min(self.saat.tick(self.FPS) / 1000, 0.05)
            self.kare(pygame.event.get())
            pygame.display.flip()
        pygame.quit()

    def kare(self, olaylar):
        """Tek bir kareyi işler (testlerde de kullanılır)."""
        for olay in olaylar:
            if olay.type == pygame.QUIT:
                self.calisiyor = False
            elif olay.type == pygame.KEYDOWN and olay.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif self.__siradaki is None:
                self.__ekran.olay_isle(olay)            # ÇOK BİÇİMLİLİK

        self.__ekran.guncelle(self.dt)                  # ÇOK BİÇİMLİLİK
        gorunur = self.__ekran.imlec_gorunur_mu()
        if pygame.mouse.get_visible() != gorunur:
            pygame.mouse.set_visible(gorunur)
        self.__ekran.ciz(self.pencere)                  # ÇOK BİÇİMLİLİK

        if self.__siradaki is not None or self.__gecis < 0:
            if self.__gecis > 0:
                self.__gecis += self.dt * 4
                if self.__gecis >= 1:
                    self.__ekran, self.__siradaki = self.__siradaki, None
                    self.__gecis = -1.0
            else:
                self.__gecis = min(0.0, self.__gecis + self.dt * 4)
            karart = pygame.Surface((GENISLIK, YUKSEKLIK))
            karart.fill((0, 0, 0))
            karart.set_alpha(int(255 * min(1, abs(self.__gecis))))
            self.pencere.blit(karart, (0, 0))
