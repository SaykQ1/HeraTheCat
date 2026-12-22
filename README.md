# HeraTheCat

![Hera](HeraPixel.webp)

Gümüş sırtlı, beyaz patili piksel masaüstü kedisi. Windows ve macOS için PySide6 ile hazırlandı.

- Bir kez tıkla ve Hera'yı sev.
- Sol tuşu basılı tutarak ensesinden kaldır. Sakin bırakırsan aşağı iner, hızlı sürükleyip bırakırsan hızına göre sekerek dört pati üzerine düşer.
- Sağ tık menüsünde Mama ver ile karnını doyur. Yumakla oyna ile dört vuruşluk kovalamacayı başlat. İmleci yakala ile 20 saniye boyunca fareyi takip eder ve zıplar.
- Uyut ile 30 saniyelik uykuya geçer. Uyandır ve yürü ile tekrar harekete geçer. Boyut ve otomatik dolaşım tercihleri saklanır.

## Çalıştırma

Python 3.12 ile proje klasöründe çalıştır. Mac üzerinde Terminal ile bash Mac.command kullanabilirsin. Mac paketi Apple noter onayından geçmedi ve macOS üzerinde test edilmedi.

```sh
python -m pip install PySide6-Essentials==6.8.3 pyinstaller==6.16.0
python hera.py
python test_pet.py
python -m PyInstaller --windowed --name HeraTheCat hera.py
```

Piksel çizimleri pixel.py içinde oluşturulur. Önceki Blender sürümünün model ve kareleri arşiv olarak korunur. Bu sürüm bunları çalışırken kullanmaz. Önceki uygulama kaynakları c9f5af3 sürümündedir.
