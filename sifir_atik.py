import pygame
import random
import sys
import os
import json
import ctypes

try:
    ctypes.windll.user32.SetProcessDPIAware()
except AttributeError:
    pass

pygame.init()
pygame.mixer.init()

screen_info = pygame.display.Info()
WIDTH, HEIGHT = screen_info.current_w, screen_info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Sıfır Atık Oyunu")
clock = pygame.time.Clock()

def sanal_klavye_ac():
    try:
        os.system("cmd /c start osk")
    except:
        pass

if getattr(sys, 'frozen', False):
    ASSET_DIR = sys._MEIPASS 
    KAYIT_DIR = os.path.dirname(sys.executable) 
else:
    ASSET_DIR = os.path.dirname(os.path.abspath(__file__))
    KAYIT_DIR = ASSET_DIR

BASE_DIR = ASSET_DIR

myappid = 'mehmetakif.sifiratik.oyun.1' 
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

try:
    ikon_yolu = os.path.join(BASE_DIR, "oyun_ikonu.jpg") 
    pencere_ikonu = pygame.image.load(ikon_yolu)
    pygame.display.set_icon(pencere_ikonu)
except:
    pass

def arkaplan_yukle():
    logo_jpg_yolu = os.path.join(BASE_DIR, "logo.jpg")
    logo_png_yolu = os.path.join(BASE_DIR, "logo.png")
    
    yol = None
    if os.path.exists(logo_jpg_yolu): yol = logo_jpg_yolu
    elif os.path.exists(logo_png_yolu): yol = logo_png_yolu
        
    if yol:
        try:
            bg = pygame.image.load(yol).convert()
            return pygame.transform.smoothscale(bg, (WIDTH, HEIGHT))
        except: pass
            
    bg = pygame.Surface((WIDTH, HEIGHT))
    bg.fill((230, 230, 230))
    return bg

bg_image = arkaplan_yukle()

muzik_sesi = 0.3
varsayilan_muzik = os.path.join(BASE_DIR, "muzik.mp3")

if os.path.exists(varsayilan_muzik):
    try:
        pygame.mixer.music.load(varsayilan_muzik)
        pygame.mixer.music.set_volume(muzik_sesi)
        pygame.mixer.music.play(-1) 
    except:
        pass

def atik_yollarini_tara():
    kategoriler = ["kagit", "cam", "geridonusmeyen", "metal", "plastik"]
    yol_havuzu = {}
    resimler_ana_klasoru = os.path.join(BASE_DIR, "resimler")
    for kat in kategoriler:
        klasor_yolu = os.path.join(resimler_ana_klasoru, kat)
        yol_havuzu[kat] = []
        if os.path.exists(klasor_yolu):
            for dosya in os.listdir(klasor_yolu):
                if dosya.lower().endswith(('.jpg', '.jpeg', '.png')):
                    yol_havuzu[kat].append(os.path.join(klasor_yolu, dosya))
    return yol_havuzu

ATIK_YOLLARI = atik_yollarini_tara()

def resmi_yukle(dosya_yolu, genislik, yukseklik):
    try:
        gorsel = pygame.image.load(dosya_yolu).convert_alpha()
        return pygame.transform.scale(gorsel, (genislik, yukseklik))
    except:
        yedek = pygame.Surface((genislik, yukseklik))
        yedek.fill((255, 105, 180))
        return yedek

SAVE_FILE = os.path.join(KAYIT_DIR, "kayitlar.json")
DEFAULT_SAVES = {"slot1": None, "slot2": None, "slot3": None}

def kayitlari_yukle():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "slot1" in data: return data
        except: pass
    return DEFAULT_SAVES.copy()

def oyunu_kaydet(veriler):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(veriler, f, indent=4)

tum_kayitlar = kayitlari_yukle()
secili_slot = None
oyuncu_verisi = None

def hesapla_hedef_puan(level): 
    return 30 + (level * 15) 

def hesapla_sure(level, ekstra_sure_hakki):
    taban_sure = 60 + ((level - 1) * 5)
    return taban_sure + (ekstra_sure_hakki * 10)

font_buyuk = pygame.font.SysFont("Arial", 48, bold=True)
font_orta = pygame.font.SysFont("Arial", 32, bold=True)
font_kucuk = pygame.font.SysFont("Arial", 20, bold=True)
font_kutu = pygame.font.SysFont("Arial", 16, bold=True)

BIN_COLORS = {"kagit": (0, 70, 180), "plastik": (255, 215, 0), "cam": (40, 180, 70), "metal": (100, 105, 110), "geridonusmeyen": (30, 30, 30)}
BIN_LABELS = {"kagit": "KAĞIT", "plastik": "PLASTİK", "cam": "CAM", "metal": "METAL", "geridonusmeyen": "G.DÖNÜŞMEYEN"}

class Bin:
    def __init__(self, x, y, w, h, category_id):
        self.rect = pygame.Rect(x, y, w, h)
        self.category_id = category_id
        
        self.color = BIN_COLORS.get(category_id, (100, 100, 100))
        self.label = BIN_LABELS.get(category_id, "ATIK")
        
        resim_yolu = os.path.join(BASE_DIR, "resimler", f"kutu_{category_id}.png")
        if os.path.exists(resim_yolu):
            self.image = pygame.image.load(resim_yolu).convert_alpha()
            self.image = pygame.transform.smoothscale(self.image, (w, h))

            self.mask = pygame.mask.from_surface(self.image)
            self.shadow = self.mask.to_surface(setcolor=(0, 0, 0, 50), unsetcolor=(0, 0, 0, 0))
        else:
            self.image = None

    def draw(self, surface):
        if self.image:
            surface.blit(self.shadow, (self.rect.x + 5, self.rect.y + 8))
            surface.blit(self.image, (self.rect.x, self.rect.y))
        else:
            pygame.draw.rect(surface, self.color, self.rect, border_radius=10)
            pygame.draw.rect(surface, (0, 0, 0), self.rect, 2, border_radius=10)
            text = font_kutu.render(self.label, True, (255, 255, 255) if self.category_id != "plastik" else (0,0,0))
            surface.blit(text, text.get_rect(center=(self.rect.centerx, self.rect.y + 40)))

class Waste:
    def __init__(self, hiz_carpani):
        dolu_kategoriler = [k for k, v in ATIK_YOLLARI.items() if len(v) > 0]
        self.category_id = random.choice(dolu_kategoriler) if dolu_kategoriler else "cam"
        secilen_yol = random.choice(ATIK_YOLLARI[self.category_id]) if dolu_kategoriler else "hata"
        
        self.w, self.h = 240, 240
        self.rect = pygame.Rect(random.randint(50, WIDTH - 200), 0, self.w, self.h)
        
        taban_hiz = random.uniform(0.4, 0.7) * hiz_carpani
        
        market_indirimi = oyuncu_verisi["yavaslatici"] * 0.2 if oyuncu_verisi else 0
        self.speed = max(0.3, taban_hiz - market_indirimi)
        self.is_dragging = False
        self.image = resmi_yukle(secilen_yol, self.w, self.h)

        self.mask = pygame.mask.from_surface(self.image)
        self.shadow = self.mask.to_surface(setcolor=(0, 0, 0, 80), unsetcolor=(0, 0, 0, 0))

    def draw(self, surface):
        surface.blit(self.shadow, (self.rect.x + 8, self.rect.y + 12))
        surface.blit(self.image, (self.rect.x, self.rect.y))

class Buton:
    def __init__(self, x, y, w, h, text, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (0,0,0), self.rect, 2, border_radius=8)
        text_surf = font_orta.render(self.text, True, (255, 255, 255))
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

bins = []
bin_w, bin_h = 260, 280
kategori_sirasi = ["kagit", "plastik", "cam", "metal", "geridonusmeyen"]
margin = (WIDTH - (len(kategori_sirasi) * bin_w)) // (len(kategori_sirasi) + 1)
current_x = margin
for cat_id in kategori_sirasi:
    bins.append(Bin(current_x, HEIGHT - bin_h - 40, bin_w, bin_h, cat_id))
    current_x += bin_w + margin

slot_rects = [
    pygame.Rect(WIDTH//2 - 250, 250, 500, 80),
    pygame.Rect(WIDTH//2 - 250, 350, 500, 80),
    pygame.Rect(WIDTH//2 - 250, 450, 500, 80)
]
sil_rects = [
    pygame.Rect(WIDTH//2 + 270, 250, 60, 80),
    pygame.Rect(WIDTH//2 + 270, 350, 60, 80),
    pygame.Rect(WIDTH//2 + 270, 450, 60, 80)
]

btn_oyuna_basla = Buton(WIDTH//2 - 150, HEIGHT//2 - 60, 300, 70, "Oyuna Devam Et", (40, 150, 200))
btn_markete_git = Buton(WIDTH//2 - 150, HEIGHT//2 + 30, 300, 70, "Market", (200, 150, 40))
btn_kullanici_degis = Buton(WIDTH//2 - 150, HEIGHT//2 + 120, 300, 70, "Kullanıcı Değiştir", (100, 100, 150))
btn_cikis_ana_menu = Buton(WIDTH//2 - 150, HEIGHT//2 + 210, 300, 70, "Oyundan Çık", (200, 50, 50))

btn_cikis_oyun = Buton(WIDTH//2 - 150, HEIGHT - 100, 300, 70, "Oyundan Çık", (200, 50, 50))
btn_ana_menu_don = Buton(WIDTH//2 - 150, HEIGHT - 150, 300, 70, "Ana Menü", (100, 100, 100))
btn_bolume_basla = Buton(WIDTH//2 - 150, HEIGHT//2 + 80, 300, 70, "Bölüme Başla", (40, 200, 40))

btn_sure = Buton(WIDTH//2 - 250, HEIGHT//2, 220, 60, "+10 Sn (50₺)", (40, 150, 40))
btn_yavas = Buton(WIDTH//2 + 30, HEIGHT//2, 220, 60, "Yavaşlat (75₺)", (150, 40, 40))

btn_devam = Buton(WIDTH//2 - 150, HEIGHT//2 - 100, 300, 60, "Oyuna Devam Et", (40, 150, 40))
btn_ses_menu = Buton(WIDTH//2 - 150, HEIGHT//2 - 20, 300, 60, "Ses Ayarları", (100, 100, 150))
btn_pause_menu = Buton(WIDTH//2 - 150, HEIGHT//2 + 60, 300, 60, "Ana Menüye Dön", (200, 50, 50))

btn_ses_geri = Buton(WIDTH//2 - 150, HEIGHT//2 + 100, 300, 60, "Geri Dön", (100, 100, 100))
slider_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2, 300, 20)
slider_knob_radius = 15

btn_onay_evet = Buton(WIDTH//2 - 160, HEIGHT//2 + 50, 150, 60, "Evet", (200, 50, 50))
btn_onay_hayir = Buton(WIDTH//2 + 10, HEIGHT//2 + 50, 150, 60, "Hayır", (100, 100, 100))
btn_ekran_duraklat = Buton(WIDTH - 160, 75, 140, 45, "Menü", (200, 100, 50))
btn_isim_iptal = Buton(WIDTH//2 - 160, HEIGHT//2 + 100, 150, 60, "İptal", (150, 50, 50))
btn_isim_onayla = Buton(WIDTH//2 + 10, HEIGHT//2 + 100, 150, 60, "Onayla", (40, 150, 40))
btn_klavye = Buton(WIDTH//2 + 220, HEIGHT//2, 140, 60, "Klavye", (100, 100, 150))

durum = "SLOT_SECIM"
giris_metni = ""
wastes = []
puan = 0
kalan_sure = 0
hedef_puan = 0
spawn_timer = 0
offset_x, offset_y = 0, 0
bitis_mesaji = ""
bitis_renk = (0,0,0)

ses_ayari_acik = False
is_dragging_slider = False
silinecek_slot = None
cikis_onceki_durum = "" 

running = True
while running:
    screen.blit(bg_image, (0, 0))
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if durum == "SLOT_SECIM": 
                    cikis_onceki_durum = durum
                    durum = "ONAY_CIKIS"
                elif durum == "ANA_MENU": durum = "SLOT_SECIM"
                elif durum in ["MARKET", "LEVEL_BILGI", "BITIS"]: durum = "ANA_MENU"
                elif durum == "OYUN": 
                    durum = "DURAKLADI"
                    ses_ayari_acik = False
                elif durum == "DURAKLADI": 
                    if ses_ayari_acik: ses_ayari_acik = False
                    else: durum = "OYUN"
                elif durum == "ISIM_GIRME": durum = "SLOT_SECIM"
                elif durum in ["ONAY_SIL", "ONAY_CIKIS"]: 
                    if durum == "ONAY_SIL": durum = "SLOT_SECIM"
                    else: durum = cikis_onceki_durum
                
            elif durum == "ISIM_GIRME":
                if event.key == pygame.K_RETURN and len(giris_metni) > 0:
                    oyuncu_verisi = {"isim": giris_metni, "level": 1, "lira": 0, "ekstra_sure": 0, "yavaslatici": 0}
                    tum_kayitlar[secili_slot] = oyuncu_verisi
                    oyunu_kaydet(tum_kayitlar)
                    durum = "ANA_MENU"
                elif event.key == pygame.K_BACKSPACE:
                    giris_metni = giris_metni[:-1]
                else:
                    if len(giris_metni) < 12 and event.unicode.isalnum():
                        giris_metni += event.unicode
                        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if durum == "ONAY_SIL":
                    if btn_onay_evet.is_clicked(event.pos):
                        tum_kayitlar[silinecek_slot] = None
                        oyunu_kaydet(tum_kayitlar)
                        durum = "SLOT_SECIM"
                    elif btn_onay_hayir.is_clicked(event.pos):
                        durum = "SLOT_SECIM"
                        
                elif durum == "ONAY_CIKIS":
                    if btn_onay_evet.is_clicked(event.pos):
                        running = False
                    elif btn_onay_hayir.is_clicked(event.pos):
                        durum = cikis_onceki_durum

                elif durum == "SLOT_SECIM":
                    for i, rect in enumerate(slot_rects):
                        slot_key = f"slot{i+1}"
                        if rect.collidepoint(event.pos):
                            if tum_kayitlar[slot_key] is None:
                                secili_slot = slot_key
                                giris_metni = ""
                                durum = "ISIM_GIRME"
                            else:
                                secili_slot = slot_key
                                oyuncu_verisi = tum_kayitlar[slot_key]
                                durum = "ANA_MENU"
                    for i, s_rect in enumerate(sil_rects):
                        slot_key = f"slot{i+1}"
                        if s_rect.collidepoint(event.pos) and tum_kayitlar[slot_key] is not None:
                            silinecek_slot = slot_key
                            durum = "ONAY_SIL"
                            
                    if btn_cikis_oyun.is_clicked(event.pos):
                        cikis_onceki_durum = durum
                        durum = "ONAY_CIKIS"

                elif durum == "ISIM_GIRME":
                    if btn_isim_iptal.is_clicked(event.pos):
                        durum = "SLOT_SECIM"
                    elif btn_klavye.is_clicked(event.pos):
                        sanal_klavye_ac() 
                    elif btn_isim_onayla.is_clicked(event.pos):
                        if len(giris_metni) > 0: 
                            oyuncu_verisi = {"isim": giris_metni, "level": 1, "lira": 0, "ekstra_sure": 0, "yavaslatici": 0}
                            tum_kayitlar[secili_slot] = oyuncu_verisi
                            oyunu_kaydet(tum_kayitlar)
                            durum = "ANA_MENU"

                elif durum == "DURAKLADI":
                    if not ses_ayari_acik:
                        if btn_devam.is_clicked(event.pos): durum = "OYUN"
                        elif btn_ses_menu.is_clicked(event.pos): ses_ayari_acik = True
                        elif btn_pause_menu.is_clicked(event.pos): durum = "ANA_MENU"
                    else:
                        if btn_ses_geri.is_clicked(event.pos): ses_ayari_acik = False
                        knob_x = slider_rect.x + int(muzik_sesi * slider_rect.width)
                        knob_rect = pygame.Rect(knob_x - slider_knob_radius, slider_rect.centery - slider_knob_radius, slider_knob_radius*2, slider_knob_radius*2)
                        if slider_rect.collidepoint(event.pos) or knob_rect.collidepoint(event.pos):
                            is_dragging_slider = True
                        
                elif durum == "LEVEL_BILGI":
                    if btn_bolume_basla.is_clicked(event.pos):
                        durum = "OYUN"
                        puan = 0
                        wastes.clear()
                        lvl = oyuncu_verisi["level"]
                        hedef_puan = hesapla_hedef_puan(lvl)
                        kalan_sure = hesapla_sure(lvl, oyuncu_verisi["ekstra_sure"])
                        spawn_timer = 500

                elif durum == "OYUN":
                    if btn_ekran_duraklat.is_clicked(event.pos):
                        durum = "DURAKLADI"
                        ses_ayari_acik = False
                    else:
                        for w in reversed(wastes):
                            if w.rect.collidepoint(event.pos):
                                w.is_dragging = True
                                offset_x = w.rect.x - event.pos[0]
                                offset_y = w.rect.y - event.pos[1]
                                wastes.remove(w)
                                wastes.append(w)
                                break 
                            
                elif durum == "ANA_MENU":
                    if btn_oyuna_basla.is_clicked(event.pos): durum = "LEVEL_BILGI"
                    elif btn_markete_git.is_clicked(event.pos): durum = "MARKET"
                    elif btn_kullanici_degis.is_clicked(event.pos): durum = "SLOT_SECIM"
                    elif btn_cikis_ana_menu.is_clicked(event.pos): 
                        cikis_onceki_durum = durum
                        durum = "ONAY_CIKIS"

                elif durum == "MARKET":
                    if btn_ana_menu_don.is_clicked(event.pos): 
                        durum = "ANA_MENU"
                    elif btn_sure.is_clicked(event.pos):
                        if oyuncu_verisi["lira"] >= 50:
                            oyuncu_verisi["lira"] -= 50; oyuncu_verisi["ekstra_sure"] += 1
                            oyunu_kaydet(tum_kayitlar)
                    elif btn_yavas.is_clicked(event.pos):
                        if oyuncu_verisi["lira"] >= 75:
                            oyuncu_verisi["lira"] -= 75; oyuncu_verisi["yavaslatici"] += 1
                            oyunu_kaydet(tum_kayitlar)

                elif durum == "BITIS":
                    if btn_ana_menu_don.is_clicked(event.pos): 
                        durum = "ANA_MENU"
                        

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                is_dragging_slider = False
                if durum == "OYUN":
                    for w in wastes:
                        if w.is_dragging:
                            w.is_dragging = False
                            for b in bins:
                                if w.rect.colliderect(b.rect):
                                    if w.category_id == b.category_id:
                                        puan += 15 
                                        oyuncu_verisi["lira"] += 15
                                    else: 
                                        puan -= 5 
                                    wastes.remove(w) 
                                    break

        elif event.type == pygame.MOUSEMOTION:
            if durum == "OYUN":
                for w in wastes:
                    if w.is_dragging:
                        w.rect.x = event.pos[0] + offset_x
                        w.rect.y = event.pos[1] + offset_y
            elif durum == "DURAKLADI" and ses_ayari_acik and is_dragging_slider:
                yeni_ses = (event.pos[0] - slider_rect.x) / slider_rect.width
                muzik_sesi = max(0.0, min(1.0, yeni_ses)) 
                pygame.mixer.music.set_volume(muzik_sesi)


    
    if durum not in ["OYUN", "DURAKLADI"]:
        golge = pygame.Surface((WIDTH, HEIGHT))
        golge.set_alpha(150)
        golge.fill((0, 0, 0))
        screen.blit(golge, (0, 0))
    
    if durum in ["SLOT_SECIM", "ONAY_SIL"] or (durum == "ONAY_CIKIS" and cikis_onceki_durum == "SLOT_SECIM"):
        yazi = font_buyuk.render("KAYIT SEÇİMİ", True, (255,255,255))
        screen.blit(yazi, yazi.get_rect(center=(WIDTH//2, 150)))
        
        for i, rect in enumerate(slot_rects):
            slot_key = f"slot{i+1}"
            veri = tum_kayitlar[slot_key]
            
            pygame.draw.rect(screen, (240, 240, 240) if veri else (150, 150, 150), rect, border_radius=10)
            pygame.draw.rect(screen, (0,0,0), rect, 3, border_radius=10)
            
            if veri:
                slot_metin = font_orta.render(f"{veri['isim']} - Seviye {veri['level']}", True, (0,0,0))
                lira_metin = font_kucuk.render(f"Bakiye: {veri['lira']} ₺", True, (50,150,50))
                screen.blit(slot_metin, (rect.x + 20, rect.y + 10))
                screen.blit(lira_metin, (rect.x + 20, rect.y + 50))
                
                s_rect = sil_rects[i]
                pygame.draw.rect(screen, (200, 50, 50), s_rect, border_radius=10)
                pygame.draw.rect(screen, (0,0,0), s_rect, 2, border_radius=10)
                x_yazi = font_orta.render("X", True, (255,255,255))
                screen.blit(x_yazi, x_yazi.get_rect(center=s_rect.center))
            else:
                slot_metin = font_orta.render("Boş Kayıt - Yeni Başla", True, (80,80,80))
                screen.blit(slot_metin, slot_metin.get_rect(center=rect.center))
        
        btn_cikis_oyun.draw(screen)

    elif durum == "ANA_MENU" or (durum == "ONAY_CIKIS" and cikis_onceki_durum == "ANA_MENU"):
        yazi_hosgeldin = font_buyuk.render(f"Hoş Geldin, {oyuncu_verisi['isim']}!", True, (255, 255, 255))
        yazi_bilgi = font_orta.render(f"Seviye: {oyuncu_verisi['level']}   |   Cüzdan: {oyuncu_verisi['lira']} ₺", True, (200, 200, 200))
        screen.blit(yazi_hosgeldin, yazi_hosgeldin.get_rect(center=(WIDTH//2, HEIGHT//2 - 160)))
        screen.blit(yazi_bilgi, yazi_bilgi.get_rect(center=(WIDTH//2, HEIGHT//2 - 110)))
        btn_oyuna_basla.draw(screen)
        btn_markete_git.draw(screen)
        btn_kullanici_degis.draw(screen)
        btn_cikis_ana_menu.draw(screen)

    if durum in ["ONAY_SIL", "ONAY_CIKIS"]:
        onay_golge = pygame.Surface((WIDTH, HEIGHT))
        onay_golge.set_alpha(200) 
        onay_golge.fill((0, 0, 0))
        screen.blit(onay_golge, (0, 0))
        
        mesaj = "Bu kaydı kalıcı olarak silmek istediğinize emin misiniz?" if durum == "ONAY_SIL" else "Oyundan çıkmak istediğinize emin misiniz?"
        onay_yazi = font_orta.render(mesaj, True, (255,255,255))
        screen.blit(onay_yazi, onay_yazi.get_rect(center=(WIDTH//2, HEIGHT//2 - 50)))
        
        btn_onay_evet.draw(screen)
        btn_onay_hayir.draw(screen)

    elif durum == "ISIM_GIRME":
        yazi1 = font_buyuk.render("YENİ KARİYER", True, (255,255,255))
        yazi2 = font_orta.render("İsminizi Girin ve ENTER'a Basın (İptal için ESC):", True, (200,200,200))
        kutu_rect = pygame.Rect(WIDTH//2 - 200, HEIGHT//2, 400, 60)
        pygame.draw.rect(screen, (255,255,255), kutu_rect, border_radius=5)
        pygame.draw.rect(screen, (0,0,0), kutu_rect, 3, border_radius=5)
        girdi_yuzey = font_orta.render(giris_metni, True, (0,0,0))
        screen.blit(yazi1, yazi1.get_rect(center=(WIDTH//2, HEIGHT//2 - 150)))
        screen.blit(yazi2, yazi2.get_rect(center=(WIDTH//2, HEIGHT//2 - 50)))
        screen.blit(girdi_yuzey, (kutu_rect.x + 10, kutu_rect.y + 10))
        if (pygame.time.get_ticks() // 500) % 2 == 0: 
            metin_genisligi = font_orta.size(giris_metni)[0] 
            imlec_x = kutu_rect.x + 10 + metin_genisligi + 2 
            imlec_y = kutu_rect.y + 12
            pygame.draw.line(screen, (0, 0, 0), (imlec_x, imlec_y), (imlec_x, imlec_y + 35), 2)
        btn_isim_iptal.draw(screen)
        btn_isim_onayla.draw(screen)
        btn_klavye.draw(screen)

    elif durum == "MARKET":
        yazi1 = font_buyuk.render("MARKET", True, (255,215,0))
        yazi2 = font_orta.render(f"Mevcut Bakiye: {oyuncu_verisi['lira']} ₺", True, (255,255,255))
        screen.blit(yazi1, yazi1.get_rect(center=(WIDTH//2, 100)))
        screen.blit(yazi2, yazi2.get_rect(center=(WIDTH//2, 180)))
        
        yazi3 = font_kucuk.render("* Market eşyaları sadece bir sonraki oynanış (1 Bölüm) için geçerlidir.", True, (200,200,200))
        screen.blit(yazi3, yazi3.get_rect(center=(WIDTH//2, HEIGHT//2 + 100)))
        
        btn_sure.draw(screen)
        btn_yavas.draw(screen)
        btn_ana_menu_don.draw(screen)

    elif durum == "LEVEL_BILGI":
        lvl = oyuncu_verisi["level"]
        yazi1 = font_buyuk.render(f"SEVİYE {lvl}", True, (100,200,255))
        yazi2 = font_orta.render(f"Hedef Puan: {hesapla_hedef_puan(lvl)}  |  Süre: {hesapla_sure(lvl, oyuncu_verisi['ekstra_sure'])} Sn", True, (255,255,255))
        screen.blit(yazi1, yazi1.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))
        screen.blit(yazi2, yazi2.get_rect(center=(WIDTH//2, HEIGHT//2)))
        btn_bolume_basla.draw(screen)

    elif durum in ["OYUN", "DURAKLADI"]:
        if durum == "OYUN":
            kalan_sure -= 1/60
            if kalan_sure <= 0:
                if puan >= hedef_puan:
                    oyuncu_verisi["level"] = min(10, oyuncu_verisi["level"] + 1)
                    bitis_mesaji = "HARİKA! Sonraki Seviyeye Geçtin."
                    bitis_renk = (40, 255, 40)
                    if oyuncu_verisi["level"] == 10 and puan >= hedef_puan:
                        bitis_mesaji = "TEBRİKLER! OYUNU BAŞARIYLA BİTİRDİNİZ!"
                else:
                    bitis_mesaji = "SÜRE BİTTİ - TEKRAR DENE!"
                    bitis_renk = (255, 120, 120)
                
                oyuncu_verisi["ekstra_sure"] = 0
                oyuncu_verisi["yavaslatici"] = 0
                oyunu_kaydet(tum_kayitlar)
                durum = "BITIS"

            lvl = oyuncu_verisi["level"]
            spawn_timer += 1
            
            hedef_spawn = max(90, 210 - (lvl * 5)) 
            
            if spawn_timer > hedef_spawn: 
                hiz_carpani = 1.0 + (lvl * 0.01) 
                wastes.append(Waste(hiz_carpani))
                spawn_timer = 0

            for w in wastes[:]:
                if not w.is_dragging: w.rect.y += w.speed 
                if w.rect.y > HEIGHT: wastes.remove(w); puan -= 2 

        for w in wastes:
            if w.rect.y > 40: 
                w.draw(screen)
        for b in bins: b.draw(screen)

        ust_bar = pygame.Surface((WIDTH, 60))
        ust_bar.set_alpha(180) 
        ust_bar.fill((35, 35, 40))
        screen.blit(ust_bar, (0, 0))
        pygame.draw.line(screen, (100, 100, 100), (0, 60), (WIDTH, 60), 2)
        
        t_puan = font_orta.render(f"PUAN: {puan} / {hedef_puan}", True, (255,255,255) if puan < hedef_puan else (100,255,100))
        t_sure = font_orta.render(f"SÜRE: {int(kalan_sure)}", True, (255,255,255) if kalan_sure > 10 else (255,100,100))
        t_lira = font_orta.render(f"CÜZDAN: {oyuncu_verisi['lira']} ₺", True, (255,215,0))
        
        screen.blit(t_puan, (30, 10)) 
        screen.blit(t_sure, (WIDTH//2 - t_sure.get_width()//2, 10)) 
        screen.blit(t_lira, (WIDTH - t_lira.get_width() - 30, 10))
        btn_ekran_duraklat.draw(screen)

        if durum == "DURAKLADI":
            karartma = pygame.Surface((WIDTH, HEIGHT))
            karartma.set_alpha(180)
            karartma.fill((0, 0, 0))
            screen.blit(karartma, (0, 0))
            
            if not ses_ayari_acik:
                p_yazi = font_buyuk.render("OYUN DURAKLATILDI", True, (255,255,255))
                screen.blit(p_yazi, p_yazi.get_rect(center=(WIDTH//2, HEIGHT//2 - 200)))
                
                btn_devam.draw(screen)
                btn_ses_menu.draw(screen)
                btn_pause_menu.draw(screen)
            else:
                ses_baslik = font_buyuk.render("SES AYARLARI", True, (255,255,255))
                screen.blit(ses_baslik, ses_baslik.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))
                
                pygame.draw.rect(screen, (100, 100, 100), slider_rect, border_radius=10)
                
                dolu_genislik = int(muzik_sesi * slider_rect.width)
                if dolu_genislik > 0:
                    dolu_rect = pygame.Rect(slider_rect.x, slider_rect.y, dolu_genislik, slider_rect.height)
                    pygame.draw.rect(screen, (40, 150, 200), dolu_rect, border_radius=10)
                
                knob_x = slider_rect.x + dolu_genislik
                pygame.draw.circle(screen, (255, 255, 255), (knob_x, slider_rect.centery), slider_knob_radius)
                pygame.draw.circle(screen, (0, 0, 0), (knob_x, slider_rect.centery), slider_knob_radius, 2)
                
                ses_yuzde_metni = font_orta.render(f"%{int(muzik_sesi * 100)}", True, (255, 255, 255))
                screen.blit(ses_yuzde_metni, ses_yuzde_metni.get_rect(center=(WIDTH//2, slider_rect.y + 50)))
                
                btn_ses_geri.draw(screen)

    elif durum == "BITIS":
        yazi1 = font_buyuk.render(bitis_mesaji, True, bitis_renk)
        yazi2 = font_orta.render(f"Toplanan Puan: {puan} (Hedef: {hedef_puan})", True, (255,255,255))
        screen.blit(yazi1, yazi1.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))
        screen.blit(yazi2, yazi2.get_rect(center=(WIDTH//2, HEIGHT//2)))
        btn_ana_menu_don.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()