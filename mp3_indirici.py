import yt_dlp
import os

def mp3_indir():
    print("="*40)
    print("   SIFIR ATIK - MP3 DÖNÜŞTÜRÜCÜ")
    print("="*40)
    
    url = input("\nİndirmek istediğiniz YouTube linkini yapıştırın: ")

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    hedef_klasor = os.path.join(BASE_DIR, "muzikler")
    
    if not os.path.exists(hedef_klasor):
        os.makedirs(hedef_klasor)

    ayarlar = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192', 
        }],
        'outtmpl': os.path.join(hedef_klasor, '%(title)s.%(ext)s'),
        'quiet': False
    }

    try:
        print("\nİndiriliyor ve Dönüştürülüyor... Bu biraz zaman alabilir, lütfen bekle...")
        with yt_dlp.YoutubeDL(ayarlar) as ydl:
            ydl.download([url])
        print(f"\n[BAŞARILI] Şarkı '{hedef_klasor}' klasörüne MP3 olarak kaydedildi!")
        print("Artık şarkının adını kodunda (örneğin: level2) kullanarak oyuna ekleyebilirsin.")
    except Exception as e:
        print(f"\n[HATA] Bir sorun oluştu: {e}")
        print("Not: Bilgisayarını yeniden başlatman gerekebilir (FFmpeg'in algılanması için).")

if __name__ == "__main__":
    mp3_indir()