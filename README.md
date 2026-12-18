# Zindanın Derinlikleri – Python OOP Aksiyon Oyunu

Nesne Tabanlı Programlama dersi için **Python** ve **Pygame** ile geliştirilmiş, PUBG tarzı **gerçek zamanlı nişan alıp ateş etme** oyunu.
Projenin amacı **kalıtım, çok biçimlilik, soyutlama ve kapsülleme** ilkelerini gerçek bir oyun üzerinde göstermektir.

> Tüm karakterler, efektler ve **ses efektleri** kod ile üretilmiştir; hiçbir resim veya ses dosyası kullanılmaz.

## Özellikler

- 3 kahraman: **Savaşçı** (Kalkan Hücumu), **Büyücü** (Ateş Halkası), **Okçu** (Ok Yağmuru)
- 6 büyülü silah: Büyü Tabancası, Ejderha Tüfeği, Yıldırım Asası, Büyülü Pompalı, Keskin Arbalet, **Buz Asası**; her birinin şarjörü, cephanesi ve atış hızı farklı
- **Durum etkileri:** Ejderha Tüfeği düşmanı **yakar**, Buz Asası **dondurup yavaşlatır**, Goblin Şamanı'nın zehir topu kahramanı **zehirler**
- 6 düşman türü, her birinin kendi yapay zekası var: Goblin, Ork, İskelet, **Gölge Suikastçı** (görünmez olup arkana ışınlanır), **Goblin Şamanı** (dostlarını iyileştirir) ve **Kızıl Ejderha**
- 5 bölüm, dalga dalga gelen düşmanlar; son bölümde PUBG'deki gibi **daralan güvenli bölge**
- **Skor tablosu:** en iyi 10 skor bilgisayara kaydedilir
- **9 başarım:** İlk Kan, Keskin Nişancı, Kusursuz, Ejderha Avcısı, Efsane...; açılınca oyun içinde bildirim çıkar
- **Ayarlar:** Kolay / Normal / Zor seviyesi, ses açma-kapama ve ses seviyesi (kalıcı olarak kaydedilir)
- Yerden silah, cephane, iksir ve **zırh yeleği** toplama
- Mini harita, öldürme akışı, nişangah ve vuruş işareti, kamera sarsıntısı, ses efektleri

## v3.0'da Neler Değişti?

- Yeni bölüm **Gölge Ormanı**, yeni düşmanlar **Gölge Suikastçı** ve **Goblin Şamanı**
- Yeni silah **Buz Asası** ve durum etkileri sistemi (`oyun/etkiler.py`)
- Skor tablosu, başarımlar, ayarlar ekranı ve kayıt sistemi (`oyun/kayit.py`)
- Zorluk seviyeleri (`oyun/zorluk.py`)
- Yoldaşlar kaldırıldı; oyun kahraman seçiminden doğrudan başlıyor
- Hata düzeltmesi: düşman kahramana çok yakınken ya da kahraman köşeye sıkışmışken mermilerin düşmanın içinden geçmesi düzeltildi (mermiler artık bir karede gittikleri yolun tamamında çarpışma kontrolü yapıyor)

## Kontroller

Oyun tamamen **klavyeyle** oynanabilir; nişan otomatik olarak en yakın düşmana kilitlenir.
Fareyi oynatırsan elle nişan almaya geçer.

| Tuş | Görev |
|-----|-------|
| Ok tuşları / WASD | Yürü |
| X (veya sol tık) | Ateş et |
| C (veya Boşluk / sağ tık) | Özel yetenek |
| TAB / 1 2 3 / Tekerlek | Silah değiştir |
| R | Şarjör değiştir |
| Q | İksir iç |
| E | Yerdeki silahı al |
| ESC / M / F11 | Duraklat / Ses / Tam ekran |

## Nasıl Çalıştırılır?

- **Kısayol (Windows):** `Oyunu_Baslat.bat` dosyasına çift tıkla.
- **Terminal / VS Code:** `pip install -r requirements.txt` ve ardından `python main.py`
- **EXE:** `Exe_Olustur.bat` dosyasına çift tıkla; exe `dist/ZindaninDerinlikleri.exe` konumunda oluşur.

## Proje Yapısı

```
oyun/                  # OYUN KURALLARI (pencereden bağımsız)
├── varlik.py          # Soyut Varlik: haritadaki her şeyin atası
├── karakter.py        # Soyut Karakter: can, hareket, geri tepme
├── kahramanlar.py     # Kahraman, Savasci, Buyucu, Okcu
├── dusmanlar.py       # Dusman, Goblin, Ork, Iskelet, Golge, Saman, Ejderha (yapay zekalar)
├── etkiler.py         # DurumEtkisi, Yavaslama, Yanma, Zehir
├── silahlar.py        # Silah, Mermi ve 6 silah
├── ganimetler.py      # Ganimet, CanIksiri, CephaneKutusu, ZirhYelegi, SilahGanimeti
├── bolge.py           # GuvenliBolge (daralan bölge)
├── dunya.py           # Dunya: çarpışmalar, dalgalar, hasar, olaylar
├── macera.py          # Bolum ve Macera: bölümler, oyun akışı ve puan
├── zorluk.py          # Zorluk, Kolay, Normal, Zor
├── basarimlar.py      # Basarim ve 9 başarım, BasarimDenetleyici
└── kayit.py           # KayitYoneticisi: skorlar, başarımlar, ayarlar (JSON)
arayuz/                # OYUN PENCERESİ (pygame)
├── uygulama.py        # Pencere ve ana döngü
├── ekran.py           # Soyut Ekran
├── ekranlar.py        # Menü, seçim, sonuç, skor tablosu ve ayarlar ekranları
├── arena_ekrani.py    # Savaş ekranı, HUD, mini harita
├── bilesenler.py      # Buton, Cubuk, MetinKutusu, efektler
├── sesler.py          # Kodla üretilen ses efektleri
└── varliklar.py       # Renkler, yazı tipleri, piksel sanatı
```

## Sınıf Diyagramı

```
                       Varlik (soyut)
          /              |              \
 Karakter (soyut)      Mermi        Ganimet (soyut)
    /         \                          |
Kahraman     Dusman (soyut)        CanIksiri, CephaneKutusu,
(soyut)        |                   ZirhYelegi, SilahGanimeti
  |          Goblin, Ork, Iskelet,
Savasci      Golge, Saman, Ejderha
Buyucu
Okcu         Karakter  ◆──── DurumEtkisi (soyut)      (KOMPOZİSYON)
                              ├── Yavaslama
                              ├── Yanma
                              └── Zehir

Silah (soyut)                 Zorluk (soyut)        Basarim (soyut)
├── BuyuTabancasi             ├── Kolay             ├── IlkKan, Tecrubeli, Cephanelik
├── EjderhaTufegi             ├── Normal            ├── Kusursuz, KeskinNisanci
├── YildirimAsasi             └── Zor               ├── ZindanTemizleyici, GolgeAvcisi
├── BuyuluPompali                                   └── EjderhaAvcisi, Efsane
├── KeskinArbalet
└── BuzAsasi
```

## OOP İlkeleri Projede Nerede?

| İlke | Nerede? | Örnek |
|------|---------|-------|
| **Soyutlama** | `Varlik`, `Karakter`, `Kahraman`, `Dusman`, `Silah`, `Ganimet`, `DurumEtkisi`, `Basarim`, `Zorluk`, `Ekran` | `guncelle()`, `_yapay_zeka()`, `_yetenegi_uygula()`, `topla()`, `_tik()`, `kosul_saglandi_mi()` soyut metotlardır; bu sınıflardan nesne oluşturulamaz. |
| **Kalıtım** | Tüm oyun nesneleri | `Okcu → Kahraman → Karakter → Varlik`. Konum, can, hareket ve geri tepme kodu bir kez yazılır, tüm alt sınıflar miras alır. |
| **Kapsülleme** | `karakter.py`, `kahramanlar.py`, `silahlar.py`, `bolge.py` | Can (`__can`), zırh (`__zirh`), şarjördeki mermi (`__sarjordaki`), yetenek bekleme süresi gizlidir. Yalnızca `hasar_al()`, `ates_et()`, `sarjor_degistir()` gibi metotlarla değişir. |
| **Çok Biçimlilik** | `dunya.py`, `silahlar.py`, `uygulama.py` | `Dunya` her düşman için sadece `dusman.guncelle()` çağırır: Goblin koşar, Ork hücum eder, İskelet kemik atar, Ejderha ateş püskürür. `silah.ates_et()` pompalıda 7 saçma, arbalette delici ok üretir. `ganimet.topla()` her eşyada farklı çalışır. |

## Geliştirici

Beyzanur Rana Sansar – Bingöl Üniversitesi, Bilgisayar Programcılığı
