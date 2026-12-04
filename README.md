# Iron Man 2008 — Türkçe metin yaması

Oyunun tüm arayüz, altyazı, görev, eğitim ve jenerik metinlerini Türkçeye çevirir.
Toplam **2.421 benzersiz metin** (~7.000 geçiş) çevrildi.

## Nasıl çalışıyor

Oyun metinleri `ironman/<dünya>/en/<dünya>.win` dosyalarında UTF-16LE olarak
saklanır. Motor, `engine.ini` içindeki `DefaultLanguage` için **yalnızca EN/DE/FR/ES/IT/DU**
kodlarını tanıyor; `TR` denendiğinde "file not found" hatası veriyor. Bu yüzden yama
İngilizce dosyaların üzerine yazıyor ve orijinalleri `*.win.orig` olarak yanında saklıyor.

Yama dosya boyutunu **hiç değiştirmez**: metni mevcut `0xEF` dolgu alanına yazıp
ilgili iki uzunluk alanını güncelleler. Böylece motorun beklediği tüm offset'ler
geçerli kalır. Çeviriler kullanılabilir alanı aşmayacak şekilde kısaltılmıştır.

## Kurulum

```bash
cd "TR_Patch"
chmod +x install.sh uninstall.sh
./install.sh            # 191 dünyanın tamamı
./install.sh --smoke    # sadece gamemenu + lvloader + mn_main
```

Sonra oyunu normal şekilde açın (GameLauncher ya da `IronMan.exe -w "<oyun klasörü>" ...`).
İngilizce dil seçili kalır; ekrana gelen metin Türkçedir.

Geri alma:

```bash
./uninstall.sh          # tüm *.win.orig yedeklerini geri yükler
```

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `winfmt.py` | `.win` kayıt yapısını okuyan/yazan kütüphane |
| `extract.py` | Orijinal İngilizce metinleri `strings.json` içine çıkarır (`--originals`) |
| `make_worklist.py` | Çeviri için numaralı çalışma listesi üretir |
| `tr_chunk_*.json` | Bölüm bazlı çeviriler (ID → Türkçe) |
| `overrides.json` | Menü terimleri için elle düzeltmeler |
| `merge.py` | Çevirileri birleştirip `translations.json` üretir ve doğrular |
| `apply.py` | Çeviriyi `en/` dosyalarına yazar (`--target en --backup`) |
| `setup_ini.py` | (Deneysel) `engine.ini` üzerinden TR dil kodunu açar/kapatır |
| `install.sh` / `uninstall.sh` | Tek komutla kurulum / geri alma |

## Kapsam dışı

- Türkçe seslendirme yok; `.str`/`.sbk` ses bankaları İngilizce kalıyor.
- Sinematik videolar (`.bik`) İngilizce sesli (Türkçe ses track'ı yok).
- Jenerikteki kişi adları orijinal, unvanlar Türkçe.
- Oyun motoru TR dil kodunu tanımadığı için dil menüsünde "İngilizce" görünür.
