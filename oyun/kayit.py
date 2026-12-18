"""
kayit.py
--------
Skorları, açılan başarımları ve ayarları bir JSON dosyasında saklayan
KayitYoneticisi sınıfı.

  - KAPSÜLLEME : Tüm kayıt verisi gizlidir (__veri). Dışarıdan sadece
                 skor_ekle(), basarim_ac(), ayar_degistir() gibi metotlarla
                 değişir; her değişiklikten sonra dosyaya otomatik yazılır.
  - Dosya bozulursa ya da hiç yoksa oyun çökmez, boş bir kayıtla başlar.

Kayıt dosyası kullanıcının ev klasöründe tutulur:
    Windows: C:\\Users\\<ad>\\.zindanin_derinlikleri\\kayit.json
Böylece exe hangi klasörde olursa olsun kayıtlar kaybolmaz.
"""

import copy
import json
import os
import time

VARSAYILAN = {
    "surum": 1,
    "skorlar": [],                 # [{isim, sinif, puan, bolum, kazandi, zorluk, sure, tarih}]
    "basarimlar": {},              # kimlik -> açıldığı tarih
    "ayarlar": {"zorluk": "normal", "ses": True, "ses_seviyesi": 0.8},
    "toplam": {"oyun": 0, "zafer": 0, "oldurme": 0},
}


class KayitYoneticisi:
    DOSYA_ADI = "kayit.json"
    EN_FAZLA_SKOR = 10

    def __init__(self, klasor=None):
        if klasor is None:
            klasor = os.environ.get("ZINDAN_KAYIT_KLASORU") or \
                os.path.join(os.path.expanduser("~"), ".zindanin_derinlikleri")
        self.__yol = os.path.join(klasor, self.DOSYA_ADI)
        self.__veri = self.__yukle()

    # ---------------------------------------------------------------- dosya
    def __yukle(self):
        veri = copy.deepcopy(VARSAYILAN)
        try:
            with open(self.__yol, encoding="utf-8") as dosya:
                okunan = json.load(dosya)
            for anahtar in ("skorlar", "basarimlar", "ayarlar", "toplam"):
                if isinstance(okunan.get(anahtar), type(veri[anahtar])):
                    if isinstance(veri[anahtar], dict):
                        veri[anahtar].update(okunan[anahtar])
                    else:
                        veri[anahtar] = okunan[anahtar]
        except (OSError, ValueError, AttributeError):
            pass                                  # dosya yok ya da bozuk: varsayılanla başla
        return veri

    def kaydet(self):
        """Önce geçici dosyaya yazar, sonra yerine koyar: yazarken oyun kapanırsa kayıt bozulmaz."""
        try:
            os.makedirs(os.path.dirname(self.__yol), exist_ok=True)
            gecici = self.__yol + ".tmp"
            with open(gecici, "w", encoding="utf-8") as dosya:
                json.dump(self.__veri, dosya, ensure_ascii=False, indent=2)
            os.replace(gecici, self.__yol)
            return True
        except OSError:
            return False

    @property
    def yol(self):
        return self.__yol

    # ---------------------------------------------------------------- skorlar
    def skor_ekle(self, isim, sinif, puan, bolum, kazandi, zorluk, sure):
        """Skoru ekler; tabloya girdiyse sırasını (1'den başlayarak), giremediyse None döndürür."""
        if puan <= 0:
            return None
        kayit = {"isim": isim, "sinif": sinif, "puan": int(puan), "bolum": bolum, "kazandi": kazandi,
                 "zorluk": zorluk, "sure": int(sure), "tarih": time.strftime("%d.%m.%Y")}
        skorlar = self.__veri["skorlar"] + [kayit]
        skorlar.sort(key=lambda s: s["puan"], reverse=True)
        self.__veri["skorlar"] = skorlar[:self.EN_FAZLA_SKOR]
        self.kaydet()
        for i, s in enumerate(self.__veri["skorlar"]):
            if s is kayit:
                return i + 1
        return None

    def en_iyi_skorlar(self):
        return [dict(s) for s in self.__veri["skorlar"]]

    @property
    def rekor(self):
        return self.__veri["skorlar"][0]["puan"] if self.__veri["skorlar"] else 0

    # ---------------------------------------------------------------- başarımlar
    def basarim_acik_mi(self, kimlik):
        return kimlik in self.__veri["basarimlar"]

    def basarim_ac(self, kimlik):
        """Başarımı açar. Yeni açıldıysa True döndürür."""
        if kimlik in self.__veri["basarimlar"]:
            return False
        self.__veri["basarimlar"][kimlik] = time.strftime("%d.%m.%Y")
        self.kaydet()
        return True

    @property
    def acik_basarim_sayisi(self):
        return len(self.__veri["basarimlar"])

    # ---------------------------------------------------------------- ayarlar
    def ayar(self, ad):
        return self.__veri["ayarlar"].get(ad, VARSAYILAN["ayarlar"].get(ad))

    def ayar_degistir(self, ad, deger):
        if ad not in VARSAYILAN["ayarlar"]:
            raise KeyError(f"Bilinmeyen ayar: {ad}")
        self.__veri["ayarlar"][ad] = deger
        self.kaydet()

    # ---------------------------------------------------------------- toplamlar
    def toplam(self, ad):
        return self.__veri["toplam"].get(ad, 0)

    def oyun_bitti(self, kazandi, oldurme):
        t = self.__veri["toplam"]
        t["oyun"] = t.get("oyun", 0) + 1
        t["zafer"] = t.get("zafer", 0) + (1 if kazandi else 0)
        t["oldurme"] = t.get("oldurme", 0) + oldurme
        self.kaydet()
