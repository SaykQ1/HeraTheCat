# HeraTheCat

![Hera](frames/0001.png) ![Profil](frames/0022.png)

Windows ve macOS için şeffaf, her zaman üstte duran masaüstü kedisi. Sürükleyerek taşı, tıklayarak başını eğmesini sağla. Tekerlekle modeli 10° adımlarla döndür. Sağ tık menüsünden boyutu, otomatik hareketi veya çıkışı seç.

## Çalıştırma

Python 3.12 ile proje dizininde aşağıdaki komutları çalıştır. macOS üzerinde gerekirse python yerine python3 kullan.

```sh
python -m pip install PySide6-Essentials==6.8.3 pyinstaller==6.16.0
python hera.py
python -m PyInstaller --windowed --name HeraTheCat --add-data "frames:frames" hera.py
```

Çıktı dist altındadır. Mac üzerinde Python 3.12 kuruluysa Terminal üzerinden proje dizininde bash Mac.command komutuyla paket oluşturup açabilirsin. Apple noter onayı yoktur.

## Model

HeraTheCat.blend dosyasını Blender 4.5'te aç. Kamera görünümü için sayısal tuş takımından 0, dokular ve tüyler için Rendered görünümünü seç. Baş hareketi 1–13. karelerdedir. Modeli ve uygulama karelerini yeniden üretmek için Python 3.11 ortamında bpy==4.5.3 ve numpy<2 kurup `python model.py` çalıştır. Ardından python walk.py ile HeraWalk.blend ve yürüyüş karelerini oluştur. Bu işlemler mevcut model ve karelerin üzerine yazar.

Model dört fotoğrafa dayalı bir yorumdur. Ön yüz için fotoğraflardan üretilen hera.png dokusu, yan ve arka yüzeylerde prosedürel renkler kullanıldı. Gözler ve bıyıklar ayrı geometrilerdir. Doku sayfasındaki diğer pozlar uygulamada kullanılmaz. Uygulama Cycles ile önceden hesaplanan 48 oturma ve 24 yürüyüş karesini kullanır.


HeraWalk.blend içinde 1–24. kareleri oynat. Döngü saniyede 24 kare hızında yerinde yürür. Uygulama adım uzunluğuna göre masaüstü konumunu değiştirir. Sağ tık menüsünden yürüyüşü durdurabilir, 38, 56 veya 85 piksel yükseklik seçebilirsin.
