"""
varliklar.py
------------
Renkler, yazı tipleri ve piksel sanatı karakter çizimleri.
Hiçbir resim dosyası kullanılmaz; tüm karakterler aşağıdaki metin
haritalarından kod ile çizilir.
"""

import pygame

# ---------------------------------------------------------------- RENKLER
ARKA = (14, 12, 20)
PANEL = (28, 24, 38)
PANEL_ACIK = (44, 38, 58)
KENAR = (96, 80, 120)
ALTIN = (240, 196, 90)
ALTIN_KOYU = (160, 118, 40)
BEYAZ = (238, 232, 222)
GRI = (150, 144, 160)
SOLUK = (100, 94, 112)
KIRMIZI = (220, 60, 70)
YESIL = (90, 200, 110)
MAVI = (80, 140, 240)
MOR = (170, 110, 240)
TURUNCU = (250, 150, 60)

GUNLUK_RENKLERI = {
    "normal": BEYAZ,
    "iyi": YESIL,
    "kotu": (240, 110, 110),
    "ozel": ALTIN,
}

# ---------------------------------------------------------------- YAZI TİPLERİ
_font_onbellek = {}


def yazi_tipi(boyut, kalin=False, baslik=False):
    """Windows'ta Segoe UI / Georgia, diğer sistemlerde benzerlerini kullanır."""
    anahtar = (boyut, kalin, baslik)
    if anahtar not in _font_onbellek:
        if baslik:
            adlar = "georgia,palatinolinotype,bookantiqua,dejavuserif,serif"
        else:
            adlar = "segoeui,trebuchetms,dejavusans,arial,sans"
        _font_onbellek[anahtar] = pygame.font.SysFont(adlar, boyut, bold=kalin)
    return _font_onbellek[anahtar]


# ---------------------------------------------------------------- PİKSEL SANATI
# Her harf bir rengi temsil eder, "." saydamdır.
# Çizim sırasında her şeklin etrafına otomatik koyu bir çerçeve eklenir.

SPRITE_VERILERI = {
    "Savasci": {
        "renkler": {"k": (20, 18, 28), "H": (185, 190, 200), "h": (120, 125, 140),
                    "S": (240, 200, 160), "e": (30, 30, 40), "A": (85, 110, 160),
                    "a": (55, 65, 100), "R": (180, 40, 55), "B": (225, 230, 240),
                    "G": (230, 185, 60), "b": (95, 62, 40)},
        "harita": [
            "......kkkk......",
            ".....kHHHHk...B.",
            "....kHHHHHHk..B.",
            "....khHHHHhk..B.",
            "....kSeSSeSk..B.",
            "....kSSSSSSk..B.",
            ".....kSSSSk...B.",
            "...RRaAAAAaR..B.",
            "..RRaAAGGAAaR.B.",
            "..RRaAAAAAAaRGGG",
            "..R.SaAAAAaS.SG.",
            "..R..aAAAAa.....",
            "..R..aaAAaa.....",
            ".....aa..aa.....",
            ".....bb..bb.....",
            "....bbb..bbb....",
        ],
    },
    "Buyucu": {
        "renkler": {"k": (20, 18, 28), "P": (115, 65, 180), "p": (70, 38, 120),
                    "Y": (245, 215, 80), "W": (235, 235, 240), "S": (240, 200, 160),
                    "e": (30, 30, 40), "O": (90, 220, 255), "o": (210, 250, 255),
                    "w": (125, 82, 45)},
        "harita": [
            "........kk......",
            ".oO....kPPk.....",
            "OOOO..kPPYPk....",
            ".OO..kPPPPPk....",
            "..w.kPPPPPPPk...",
            "..w.kpppppppk...",
            "..w..kSeSeSk....",
            "..w..kSSSSSk....",
            "..wS.kWWWWWk....",
            "..wSPPWWWWWPP...",
            "..w.PPPWWWPPPP..",
            "..w.PPPPYPPPPP..",
            "..w.pPPPPPPPPp..",
            "..w.pPPPPPPPPPp.",
            "..w.ppppppppppp.",
            "..w..kk....kk...",
        ],
    },
    "Okcu": {
        "renkler": {"k": (20, 18, 28), "L": (65, 150, 75), "l": (35, 92, 48),
                    "S": (240, 200, 160), "e": (30, 30, 40), "w": (145, 95, 48),
                    "s": (225, 225, 205), "b": (95, 62, 40)},
        "harita": [
            ".....kkkk.......",
            "....kLLLLk...w..",
            "...kLLLLLLk..sw.",
            "...kLSeSeLk..sw.",
            "...kLSSSSLk..sw.",
            "....kLSSLk...sw.",
            "...lLLLLLLl..sw.",
            "..wlLLwLLLLlSSw.",
            "..wlLLLwLLLl.sw.",
            "..wlLLLLwLLl.sw.",
            "...lLLLLLLLl.sw.",
            "....lbbbbbl..sw.",
            "....lLL.LLl..sw.",
            "....lLL.LLl..w..",
            ".....bb.bb......",
            "....bbb.bbb.....",
        ],
    },
    "Goblin": {
        "renkler": {"k": (20, 18, 28), "G": (115, 175, 65), "g": (70, 120, 40),
                    "r": (240, 40, 40), "c": (125, 82, 50), "D": (205, 210, 220),
                    "W": (240, 240, 230)},
        "harita": [
            "................",
            "................",
            "......kkkk......",
            "gG..kGGGGGGk..Gg",
            ".gGkGGGGGGGGkGg.",
            "..gGGrrGGrrGGg..",
            "...kGGGGGGGGk...",
            "...kGGkWWkGGk...",
            "....kGGGGGGk..D.",
            "...ccccccccc..D.",
            "..GcccccccccG.D.",
            "..G.ccccccc..Gc.",
            "....ccc.ccc.....",
            "....gg...gg.....",
            "...ggg...ggg....",
            "................",
        ],
    },
    "Ork": {
        "renkler": {"k": (20, 18, 28), "O": (105, 135, 85), "o": (68, 92, 58),
                    "T": (242, 236, 210), "r": (240, 50, 40), "M": (125, 112, 100),
                    "m": (82, 72, 66), "w": (125, 82, 45), "X": (195, 200, 210)},
        "harita": [
            "......kkkk......",
            ".....kOOOOk.....",
            "....kOOOOOOk....",
            "XX..kOrOOrOk....",
            "XXX.kOOOOOOk....",
            "XXw.kOTOOTOk....",
            "X.w..kooook.....",
            "..w.MMMMMMMMM...",
            "..wOMMmMMMmMMO..",
            "..wOMMMMMMMMMO..",
            "..OO.MMMMMMM.OO.",
            "..w..mmmmmmm....",
            "..w..ooo.ooo....",
            "..w..ooo.ooo....",
            ".....mmm.mmm....",
            "....mmmm.mmmm...",
        ],
    },
    "Iskelet": {
        "renkler": {"k": (20, 18, 28), "W": (228, 222, 202), "w": (160, 154, 138),
                    "R": (160, 95, 60), "r": (255, 70, 60)},
        "harita": [
            "................",
            ".....WWWWW......",
            "....WWWWWWW.....",
            "....WkrWkrW.....",
            "....WkkWkkW.....",
            "....WWWkWWW.....",
            ".....WkWkW......",
            "......WWW......R",
            "...WWwWWWwWW...R",
            "..W.wWkWkWw.W.R.",
            "..W..WwWwW...WR.",
            "..W...WWW.......",
            ".....WW.WW......",
            ".....W...W......",
            ".....W...W......",
            "....WW...WW.....",
        ],
    },
    "Ejderha": {
        "renkler": {"k": (20, 18, 28), "D": (195, 42, 42), "d": (120, 20, 30),
                    "Y": (235, 185, 75), "y": (190, 130, 40), "e": (255, 235, 80),
                    "H": (235, 225, 205), "N": (150, 30, 48), "T": (250, 250, 240)},
        "harita": [
            "..H.H.............dd....",
            "..HkHk..........ddNNd...",
            ".kDDDDk.......ddNNNNNd..",
            "kDeDDDDk....ddNNNNNNNNd.",
            "kDDDDDDDk..dNNNNNNNNNNd.",
            "kDDDDDDDDkdNNNdNNNdNNNd.",
            "TkdDDDDDDDDdNNdNNNdNNd..",
            ".TkkDDDDDDDDdddNNNdNd...",
            "..kTdkDDDDDDDDddddd.....",
            "......kDYDDDDDDDDDDd....",
            ".......kYYDDDDDDDDDDDd..",
            "........kYYYDDDDDDDDDDd.",
            "........kYyYYDDDDDDdDDDd",
            ".........kYYyYDDDDd.dDDd",
            ".........kdYYYDDDdd..dDd",
            "........kDDkdddDDDk...dd",
            "........kDk...kDDk.....d",
            ".......kDDk..kDDDk......",
            "......kkkk..kkkkk.......",
        ],
    },
    "Kurt": {
        "renkler": {"k": (20, 18, 28), "G": (155, 155, 168), "g": (100, 100, 115),
                    "e": (255, 220, 70), "W": (225, 225, 230)},
        "harita": [
            "..k.k.......",
            "..GkGk......",
            ".kGGGG......",
            "kGeGGGGGGGk.",
            "kGGGGGGGGGGk",
            ".WWGGGGGGGGG",
            "...GGGGGGGGg",
            "...gG.gG.gGg",
            "...g..g..g..",
        ],
    },
    "Peri": {
        "renkler": {"k": (20, 18, 28), "b": (150, 225, 255), "P": (245, 125, 195),
                    "p": (190, 80, 150), "S": (245, 210, 180), "e": (40, 30, 60)},
        "harita": [
            "...b....b...",
            "..bbb..bbb..",
            ".bbbb..bbbb.",
            ".bbbbPPbbbb.",
            "..bbPSSPbb..",
            "...bSeeSb...",
            "....SSSS....",
            "....pPPp....",
            "...pPPPPp...",
            "....pPPp....",
            ".....SS.....",
        ],
    },
    "Baykus": {
        "renkler": {"k": (20, 18, 28), "B": (150, 105, 60), "b": (100, 70, 40),
                    "W": (240, 235, 220), "Y": (245, 165, 45), "l": (205, 165, 115)},
        "harita": [
            "..k......k..",
            "..Bk....kB..",
            "..BBBBBBBB..",
            ".BWWBBBBWWB.",
            ".BWkWBBWkWB.",
            ".BWWBYYBWWB.",
            ".BBBBYYBBBB.",
            ".BbBlBlBBbB.",
            ".BbBBlBlBbB.",
            "..BBlBlBBB..",
            "...BBBBBB...",
            "...Y.YY.Y...",
        ],
    },
}


# ---------------------------------------------------------------- silah ve eşya çizimleri
_SILAH_RENK = {"k": (20, 18, 28), "M": (70, 68, 88), "m": (150, 148, 170), "w": (125, 82, 45),
               "G": (230, 185, 60), "P": (205, 135, 255), "O": (255, 150, 50), "Y": (255, 220, 120),
               "C": (110, 220, 255), "c": (220, 250, 255), "g": (150, 255, 150)}

SPRITE_VERILERI.update({
    "tabanca": {"renkler": _SILAH_RENK, "harita": [
        ".mmmmmmmmP",
        ".MMMMMMMMP",
        ".MwwG.....",
        ".ww.......",
    ]},
    "tufek": {"renkler": _SILAH_RENK, "harita": [
        "....mmmmmmmmmmmO",
        "wwwMMMMMMMMMMMMO",
        "wwwMGM.MM.......",
        "ww..M..MM.......",
    ]},
    "pompali": {"renkler": _SILAH_RENK, "harita": [
        "...mmmmmmmmmmmY",
        "wwwMMMMMMMMMMMY",
        "wwwMGMwwwww....",
        "ww.............",
    ]},
    "arbalet": {"renkler": _SILAH_RENK, "harita": [
        "........ww...",
        ".........w...",
        "wwwwMMMMMMMMg",
        ".........w...",
        "........ww...",
    ]},
    "asa": {"renkler": _SILAH_RENK, "harita": [
        "..............CC.",
        "wwwwwwwwwwwwwwCcC",
        "..............CC.",
    ]},
    "iksir": {"renkler": {"k": (20, 18, 28), "w": (150, 100, 60), "g": (200, 220, 240),
                          "R": (230, 50, 70), "r": (255, 140, 150)}, "harita": [
        "..ww..",
        "..gg..",
        ".gRRg.",
        "gRrRRg",
        "gRRRRg",
        ".gRRg.",
    ]},
    "cephane": {"renkler": {"k": (20, 18, 28), "W": (130, 90, 50), "w": (95, 62, 35),
                            "Y": (240, 200, 80), "y": (190, 140, 40)}, "harita": [
        ".YyYyYyY.",
        ".YyYyYyY.",
        "WWWWWWWWW",
        "WwwwYwwwW",
        "WwwwwwwwW",
        "WWWWWWWWW",
    ]},
    "zirh": {"renkler": {"k": (20, 18, 28), "B": (80, 120, 200), "b": (50, 80, 150),
                         "m": (170, 180, 200)}, "harita": [
        ".BB...BB.",
        "BBBb.bBBB",
        "BBBBBBBBB",
        "BmBBBBBmB",
        "BBBBBBBBB",
        ".bBBBBBb.",
        "..bbbbb..",
    ]},
})

_sprite_onbellek = {}


def sprite(ad, olcek, yansit=False, beyaz=False):
    """Metin haritasından çerçeveli bir pygame yüzeyi üretir (önbellekli)."""
    anahtar = (ad, olcek, yansit, beyaz)
    if anahtar in _sprite_onbellek:
        return _sprite_onbellek[anahtar]

    veri = SPRITE_VERILERI[ad]
    harita = veri["harita"]
    genislik = max(len(satir) for satir in harita)
    yukseklik = len(harita)
    # Haritanın etrafına 1 piksel boşluk ekle (çerçeve için)
    yuzey = pygame.Surface((genislik + 2, yukseklik + 2), pygame.SRCALPHA)
    dolu = set()
    for y, satir in enumerate(harita):
        for x, harf in enumerate(satir):
            if harf != ".":
                renk = (255, 255, 255) if beyaz else veri["renkler"][harf]
                yuzey.set_at((x + 1, y + 1), renk)
                dolu.add((x + 1, y + 1))
    cerceve = (255, 255, 255) if beyaz else (12, 10, 18)
    for (x, y) in dolu:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            komsu = (x + dx, y + dy)
            if komsu not in dolu:
                yuzey.set_at(komsu, cerceve)

    if yansit:
        yuzey = pygame.transform.flip(yuzey, True, False)
    yuzey = pygame.transform.scale(yuzey, (yuzey.get_width() * olcek, yuzey.get_height() * olcek))
    _sprite_onbellek[anahtar] = yuzey
    return yuzey


def onbellegi_temizle():
    """Pygame yeniden başlatıldığında eski yazı tiplerini ve çizimleri unutur."""
    _font_onbellek.clear()
    _sprite_onbellek.clear()
