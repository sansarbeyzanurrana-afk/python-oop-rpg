"""
ekranlar.py
-----------
Menü, seçim ve sonuç ekranları. Savaş ekranı arena_ekrani.py içindedir.

    Ekran (soyut)                      -> arayuz/ekran.py
      ├── BaslangicEkrani
      ├── SecimEkrani (soyut)
      │     └── KahramanSecimEkrani
      ├── ArenaEkrani                  -> arayuz/arena_ekrani.py
      ├── SonucEkrani
      ├── SkorEkrani                   (en iyi skorlar + başarımlar)
      └── AyarlarEkrani                (zorluk, ses)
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
from oyun.basarimlar import TUM_BASARIMLAR, BasarimDenetleyici, bos_durum
from oyun.macera import Macera
from oyun.zorluk import ZORLUKLAR, zorluk_bul

SINIF_RENGI = {"Savasci": (190, 70, 70), "Buyucu": (130, 80, 200), "Okcu": (60, 150, 80)}


def sprite_olcegi(ad):
    return {"Ejderha": 11, "Ork": 10}.get(ad, 9)


# ======================================================================== BAŞLANGIÇ
class BaslangicEkrani(Ekran):
    def __init__(self, uygulama):
        super().__init__(uygulama)
        sol, sag = GENISLIK // 2 - 160, GENISLIK // 2 + 4
        self.butonlar = {
            "yeni": Buton((sol, 420, 320, 62), "Yeni Oyun", (150, 60, 60), boyut=28),
            "skor": Buton((sol, 496, 156, 50), "Skorlar", (150, 115, 45), boyut=20),
            "ayar": Buton((sag, 496, 156, 50), "Ayarlar", (60, 100, 130), boyut=20),
            "nasil": Buton((sol, 558, 156, 50), "Nasıl Oynanır?", (70, 70, 120), boyut=18),
            "cikis": Buton((sag, 558, 156, 50), "Çıkış", (60, 55, 75), boyut=20),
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
        if self.butonlar["yeni"].olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_RETURN):
            self.uygulama.ekran_degistir(KahramanSecimEkrani(self.uygulama))
        elif self.butonlar["skor"].olay_isle(olay):
            self.uygulama.ekran_degistir(SkorEkrani(self.uygulama))
        elif self.butonlar["ayar"].olay_isle(olay):
            self.uygulama.ekran_degistir(AyarlarEkrani(self.uygulama))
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
                                            ("Okcu", 1000, 8), ("Goblin", 1135, 6)]):
            s = sprite(ad, olcek)
            zipla = 6 * abs(math.sin(self.sure * 2 + i))
            yuzey.blit(s, s.get_rect(midbottom=(x, 600 - zipla)))
        for b in self.butonlar.values():
            b.ciz(yuzey)
        kayit = self.uygulama.kayit
        z = self.uygulama.zorluk
        bilgi = f"Rekor: {kayit.rekor}   •   Başarımlar: {kayit.acik_basarim_sayisi}/{len(TUM_BASARIMLAR)}"
        metin_ciz(yuzey, bilgi, V.yazi_tipi(16, True), (220, 200, 160), (GENISLIK // 2, 624), "orta")
        metin_ciz(yuzey, f"Zorluk: {z.AD}", V.yazi_tipi(15, True), z.RENK, (GENISLIK // 2, 648), "orta", False)
        metin_ciz(yuzey, "Beyzanur Rana Sansar  •  Python & Pygame  •  v3.0", V.yazi_tipi(16), V.SOLUK,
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
            "• Bir kahraman seç. Zorluk seviyesini Ayarlar'dan değiştirebilirsin.",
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
    """Seçim ekranlarının ortak atası (KALITIM). Yeni bir seçim ekranı eklemek kolay olsun diye ayrıdır."""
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
    ILERI_METNI = "Maceraya Başla"

    def __init__(self, uygulama):
        super().__init__(uygulama, KAHRAMAN_SINIFLARI)
        self.ileri.rect.width = 250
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
        self.uygulama.ekran_degistir(ArenaEkrani(self.uygulama, Macera(kahraman, self.uygulama.zorluk)))

    def geri_don(self):
        self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))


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
        self.__sonucu_kaydet()

    def __sonucu_kaydet(self):
        """Puanı hesaplar, skor tablosuna ve toplam istatistiklere yazar, son başarımları denetler."""
        kayit, k, m = self.uygulama.kayit, self.k, self.macera
        self.puan = m.son_puan(self.kazandi)
        onceki_rekor = kayit.rekor
        self.sira = kayit.skor_ekle(k.isim, k.GORUNEN_AD, self.puan, m.bolum.no, self.kazandi,
                                    m.zorluk.AD, m.toplam_sure)
        self.yeni_rekor = self.puan > onceki_rekor
        kayit.oyun_bitti(self.kazandi, k.istatistik["oldurme"])
        durum = bos_durum(oldurme=k.istatistik["oldurme"], seviye=k.seviye, kazandi=self.kazandi,
                          zorluk=m.zorluk.KIMLIK, dolu_slot=sum(1 for s in k.silahlar if s))
        self.yeni_basarimlar = BasarimDenetleyici(kayit).denetle(durum)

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
        if self.yeni_basarimlar:
            yazi = "Yeni başarım: " + ", ".join(b.AD for b in self.yeni_basarimlar)
            metin_ciz(yuzey, yazi, V.yazi_tipi(18, True), V.ALTIN, (GENISLIK // 2, 212), "orta")

        ad = type(self.k).__name__
        s = sprite(ad, 11)
        if not self.kazandi:
            s = pygame.transform.rotate(s, 90)
        zipla = 12 * abs(math.sin(self.sure * 3)) if self.kazandi else 0
        yuzey.blit(s, s.get_rect(midbottom=(GENISLIK // 2 - 260, 540 - zipla)))

        ist = self.k.istatistik
        oran = int(100 * ist["isabet"] / ist["atis"]) if ist["atis"] else 0
        sure = self.macera.toplam_sure

        def ad_ve_tur(nesne):
            return nesne.isim if nesne.isim == nesne.GORUNEN_AD else f"{nesne.isim} ({nesne.GORUNEN_AD})"
        bilgiler = [("Kahraman", ad_ve_tur(self.k)),
                    ("Öldürme", str(ist["oldurme"])),
                    ("İsabet oranı", f"%{oran}"),
                    ("Verilen hasar", str(ist["verilen_hasar"])),
                    ("Seviye", str(self.k.seviye)),
                    ("Zorluk", self.macera.zorluk.AD),
                    ("Süre", f"{int(sure // 60)}:{int(sure % 60):02d}")]
        r = pygame.Rect(GENISLIK // 2 - 80, 244, 460, 112 + len(bilgiler) * 34)
        panel_ciz(yuzey, r, alfa=225)
        # puan en üstte, büyük
        metin_ciz(yuzey, "PUAN", V.yazi_tipi(15, True), V.GRI, (r.x + 28, r.y + 20), golge=False)
        metin_ciz(yuzey, f"{self.puan:,}".replace(",", "."), V.yazi_tipi(40, True), V.ALTIN,
                  (r.x + 28, r.y + 38))
        if self.yeni_rekor:
            nabiz = 0.75 + 0.25 * math.sin(self.sure * 6)
            metin_ciz(yuzey, "YENİ REKOR!", V.yazi_tipi(22, True), (255, int(200 * nabiz), 90),
                      (r.right - 28, r.y + 48), "sag")
        elif self.sira:
            metin_ciz(yuzey, f"Skor tablosunda #{self.sira}", V.yazi_tipi(18, True), (220, 200, 160),
                      (r.right - 28, r.y + 52), "sag")
        pygame.draw.line(yuzey, (70, 64, 84), (r.x + 20, r.y + 96), (r.right - 20, r.y + 96), 2)
        for i, (a, d) in enumerate(bilgiler):
            y = r.y + 110 + i * 34
            metin_ciz(yuzey, a, V.yazi_tipi(18), V.GRI, (r.x + 28, y), golge=False)
            metin_ciz(yuzey, d, V.yazi_tipi(18, True), V.BEYAZ, (r.right - 28, y), "sag")
        self.tekrar.ciz(yuzey)
        self.menu.ciz(yuzey)


BEYAZ_SOLUK = (225, 215, 205)


# ======================================================================== SKORLAR VE BAŞARIMLAR
class SkorEkrani(Ekran):
    """En iyi 10 skor ve tüm başarımlar (açık olanlar altın, kilitliler gri)."""

    def __init__(self, uygulama):
        super().__init__(uygulama)
        self.geri = Buton((40, 640, 150, 48), "‹  Geri", (60, 55, 75), boyut=20)
        self.skorlar = uygulama.kayit.en_iyi_skorlar()

    def olay_isle(self, olay):
        if self.geri.olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE):
            self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))

    def guncelle(self, dt):
        self.uygulama.arkaplan.guncelle(dt)
        self.geri.guncelle(dt)

    def ciz(self, yuzey):
        self.uygulama.arkaplan.ciz(yuzey)
        self.baslik_ciz(yuzey, "Skorlar ve Başarımlar")
        kayit = self.uygulama.kayit

        # ---- sol: skor tablosu
        r = pygame.Rect(40, 110, 640, 510)
        panel_ciz(yuzey, r, alfa=230)
        metin_ciz(yuzey, "EN İYİ 10 SKOR", V.yazi_tipi(20, True, True), V.ALTIN, (r.x + 24, r.y + 18))
        basliklar = [("#", 24), ("Kahraman", 64), ("Bölüm", 300), ("Zorluk", 380), ("Puan", 616)]
        for ad, x in basliklar:
            metin_ciz(yuzey, ad, V.yazi_tipi(14, True), V.SOLUK, (r.x + x, r.y + 58), "sag" if ad == "Puan" else "sol",
                      golge=False)
        if not self.skorlar:
            metin_ciz(yuzey, "Henüz skor yok. İlk maceraya atıl!", V.yazi_tipi(19), V.GRI,
                      (r.centerx, r.y + 220), "orta")
        for i, s in enumerate(self.skorlar):
            y = r.y + 88 + i * 40
            if i % 2 == 0:
                serit = pygame.Surface((r.width - 28, 36), pygame.SRCALPHA)
                serit.fill((255, 255, 255, 10))
                yuzey.blit(serit, (r.x + 14, y - 6))
            renk = [V.ALTIN, (200, 205, 215), (205, 140, 80)][i] if i < 3 else V.BEYAZ
            metin_ciz(yuzey, str(i + 1), V.yazi_tipi(18, True), renk, (r.x + 24, y))
            isim = s["isim"] if s["isim"] == s["sinif"] else f"{s['isim']} ({s['sinif']})"
            metin_ciz(yuzey, isim[:26], V.yazi_tipi(17, True), V.BEYAZ, (r.x + 64, y + 1))
            bolum = "Zafer!" if s["kazandi"] else f"{s['bolum']}. bölüm"
            metin_ciz(yuzey, bolum, V.yazi_tipi(16), V.ALTIN if s["kazandi"] else V.GRI, (r.x + 300, y + 2),
                      golge=False)
            z = zorluk_bul(str(s["zorluk"]).lower())
            metin_ciz(yuzey, s["zorluk"], V.yazi_tipi(16, True), z.RENK, (r.x + 380, y + 2), golge=False)
            metin_ciz(yuzey, f"{s['puan']:,}".replace(",", "."), V.yazi_tipi(18, True), renk, (r.x + 616, y), "sag")

        # ---- sağ: başarımlar
        r2 = pygame.Rect(700, 110, 540, 510)
        panel_ciz(yuzey, r2, alfa=230)
        metin_ciz(yuzey, f"BAŞARIMLAR  {kayit.acik_basarim_sayisi}/{len(TUM_BASARIMLAR)}",
                  V.yazi_tipi(20, True, True), V.ALTIN, (r2.x + 24, r2.y + 18))
        for i, b in enumerate(TUM_BASARIMLAR):
            y = r2.y + 60 + i * 49
            acik = kayit.basarim_acik_mi(b.KIMLIK)
            kutu = pygame.Rect(r2.x + 16, y, r2.width - 32, 44)
            panel_ciz(yuzey, kutu, (34, 30, 44) if acik else (24, 22, 30), b.RENK if acik else (54, 50, 62),
                      240, 10, 2 if acik else 1)
            simge = V.sprite("kupa" if acik else "kilit", 3)
            yuzey.blit(simge, simge.get_rect(center=(kutu.x + 26, kutu.centery)))
            metin_ciz(yuzey, b.AD, V.yazi_tipi(17, True), V.BEYAZ if acik else V.SOLUK, (kutu.x + 52, kutu.y + 3))
            metin_ciz(yuzey, b.ACIKLAMA, V.yazi_tipi(14), V.GRI if acik else V.SOLUK, (kutu.x + 52, kutu.y + 23),
                      golge=False)

        t = kayit
        metin_ciz(yuzey, f"Toplam: {t.toplam('oyun')} oyun  •  {t.toplam('zafer')} zafer  •  "
                         f"{t.toplam('oldurme')} düşman", V.yazi_tipi(16, True), V.GRI,
                  (GENISLIK // 2 + 80, 652), "orta", golge=False)
        self.geri.ciz(yuzey)


# ======================================================================== AYARLAR
class AyarlarEkrani(Ekran):
    """Zorluk ve ses ayarları. Her değişiklik kayıt dosyasına hemen yazılır."""

    def __init__(self, uygulama):
        super().__init__(uygulama)
        self.kayit = uygulama.kayit
        self.panel = pygame.Rect(GENISLIK // 2 - 340, 120, 680, 470)
        x0 = self.panel.x + 40
        self.zorluk_butonlari = [Buton((x0 + i * 205, self.panel.y + 96, 190, 56), z.AD,
                                       tuple(c // 2 for c in z.RENK), boyut=22) for i, z in enumerate(ZORLUKLAR)]
        self.ses_butonu = Buton((x0, self.panel.y + 290, 190, 52), "", (60, 100, 130), boyut=20)
        self.azalt = Buton((x0 + 300, self.panel.y + 290, 60, 52), "-", (70, 70, 120), boyut=26)
        self.arttir = Buton((x0 + 540, self.panel.y + 290, 60, 52), "+", (70, 70, 120), boyut=26)
        self.geri = Buton((40, 640, 150, 48), "‹  Geri", (60, 55, 75), boyut=20)

    def butonlar(self):
        return self.zorluk_butonlari + [self.ses_butonu, self.azalt, self.arttir, self.geri]

    def olay_isle(self, olay):
        ses = self.uygulama.sesler
        if self.geri.olay_isle(olay) or (olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE):
            self.uygulama.ekran_degistir(BaslangicEkrani(self.uygulama))
            return
        for buton, z in zip(self.zorluk_butonlari, ZORLUKLAR):
            if buton.olay_isle(olay):
                self.kayit.ayar_degistir("zorluk", z.KIMLIK)
                ses.cal("bos", 0.6)
        if self.ses_butonu.olay_isle(olay):
            ses.sessiz = not ses.sessiz
            self.kayit.ayar_degistir("ses", not ses.sessiz)
            ses.cal("topla", 0.6)
        for buton, adim in ((self.azalt, -0.1), (self.arttir, 0.1)):
            if buton.olay_isle(olay):
                ses.ana_ses = round(max(0.0, min(1.0, ses.ana_ses + adim)), 1)
                self.kayit.ayar_degistir("ses_seviyesi", ses.ana_ses)
                ses.cal("topla", 0.8)

    def guncelle(self, dt):
        self.uygulama.arkaplan.guncelle(dt)
        for b in self.butonlar():
            b.guncelle(dt)

    def ciz(self, yuzey):
        self.uygulama.arkaplan.ciz(yuzey)
        self.baslik_ciz(yuzey, "Ayarlar")
        r = self.panel
        panel_ciz(yuzey, r, alfa=235)
        secili = self.uygulama.zorluk
        ses = self.uygulama.sesler

        metin_ciz(yuzey, "ZORLUK", V.yazi_tipi(20, True, True), V.ALTIN, (r.x + 40, r.y + 40))
        for buton, z in zip(self.zorluk_butonlari, ZORLUKLAR):
            if z.KIMLIK == secili.KIMLIK:
                pygame.draw.rect(yuzey, z.RENK, buton.rect.inflate(10, 10), 3, border_radius=14)
            buton.ciz(yuzey)
        metin_ciz(yuzey, secili.ACIKLAMA, V.yazi_tipi(17), secili.RENK, (r.centerx, r.y + 172), "orta")
        metin_ciz(yuzey, f"Puan çarpanı: x{secili.PUAN_CARPANI:g}", V.yazi_tipi(15, True), V.GRI,
                  (r.centerx, r.y + 198), "orta", golge=False)

        metin_ciz(yuzey, "SES", V.yazi_tipi(20, True, True), V.ALTIN, (r.x + 40, r.y + 246))
        self.ses_butonu.metin = "Ses: Kapalı" if ses.sessiz else "Ses: Açık"
        self.ses_butonu.renk = (110, 60, 60) if ses.sessiz else (60, 120, 80)
        self.ses_butonu.ciz(yuzey)
        metin_ciz(yuzey, "Seviye", V.yazi_tipi(15, True), V.GRI, (r.x + 326, r.y + 306), "sag", golge=False)
        self.azalt.ciz(yuzey)
        self.arttir.ciz(yuzey)
        cubuk = pygame.Rect(r.x + 412, r.y + 308, 160, 16)
        pygame.draw.rect(yuzey, (20, 18, 26), cubuk, border_radius=8)
        pygame.draw.rect(yuzey, V.ALTIN if not ses.sessiz else V.SOLUK,
                         (cubuk.x, cubuk.y, int(cubuk.width * ses.ana_ses), cubuk.height), border_radius=8)
        metin_ciz(yuzey, f"%{int(ses.ana_ses * 100)}", V.yazi_tipi(15, True), V.BEYAZ, (cubuk.centerx, cubuk.y - 24),
                  "orta", golge=False)

        metin_ciz(yuzey, "Oyun sırasında M tuşu sesi açıp kapatır, F11 tam ekran yapar.", V.yazi_tipi(15),
                  V.SOLUK, (r.centerx, r.bottom - 64), "orta", golge=False)
        metin_ciz(yuzey, f"Kayıt dosyası: {self.kayit.yol}", V.yazi_tipi(13), V.SOLUK,
                  (r.centerx, r.bottom - 38), "orta", golge=False)
        self.geri.ciz(yuzey)

