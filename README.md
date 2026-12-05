# Iron Man 2008 — Türkçe metin yaması

Oyunun tüm arayüz, altyazı, görev, eğitim ve jenerik metinlerini Türkçeye çevirir.
Toplam **2.421 benzersiz metin** (~7.016 geçiş, 22 metin dosyası) çevrildi.

![Yamalı açılış ekranı](docs/ekran.png)

## Nasıl çalışıyor

Oyun metinleri `ironman/<dünya>/en/<dünya>.win` dosyalarında UTF-16LE olarak
saklanır. Motor, `engine.ini` içindeki `DefaultLanguage` için **yalnızca EN/DE/FR/ES/IT/DU**
kodlarını tanıyor; `TR` denendiğinde "file not found" hatası veriyor. Bu yüzden yama
İngilizce dosyaların üzerine yazıyor ve orijinalleri `*.win.orig` olarak yanında saklıyor.

Yama dosya boyutunu **hiç değiştirmez**: metni mevcut `0xEF` dolgu alanına yazıp
ilgili iki uzunluk alanını günceller. Böylece motorun beklediği tüm offset'ler
geçerli kalır. Çeviriler kullanılabilir alanı aşmayacak şekilde kısaltılmıştır.

## Yazı tipi sınırı (çökme nedeni)

Oyunun bitmap fontu yalnızca ASCII + Latin-1 karakterleri içeriyor. Türkçeye özel
**ı, İ, ş, Ş, ğ, Ğ** harfleri fontta yok:

- `ş`, `ğ`, `İ` yazıldığında motor glif tablosunun dışına okuyup
  *"Unhandled page fault"* ile çöküyordu,
- `Ş`, `Ğ`, `ı` ise yanlış glifle (kutu veya iki nokta) çiziliyordu.

Bu yüzden `winfmt.sanitize()` her çeviriyi yazarken bu altı harfi güvenli
karşılıklarına katlar: `ı→i, İ→I, ş→s, Ş→S, ğ→g, Ğ→G`. `ç/Ç, ö/Ö, ü/Ü` fontta
olduğu için olduğu gibi kalır. Metin artık "kayit", "isigi" gibi görünür ama
oyun çökmez.

## Gereksinimler

- Oyunun kurulu bir kopyası (2008 PC sürümü). Depoda oyun dosyaları **yoktur**.
- Python 3.8+ ve bash. Windows'ta Git Bash, Linux/macOS'ta normal terminal; oyun
  Wine/Proton üzerinde de çalışır (test edildi).

## Kurulum

```bash
cd "TR_Patch"
chmod +x install.sh uninstall.sh
./install.sh            # tam yama (varsayılan)
./install.sh --safe     # İngilizceden uzun çevirileri atla
./install.sh --smoke    # sadece gamemenu + lvloader + mn_main
```

Sonra oyunu normal şekilde açın (GameLauncher ya da `IronMan.exe -w "<oyun klasörü>" ...`).
İngilizce dil seçili kalır; ekrana gelen metin Türkçedir.

Geri alma (birebir orijinal dosyalar):

```bash
./uninstall.sh          # tüm *.win.orig yedeklerini geri yükler
```

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `winfmt.py` | `.win` kayıt yapısını okuyan/yazan kütüphane + fonta uygun harf katlama |
| `extract.py` | Orijinal İngilizce metinleri `strings.json` içine çıkarır (`--originals`) |
| `make_worklist.py` | Çeviri için numaralı çalışma listesi üretir |
| `tr_chunk_*.json` | Bölüm bazlı çeviriler (ID → Türkçe) |
| `overrides.json` | Menü terimleri için elle düzeltmeler |
| `merge.py` | Çevirileri birleştirip `translations.json` üretir ve doğrular |
| `apply.py` | Çeviriyi `en/` dosyalarına yazar (`--target en --backup`) |
| `setup_ini.py` | (Deneysel) `engine.ini` üzerinden TR dil kodunu açar/kapatır |
| `install.sh` / `uninstall.sh` | Tek komutla kurulum / geri alma |
| `docs/ekran.png` | README için ekran görüntüsü |

## Kapsam dışı

- Türkçe seslendirme yok; `.str`/`.sbk` ses bankaları İngilizce kalıyor.
- Sinematik videolar (`.bik`) İngilizce sesli (Türkçe ses track'ı yok).
- Jenerikteki kişi adları orijinal, unvanlar Türkçe.
- Oyun motoru TR dil kodunu tanımadığı için dil menüsünde "İngilizce" görünür.
- Fontta olmayan ı/İ/ş/Ş/ğ/Ğ harfleri s/g/i/I olarak yazılır (yukarıya bakın).

## Yasal not

Bu bir hayran çeviri yamasıdır; oyun dosyası içermez ve oyunu dağıtmaz.
Kullanmak için oyunun lisanslı bir kopyası gerekir. Iron Man ve ilgili markalar
sahiplerine aittir.
