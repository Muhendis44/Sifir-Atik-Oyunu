import os
from rembg import remove
from PIL import Image

GIRIS_KLASORU = 'ham_resimler' 

CIKIS_KLASORU = 'temiz_resimler' 

if not os.path.exists(CIKIS_KLASORU):
    os.makedirs(CIKIS_KLASORU)

print("Yapay zeka motoru çalışıyor, işlem başlıyor...")

for dosya_adi in os.listdir(GIRIS_KLASORU):
    if dosya_adi.lower().endswith(('.png', '.jpg', '.jpeg')):
        giris_yolu = os.path.join(GIRIS_KLASORU, dosya_adi)
        dosya_ismi = os.path.splitext(dosya_adi)[0]
        cikis_yolu = os.path.join(CIKIS_KLASORU, f"{dosya_ismi}.png")
        
        print(f"Temizleniyor: {dosya_adi} -> {dosya_ismi}.png")
        
        try:
            input_image = Image.open(giris_yolu)
            output_image = remove(input_image)
            output_image.save(cikis_yolu, format="PNG")
        except Exception as e:
            print(f"HATA: {dosya_adi} işlenemedi - {e}")

print("Tüm resimler başarıyla şeffaf hale getirildi!")