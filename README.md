# HeraTheCat

![Hera](HeraPixel.webp)

Gümüş sırtlı, beyaz patili piksel masaüstü kedisi. Windows ve macOS için PySide6 ile hazırlandı.

Windows'ta Hera yalnızca masaüstü etkinken görünür. Uygulamaya geçince Hera ve yumak gizlenir, oyun duraklar. Masaüstünün boş bir yerine tıkladığında oyun devam eder.

- Bir kez tıkla ve Hera'yı sev.
- Sol tuşu basılı tutarak ensesinden kaldır. Sakin bırakırsan aşağı iner, hızlı sürükleyip bırakırsan hızına göre sekerek dört pati üzerine düşer.
- Sağ tık menüsünde Mama ver ile karnını doyur. Yumakla oyna ile dört vuruşluk kovalamacayı başlat. İmleci yakala ile 20 saniye boyunca fareyi takip eder ve zıplar.
- Uyut ile 30 saniyelik uykuya geçer. Uyandır ve yürü ile tekrar harekete geçer. Boyut ve otomatik dolaşım tercihleri saklanır.

## Mac kurulumu

1. [HeraTheCat-Mac.zip dosyasını indir](https://github.com/SaykQ1/HeraTheCat/releases/download/v1.0.0/HeraTheCat-Mac.zip) ve İndirilenler klasöründe aç. Özel depoya erişimi olan GitHub hesabınla oturum açmalısın.
2. [Python 3.12 macOS universal2 yükleyicisini](https://www.python.org/downloads/release/python-31210/) kur.
3. Terminal'i aç ve aşağıdaki komutları çalıştır.

```bash
cd ~/Downloads/HeraTheCat-Mac
bash Mac.command
```

Betik internetten bağımlılıkları indirir, uygulamayı Mac üzerinde oluşturur ve açar. Kalıcı kurulum için Finder'da `dist/HeraTheCat.app` dosyasını Uygulamalar klasörüne taşı. Sonraki açılışlarda Terminal gerekmez.

Bu paket macOS üzerinde test edilmedi ve Apple noter onayı yoktur.

## Kaynak koddan çalıştırma

Python 3.12 ile proje klasöründe çalıştır.

```sh
python -m pip install PySide6-Essentials==6.8.3 pyinstaller==6.16.0
python hera.py
python test_pet.py
python -m PyInstaller --windowed --name HeraTheCat hera.py
```

Piksel çizimleri pixel.py içinde oluşturulur. Önceki Blender sürümünün model ve kareleri arşiv olarak korunur. Bu sürüm bunları çalışırken kullanmaz. Önceki uygulama kaynakları c9f5af3 sürümündedir.
