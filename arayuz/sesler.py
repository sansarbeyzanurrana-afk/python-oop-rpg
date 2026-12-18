"""
sesler.py
---------
Oyunun tüm ses efektleri kod ile (sentezlenerek) üretilir; hiçbir ses dosyası
kullanılmaz. Silah sesleri gürültü + düşük frekanslı "gümleme" karışımıdır.
Ses kartı yoksa oyun sessiz şekilde çalışmaya devam eder.
"""

import array
import math
import random

import pygame

ORNEKLEME = 22050


# ---------------------------------------------------------------- sentez yardımcıları
def _bos(sure):
    return [0.0] * int(ORNEKLEME * sure)


def _gurultu(ornekler, baslangic, sure, guc, sonum, suzgec=0.4, rnd=None):
    """Sönümlenen gürültü patlaması (silah sesi, patlama, adım...)."""
    rnd = rnd or random.Random(1)
    b = int(baslangic * ORNEKLEME)
    onceki = 0.0
    for i in range(int(sure * ORNEKLEME)):
        if b + i >= len(ornekler):
            break
        t = i / ORNEKLEME
        ham = rnd.uniform(-1, 1)
        onceki += (ham - onceki) * suzgec            # basit alçak geçiren süzgeç
        ornekler[b + i] += onceki * guc * math.exp(-t * sonum)


def _ton(ornekler, baslangic, sure, f1, f2, guc, sonum=0.0, dalga="sin"):
    """Frekansı f1'den f2'ye kayan ton."""
    b = int(baslangic * ORNEKLEME)
    faz = 0.0
    n = int(sure * ORNEKLEME)
    for i in range(n):
        if b + i >= len(ornekler):
            break
        t = i / ORNEKLEME
        f = f1 + (f2 - f1) * (i / n)
        faz += f / ORNEKLEME
        if dalga == "kare":
            v = 1.0 if (faz % 1) < 0.5 else -1.0
        elif dalga == "ucgen":
            v = 4 * abs((faz % 1) - 0.5) - 1
        elif dalga == "testere":
            v = 2 * (faz % 1) - 1
        else:
            v = math.sin(faz * math.tau)
        zarf = math.exp(-t * sonum) * min(1.0, (n - i) / (ORNEKLEME * 0.01))
        ornekler[b + i] += v * guc * zarf


# ---------------------------------------------------------------- ses tarifleri
def _tarifler():
    t = {}

    s = _bos(0.18); _gurultu(s, 0, 0.18, 0.9, 32, 0.35); _ton(s, 0, 0.12, 160, 60, 0.7, 25)
    t["tabanca"] = s
    s = _bos(0.12); _gurultu(s, 0, 0.12, 0.8, 45, 0.55); _ton(s, 0, 0.08, 190, 80, 0.6, 35)
    t["tufek"] = s
    s = _bos(0.1); _ton(s, 0, 0.08, 1500, 300, 0.35, 20, "kare"); _gurultu(s, 0, 0.06, 0.3, 50, 0.7)
    t["asa"] = s
    s = _bos(0.4); _gurultu(s, 0, 0.4, 1.0, 12, 0.22); _ton(s, 0, 0.25, 95, 38, 0.9, 12)
    t["pompali"] = s
    s = _bos(0.28); _ton(s, 0, 0.25, 460, 150, 0.5, 14, "ucgen"); _gurultu(s, 0, 0.04, 0.5, 60, 0.8)
    t["arbalet"] = s
    s = _bos(0.35); _gurultu(s, 0, 0.03, 0.5, 80, 0.9); _gurultu(s, 0.2, 0.05, 0.6, 70, 0.9)
    _ton(s, 0.2, 0.04, 1800, 1500, 0.15, 60)
    t["sarjor"] = s
    s = _bos(0.05); _gurultu(s, 0, 0.03, 0.35, 120, 0.95)
    t["bos"] = s
    s = _bos(0.06); _ton(s, 0, 0.05, 1100, 600, 0.25, 40); _gurultu(s, 0, 0.03, 0.2, 90, 0.8)
    t["vurus"] = s
    s = _bos(0.35); _gurultu(s, 0, 0.35, 0.55, 9, 0.25); _ton(s, 0, 0.3, 320, 70, 0.4, 8, "kare")
    t["olum"] = s
    s = _bos(0.22); _ton(s, 0, 0.2, 130, 45, 0.9, 12); _gurultu(s, 0, 0.12, 0.5, 30, 0.3)
    t["hasar"] = s
    s = _bos(0.16); _ton(s, 0, 0.06, 660, 660, 0.3, 10, "kare"); _ton(s, 0.07, 0.08, 990, 990, 0.3, 10, "kare")
    t["topla"] = s
    s = _bos(0.4)
    for i, f in enumerate((400, 520, 640, 820)):
        _ton(s, i * 0.08, 0.07, f, f * 1.3, 0.3, 20)
    t["iksir"] = s
    s = _bos(0.55)
    for i, f in enumerate((523, 659, 784, 1046)):
        _ton(s, i * 0.09, 0.2, f, f, 0.25, 6, "kare")
    t["seviye"] = s
    s = _bos(0.45)
    rnd = random.Random(5)
    for i in range(int(0.45 * ORNEKLEME)):
        x = i / (0.45 * ORNEKLEME)
        s[i] = rnd.uniform(-1, 1) * 0.5 * math.sin(math.pi * x)
    _ton(s, 0, 0.4, 200, 700, 0.25, 3)
    t["yetenek"] = s
    s = _bos(1.1); _gurultu(s, 0, 1.1, 1.2, 2.2, 0.06); _ton(s, 0, 1.0, 85, 50, 0.7, 2.5, "testere")
    t["kukreme"] = s
    s = _bos(0.9)
    for i in range(3):
        _ton(s, i * 0.3, 0.14, 880, 880, 0.22, 4, "kare"); _ton(s, i * 0.3 + 0.15, 0.14, 660, 660, 0.22, 4, "kare")
    t["alarm"] = s
    s = _bos(0.6); _ton(s, 0, 0.55, 220, 233, 0.35, 3, "testere"); _ton(s, 0, 0.55, 330, 349, 0.2, 3, "testere")
    t["dalga"] = s
    s = _bos(0.3); _ton(s, 0, 0.28, 120, 75, 0.5, 6, "kare")
    t["ork"] = s
    s = _bos(0.15); _ton(s, 0, 0.12, 300, 520, 0.18, 15, "ucgen")
    t["dusman_ates"] = s
    s = _bos(1.3)
    for i, f in enumerate((523, 659, 784, 1046, 784, 1046)):
        _ton(s, i * 0.12, 0.35 if i == 5 else 0.12, f, f, 0.22, 3, "kare")
    t["zafer"] = s
    s = _bos(0.9); _gurultu(s, 0, 0.9, 1.3, 4, 0.12); _ton(s, 0, 0.8, 70, 30, 0.9, 3)
    t["patlama"] = s
    s = _bos(0.3); _ton(s, 0, 0.3, 900, 200, 0.2, 6); _ton(s, 0, 0.3, 1200, 300, 0.12, 6)
    t["dogdu"] = s
    return t


class Sesler:
    """Ses efektlerini üretir ve çalar. Ses kartı yoksa sessizce devre dışı kalır."""

    def __init__(self):
        self.aktif = False
        self.sessiz = False
        self.ana_ses = 0.8            # 0..1 arası genel ses seviyesi (Ayarlar ekranından)
        self.__sesler = {}
        self.__son_calma = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(ORNEKLEME, -16, 1, 512)
            pygame.mixer.set_num_channels(32)
            frekans, _, kanal = pygame.mixer.get_init()
            for ad, ornekler in _tarifler().items():
                self.__sesler[ad] = self.__ses_yap(ornekler, frekans, kanal)
            self.aktif = True
        except (pygame.error, TypeError):
            self.aktif = False

    @staticmethod
    def __ses_yap(ornekler, frekans, kanal):
        if frekans != ORNEKLEME:   # karıştırıcı farklı hızdaysa yeniden örnekle
            oran = ORNEKLEME / frekans
            ornekler = [ornekler[min(len(ornekler) - 1, int(i * oran))] for i in range(int(len(ornekler) / oran))]
        veri = array.array("h", (int(max(-1.0, min(1.0, v * 0.6)) * 32767) for v in ornekler))
        if kanal == 2:
            cift = array.array("h")
            for v in veri:
                cift.append(v)
                cift.append(v)
            veri = cift
        return pygame.mixer.Sound(buffer=veri.tobytes())

    def cal(self, ad, ses=1.0, en_az_aralik=0.0):
        if not self.aktif or self.sessiz or ad not in self.__sesler:
            return
        simdi = pygame.time.get_ticks() / 1000
        if en_az_aralik and simdi - self.__son_calma.get(ad, -9) < en_az_aralik:
            return
        self.__son_calma[ad] = simdi
        ses_nesnesi = self.__sesler[ad]
        ses_nesnesi.set_volume(max(0.0, min(1.0, ses * self.ana_ses)))
        ses_nesnesi.play()
