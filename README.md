# Zindanın Derinlikleri – Python OOP RPG

Nesne Tabanlı Programlama dersi için **Python** ve **Pygame** ile geliştirilmiş, piksel sanatı grafikli,
sıra tabanlı bir RPG oyunu. Projenin amacı **kalıtım, çok biçimlilik, soyutlama ve kapsülleme**
ilkelerini gerçek bir oyun üzerinde göstermektir.

> Tüm karakterler ve efektler kod ile çizilmiştir; hiçbir resim dosyası kullanılmaz.

## Özellikler

- 3 kahraman sınıfı: **Savaşçı**, **Büyücü**, **Okçu**; her birinin kendine özgü saldırısı ve özel yeteneği var
- 3 yoldaş: **Kurt** (saldırır), **Peri** (iyileştirir), **Baykuş** (mana getirir)
- 4 bölüm: Goblin → Ork → İskelet → **Kızıl Ejderha (Boss)**
- İksirler, ganimet, tecrübe puanı ve seviye atlama
- Animasyonlu can/mana çubukları, uçuşan hasar sayıları, vuruş efektleri, ekran sarsıntısı
- Titreyen meşaleli zindan arka planı, ekranlar arası yumuşak geçişler
- Klavye kısayolları: `1` Saldır · `2` Yetenek · `3` Çanta · `4` Kaç · `F11` Tam ekran

## Nasıl Çalıştırılır?

Python 3.9 veya üzeri gerekir.

**Yol 1 – Kısayol (Windows):** `Oyunu_Baslat.bat` dosyasına çift tıkla. İlk seferde gerekli kütüphane otomatik kurulur.

**Yol 2 – Terminal / VS Code:**

```bash
pip install -r requirements.txt
python main.py
```

**Yol 3 – EXE (Windows):** `Exe_Olustur.bat` dosyasına çift tıkla. İşlem bitince
`dist/ZindaninDerinlikleri.exe` oluşur. Bu exe, Python kurulu olmayan bilgisayarlarda da çalışır.

## Proje Yapısı

```
python-oop-rpg/
├── main.py                 # Oyunun giriş noktası
├── requirements.txt        # Gerekli kütüphane (pygame-ce)
├── Oyunu_Baslat.bat        # Çift tıklayınca oyunu başlatır
├── Exe_Olustur.bat         # Çift tıklayınca .exe dosyası oluşturur
├── oyun/                   # OYUN KURALLARI (pencereden bağımsız)
│   ├── karakter.py         # Soyut Karakter sınıfı
│   ├── kahramanlar.py      # Kahraman, Savasci, Buyucu, Okcu
│   ├── dusmanlar.py        # Dusman, Goblin, Ork, Iskelet, Ejderha
│   ├── yoldaslar.py        # Yoldas, Kurt, Peri, Baykus
│   ├── esyalar.py          # Esya, CanIksiri, ManaIksiri, GucIksiri
│   ├── savas.py            # Savas sınıfı (adım adım savaş)
│   ├── macera.py           # Macera sınıfı (bölümler, ganimet, dinlenme)
│   └── gunluk.py           # Olay mesajları sistemi
└── arayuz/                 # OYUN PENCERESİ (pygame)
    ├── uygulama.py         # Pencere ve ana döngü
    ├── ekranlar.py         # Ekran, BaslangicEkrani, SecimEkrani, SavasEkrani, SonucEkrani...
    ├── bilesenler.py       # Buton, Cubuk, MetinKutusu, YuzenYazi, Parcacik, Arkaplan
    └── varliklar.py        # Renkler, yazı tipleri, piksel sanatı çizimleri
```

## Sınıf Diyagramı

```
                Karakter  (soyut)
               /                \
       Kahraman (soyut)        Dusman
       /     |      \        /   |    |     \
 Savasci  Buyucu   Okcu  Goblin Ork Iskelet Ejderha

   Yoldas (soyut)               Esya (soyut)
   /    |     \               /      |       \
 Kurt  Peri  Baykus   CanIksiri ManaIksiri GucIksiri

                     Ekran (soyut)
      /          /           |           \            \
 Baslangic  SecimEkrani   SavasEkrani  SonucEkrani
            (soyut)
            /       \
   KahramanSecim  YoldasSecim
```

## OOP İlkeleri Projede Nerede?

| İlke | Nerede? | Örnek |
|------|---------|-------|
| **Soyutlama** | `Karakter`, `Kahraman`, `Yoldas`, `Esya`, `Ekran`, `SecimEkrani` | `ABC` ve `@abstractmethod` kullanılır. `saldir()`, `ozel_yetenek()`, `yardim_et()`, `kullan()`, `ciz()` soyut metotlardır. Bu sınıflardan doğrudan nesne oluşturulamaz. |
| **Kalıtım** | Tüm karakter, yoldaş, eşya ve ekran sınıfları | `Savasci → Kahraman → Karakter`. Can, hasar alma ve iyileşme kodu bir kez yazılır, tüm sınıflar miras alır. `KahramanSecimEkrani` ve `YoldasSecimEkrani` kart çizimini `SecimEkrani`'ndan miras alır. |
| **Kapsülleme** | `karakter.py`, `kahramanlar.py`, `macera.py`, `bilesenler.py` | Can, mana ve tecrübe `__can`, `__mana`, `__tecrube` olarak gizlidir ve `@property` ile sadece okunabilir. Can yalnızca `hasar_al()` ve `iyiles()` ile değişir; 0'ın altına veya maksimumun üstüne çıkamaz. |
| **Çok Biçimlilik** | `savas.py`, `uygulama.py` | `Savas` sınıfı sadece `kahraman.saldir()`, `dusman.saldir()`, `yoldas.yardim_et()`, `esya.kullan()` çağırır; nesne hangi sınıftansa onun davranışı çalışır (Okçu kritik vurur, Ork ıska geçebilir, Ejderha ateş püskürür, İskelet dirilir). `Uygulama` da hangi ekranda olduğunu bilmeden `ekran.ciz()` çağırır. |

## Geliştirici

Beyzanur Rana Sansar – Bingöl Üniversitesi, Bilgisayar Programcılığı
