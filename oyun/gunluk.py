"""
gunluk.py
---------
Oyun içinde olan olayları (saldırı, iyileşme, seviye atlama...) bildiren
küçük bir mesaj sistemi.

Oyun sınıfları doğrudan print() kullanmaz, yaz() fonksiyonunu çağırır.
Böylece aynı sınıflar hem terminalde hem de oyun penceresinde çalışabilir:
pencere kendini "dinleyici" olarak kaydeder ve mesajları savaş günlüğünde gösterir.
"""

_dinleyiciler = []


def dinleyici_ekle(fonksiyon):
    _dinleyiciler.append(fonksiyon)


def dinleyicileri_temizle():
    _dinleyiciler.clear()


def yaz(mesaj, tur="normal"):
    """tur: 'normal', 'iyi', 'kotu', 'ozel' -> pencerede farklı renklerde gösterilir."""
    if not _dinleyiciler:
        print(mesaj)
        return
    for fonksiyon in _dinleyiciler:
        fonksiyon(mesaj, tur)
