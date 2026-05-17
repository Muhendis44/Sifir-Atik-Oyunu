from PIL import Image

resim = Image.open("oyun_ikonu.jpg") 

resim.save("oyun_ikonu.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

print("Bulanıklık sorunu çözüldü! Yüksek çözünürlüklü .ico dosyası hazır.")