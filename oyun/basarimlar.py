"""
basarimlar.py
-------------
Oyuncunun açabileceği başarımlar (achievements).

    Basarim (soyut)
      ├── IlkKan, ZindanTemizleyici, Tecrubeli, Cephanelik
      ├── Kusursuz, KeskinNisanci, GolgeAvcisi
      └── EjderhaAvcisi, Efsane

  - SOYUTLAMA      : kosul_saglandi_mi() soyut metottur.
  - ÇOK BİÇİMLİLİK : BasarimDenetleyici her başarım için sadece
                     basarim.kosul_saglandi_mi(durum) çağırır; her başarım
                     kendi koşulunu kendisi bilir. Yeni başarım eklemek için
                     yeni bir alt sınıf yazıp listeye eklemek yeterlidir.

"durum" sözlüğü arena ekranı tarafından hazırlanır:
    oldurme, seviye, dolu_slot, bolum_bitti (bölüm no ya da None),
    bolum_hasarsiz, bolum_atis, bolum_isabet_orani, kazandi, zorluk
"""

from abc import ABC, abstractmethod


class Basarim(ABC):
    KIMLIK = ""
    AD = ""
    ACIKLAMA = ""
    RENK = (240, 196, 90)

    @abstractmethod
    def kosul_saglandi_mi(self, durum):
        pass


class IlkKan(Basarim):
    KIMLIK, AD, ACIKLAMA = "ilk_kan", "İlk Kan", "İlk düşmanını alt et."

    def kosul_saglandi_mi(self, durum):
        return durum["oldurme"] >= 1


class ZindanTemizleyici(Basarim):
    KIMLIK, AD, ACIKLAMA = "temizleyici", "Zindan Temizleyici", "Tek oyunda 100 düşman yen."
    RENK = (230, 110, 90)

    def kosul_saglandi_mi(self, durum):
        return durum["oldurme"] >= 100


class Tecrubeli(Basarim):
    KIMLIK, AD, ACIKLAMA = "tecrubeli", "Tecrübeli", "5. seviyeye ulaş."
    RENK = (130, 200, 255)

    def kosul_saglandi_mi(self, durum):
        return durum["seviye"] >= 5


class Cephanelik(Basarim):
    KIMLIK, AD, ACIKLAMA = "cephanelik", "Cephanelik", "Üç silah yuvasını da doldur."
    RENK = (255, 200, 110)

    def kosul_saglandi_mi(self, durum):
        return durum["dolu_slot"] >= 3


class Kusursuz(Basarim):
    KIMLIK, AD, ACIKLAMA = "kusursuz", "Kusursuz", "Bir bölümü hiç hasar almadan bitir."
    RENK = (180, 240, 255)

    def kosul_saglandi_mi(self, durum):
        return durum["bolum_bitti"] is not None and durum["bolum_hasarsiz"]


class KeskinNisanci(Basarim):
    KIMLIK, AD, ACIKLAMA = "keskin", "Keskin Nişancı", "Bir bölümü %70 isabetle bitir."
    RENK = (150, 255, 150)

    def kosul_saglandi_mi(self, durum):
        return (durum["bolum_bitti"] is not None and durum["bolum_atis"] >= 30
                and durum["bolum_isabet_orani"] >= 70)


class GolgeAvcisi(Basarim):
    KIMLIK, AD, ACIKLAMA = "golge", "Gölge Avcısı", "Gölge Ormanı'nı temizle."
    RENK = (190, 140, 255)

    def kosul_saglandi_mi(self, durum):
        return durum["bolum_bitti"] == 4


class EjderhaAvcisi(Basarim):
    KIMLIK, AD, ACIKLAMA = "ejderha", "Ejderha Avcısı", "Kızıl Ejderha'yı yen."
    RENK = (255, 110, 70)

    def kosul_saglandi_mi(self, durum):
        return durum["kazandi"]


class Efsane(Basarim):
    KIMLIK, AD, ACIKLAMA = "efsane", "Efsane", "Oyunu Zor seviyede bitir."
    RENK = (255, 80, 80)

    def kosul_saglandi_mi(self, durum):
        return durum["kazandi"] and durum["zorluk"] == "zor"


TUM_BASARIMLAR = [IlkKan(), ZindanTemizleyici(), Tecrubeli(), Cephanelik(), Kusursuz(),
                  KeskinNisanci(), GolgeAvcisi(), EjderhaAvcisi(), Efsane()]


class BasarimDenetleyici:
    """Başarımları denetler ve yeni açılanları kayıt dosyasına yazar."""

    def __init__(self, kayit, basarimlar=None):
        self.__kayit = kayit
        self.__basarimlar = basarimlar or TUM_BASARIMLAR

    def denetle(self, durum):
        """Bu çağrıda YENİ açılan başarımların listesini döndürür."""
        yeniler = []
        for b in self.__basarimlar:
            if not self.__kayit.basarim_acik_mi(b.KIMLIK) and b.kosul_saglandi_mi(durum):   # ÇOK BİÇİMLİLİK
                self.__kayit.basarim_ac(b.KIMLIK)
                yeniler.append(b)
        return yeniler


def bos_durum(**degerler):
    """Eksik alanları varsayılanlarla dolduran yardımcı."""
    durum = {"oldurme": 0, "seviye": 1, "dolu_slot": 0, "bolum_bitti": None, "bolum_hasarsiz": False,
             "bolum_atis": 0, "bolum_isabet_orani": 0, "kazandi": False, "zorluk": "normal"}
    durum.update(degerler)
    return durum
