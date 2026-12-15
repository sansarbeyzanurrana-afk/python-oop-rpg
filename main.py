"""
Zindanın Derinlikleri - Python OOP Aksiyon Oyunu
================================================
Oyunu başlatmak için:  python main.py

Proje yapısı:
  oyun/    -> oyunun kuralları (karakterler, silahlar, düşmanlar, dünya). Pencereden bağımsızdır.
  arayuz/  -> pygame ile çizilen oyun penceresi, ekranlar ve sesler.
"""

import os
import sys
import traceback

from arayuz.uygulama import Uygulama


if __name__ == "__main__":
    try:
        Uygulama().calistir()
    except Exception:
        # Pencere olmadan (pythonw / exe) çalışırken hatalar kaybolmasın diye dosyaya yazılır.
        klasor = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
        with open(os.path.join(klasor, "hata_kaydi.txt"), "w", encoding="utf-8") as dosya:
            traceback.print_exc(file=dosya)
        raise
