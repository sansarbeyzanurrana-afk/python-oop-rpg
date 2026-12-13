"""
Zindanın Derinlikleri - Python OOP RPG
======================================
Oyunu başlatmak için:  python main.py

Proje yapısı:
  oyun/    -> oyunun kuralları (karakterler, düşmanlar, savaş). Pencereden bağımsızdır.
  arayuz/  -> pygame ile çizilen oyun penceresi ve ekranlar.
"""

from arayuz.uygulama import Uygulama


if __name__ == "__main__":
    Uygulama().calistir()
