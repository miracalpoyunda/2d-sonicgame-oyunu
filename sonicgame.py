import pygame
import sys
import math

# --- 1. Başlangıç Ayarları ---
pygame.init()
pygame.font.init()
GENISLIK, YUKSEKLIK = 800, 600
ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("Sonic Pygame - Tam Ekran ve Parkur Güncellemesi")
saat = pygame.time.Clock()
font = pygame.font.SysFont("Consolas", 22, bold=True)

# --- 2. Renk Paleti ---
GOKYUZU = (135, 206, 235)
YESIL = (46, 204, 64)
KAHVERENGI = (139, 69, 19)
SONIC_MAVISI = (0, 80, 255)
ALTIN_SARISI = (255, 215, 0)
EGGMAN_KIRMIZISI = (220, 20, 60)
DUSMAN_MORU = (128, 0, 128)
GRI = (150, 150, 150)
BEYAZ = (255, 255, 255)
SIYAH = (0, 0, 0)

# --- 3. Karakter Sınıfı (Sonic) ---
class Sonic:
    def __init__(self):
        self.spawn_x = 100
        self.spawn_y = 300
        
        self.rect = pygame.Rect(self.spawn_x, self.spawn_y, 40, 40)
        self.hiz_x = 0
        self.hiz_y = 0
        self.yerde_mi = False
        
        self.hiz_siniri = 8
        self.ziplama_gucu = -16
        self.yercekimi = 0.7
        
        self.rings = 0
        self.lives = 3
        self.score = 0
        self.gorunmezlik_suresi = 0 

    def yeniden_dog(self):
        self.rect.x = self.spawn_x
        self.rect.y = self.spawn_y
        self.hiz_x = 0
        self.hiz_y = 0
        self.gorunmezlik_suresi = 0
        if self.rings > 0:
            self.rings = 0

    def guncelle(self, tuslar, platformlar):
        if self.gorunmezlik_suresi > 0:
            self.gorunmezlik_suresi -= 1

        if tuslar[pygame.K_RIGHT]:
            self.hiz_x = self.hiz_siniri
        elif tuslar[pygame.K_LEFT]:
            self.hiz_x = -self.hiz_siniri
        else:
            self.hiz_x = 0

        if (tuslar[pygame.K_SPACE] or tuslar[pygame.K_UP]) and self.yerde_mi:
            self.hiz_y = self.ziplama_gucu
            self.yerde_mi = False

        self.hiz_y += self.yercekimi

        # X Çarpışmaları
        self.rect.x += self.hiz_x
        for p in platformlar:
            if self.rect.colliderect(p):
                if self.hiz_x > 0: self.rect.right = p.left
                elif self.hiz_x < 0: self.rect.left = p.right

        # Y Çarpışmaları
        self.rect.y += int(self.hiz_y)
        self.yerde_mi = False
        for p in platformlar:
            if self.rect.colliderect(p):
                if self.hiz_y > 0:
                    self.rect.bottom = p.top
                    self.hiz_y = 0
                    self.yerde_mi = True
                elif self.hiz_y < 0:
                    self.rect.top = p.bottom
                    self.hiz_y = 0

    def hasar_al(self):
        if self.gorunmezlik_suresi > 0: return False
        if self.rings > 0:
            self.rings = 0
            self.gorunmezlik_suresi = 60 
            return False 
        else:
            self.lives -= 1
            self.yeniden_dog()
            return True 

    def ciz(self, yuzey, kamera_x):
        if self.gorunmezlik_suresi > 0 and (self.gorunmezlik_suresi // 4) % 2 == 0:
            return
        cizim_x = self.rect.x - kamera_x
        pygame.draw.circle(yuzey, SONIC_MAVISI, (cizim_x + 20, self.rect.y + 20), 20)
        pygame.draw.rect(yuzey, BEYAZ, (cizim_x + 22, self.rect.y + 8, 12, 12))
        pygame.draw.rect(yuzey, SIYAH, (cizim_x + 28, self.rect.y + 11, 4, 4))


# --- 4. Etkileşimli Nesneler ---
class Ring:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.alindi = False
        self.animasyon = 0
    def ciz(self, yuzey, kamera_x):
        if self.alindi: return
        self.animasyon += 0.1
        ek = int(math.sin(self.animasyon) * 2)
        pygame.draw.circle(yuzey, ALTIN_SARISI, (self.rect.x - kamera_x + 10, self.rect.y + 10), 10 + ek, 3)

class Yay:
    def __init__(self, x, y, tip="sari"):
        self.rect = pygame.Rect(x, y, 40, 20)
        self.tip = tip
        self.guc = -22 if tip == "sari" else -32 
    def ciz(self, yuzey, kamera_x):
        renk = ALTIN_SARISI if self.tip == "sari" else EGGMAN_KIRMIZISI
        pygame.draw.rect(yuzey, renk, (self.rect.x - kamera_x, self.rect.y, 40, 20))
        pygame.draw.rect(yuzey, SIYAH, (self.rect.x - kamera_x, self.rect.y, 40, 20), 2)

class Checkpoint:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 10, 80)
        self.aktif = False
    def ciz(self, yuzey, kamera_x):
        renk = YESIL if self.aktif else GRI
        cizim_x = self.rect.x - kamera_x
        pygame.draw.rect(yuzey, GRI, (cizim_x, self.rect.y, 10, 80)) 
        pygame.draw.circle(yuzey, renk, (cizim_x + 5, self.rect.y), 15) 

class Diken:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 20)
    def ciz(self, yuzey, kamera_x):
        cizim_x = self.rect.x - kamera_x
        pygame.draw.polygon(yuzey, GRI, [(cizim_x, self.rect.bottom), (cizim_x+10, self.rect.top), (cizim_x+20, self.rect.bottom)])
        pygame.draw.polygon(yuzey, GRI, [(cizim_x+20, self.rect.bottom), (cizim_x+30, self.rect.top), (cizim_x+40, self.rect.bottom)])

# --- 5. Düşmanlar ---
class Dusman:
    def __init__(self, x, y, mesafe):
        self.rect = pygame.Rect(x, y, 35, 35)
        self.sol = x
        self.sag = x + mesafe
        self.hiz = 2
        self.yon = 1
        self.yasiyor = True
    def guncelle(self):
        if not self.yasiyor: return
        self.rect.x += self.hiz * self.yon
        if self.rect.x > self.sag or self.rect.x < self.sol: self.yon *= -1
    def ciz(self, yuzey, kamera_x):
        if not self.yasiyor: return
        cizim_x = self.rect.x - kamera_x
        pygame.draw.rect(yuzey, DUSMAN_MORU, (cizim_x, self.rect.y, 35, 35))

class Eggman:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 70, 70)
        self.sol = x - 150
        self.sag = x + 150
        self.hiz = 2
        self.yon = 1
        self.can = 3
        self.yasiyor = True
    def guncelle(self):
        if not self.yasiyor: return
        self.rect.x += self.hiz * self.yon
        if self.rect.x > self.sag or self.rect.x < self.sol: self.yon *= -1
    def ciz(self, yuzey, kamera_x):
        if not self.yasiyor: return
        cizim_x = self.rect.x - kamera_x
        pygame.draw.ellipse(yuzey, (100, 100, 100), (cizim_x, self.rect.y + 30, 70, 40))
        pygame.draw.circle(yuzey, EGGMAN_KIRMIZISI, (cizim_x + 35, self.rect.y + 25), 25)
        pygame.draw.rect(yuzey, YESIL, (cizim_x, self.rect.y - 15, int(70 * (self.can / 3)), 8))

# --- 6. Oyun Dünyası Kurulumu ---
sonic = Sonic()
eggman = Eggman(3800, 350)
kamera_x = 0
oyun_bitti = False
calisiyor = True

# PARKUR BİRAZ ZORLAŞTIRILDI (Çukurlar ve Daha Küçük Platformlar)
platformlar = [
    # Ana Zemin (Arasında boşluklar var)
    pygame.Rect(0, 520, 1100, 80),     
    pygame.Rect(1300, 520, 700, 80),   
    pygame.Rect(2200, 520, 1100, 80),
    pygame.Rect(3500, 520, 1500, 80),   

    # Havadaki Platformlar (Daha dar)
    pygame.Rect(400, 420, 150, 30),    
    pygame.Rect(800, 260, 200, 30),    
    pygame.Rect(1150, 360, 100, 30), # Çukur üzerindeki ilk tehlikeli sıçrama
    pygame.Rect(1500, 300, 150, 30),
    pygame.Rect(2050, 400, 100, 30), # İkinci çukur
    pygame.Rect(2600, 280, 150, 30),
    pygame.Rect(3100, 380, 200, 30)
]

yuzukler = [Ring(200 + i*40, 470) for i in range(5)] + [Ring(820 + i*40, 220) for i in range(5)]
dusmanlar = [Dusman(500, 485, 150), Dusman(1450, 325, 100), Dusman(2400, 485, 150)]

yaylar = [
    Yay(650, 500, "sari"),    
    Yay(1100, 500, "kirmizi") 
]
dikenler = [Diken(950, 500), Diken(1700, 500), Diken(2800, 500)]
checkpointler = [Checkpoint(1800, 440), Checkpoint(3000, 440)] 

# --- 7. Ana Oyun Döngüsü ---
while calisiyor:
    for etkinlik in pygame.event.get():
        if etkinlik.type == pygame.QUIT:
            calisiyor = False
        if etkinlik.type == pygame.KEYDOWN:
            # F11 İLE TAM EKRAN YAPMA / ÇIKMA
            if etkinlik.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            
            # Yeniden Başlatma
            if oyun_bitti and etkinlik.key == pygame.K_r:
                sonic = Sonic()
                eggman = Eggman(3800, 350)
                for r in yuzukler: r.alindi = False
                for d in dusmanlar: d.yasiyor = True
                for c in checkpointler: c.aktif = False
                kamera_x = 0
                oyun_bitti = False

    if not oyun_bitti:
        tuslar = pygame.key.get_pressed()
        sonic.guncelle(tuslar, platformlar)
        eggman.guncelle()
        for d in dusmanlar: d.guncelle()

        # Kamera Takibi
        hedef_kamera_x = sonic.rect.x - (GENISLIK // 2) + (sonic.rect.width // 2)
        kamera_x += (hedef_kamera_x - kamera_x) * 0.12
        if kamera_x < 0: kamera_x = 0

        # Çukura Düşme Kontrolü (Yüzüğün olsa bile anında can gider)
        if sonic.rect.top > YUKSEKLIK + 50:
            sonic.lives -= 1
            sonic.yeniden_dog()
            kamera_x = sonic.rect.x - (GENISLIK // 2)
            if kamera_x < 0: kamera_x = 0

        # Nesne Etkileşimleri
        for r in yuzukler:
            if not r.alindi and sonic.rect.colliderect(r.rect):
                r.alindi = True
                sonic.rings += 1
                sonic.score += 100

        for y in yaylar:
            if sonic.rect.colliderect(y.rect) and sonic.hiz_y >= 0:
                sonic.hiz_y = y.guc 
                sonic.rect.bottom = y.rect.top
                sonic.yerde_mi = False

        for c in checkpointler:
            if not c.aktif and sonic.rect.colliderect(c.rect):
                c.aktif = True
                sonic.spawn_x = c.rect.x 
                sonic.spawn_y = c.rect.y

        for dk in dikenler:
            if sonic.rect.colliderect(dk.rect):
                if sonic.hasar_al():
                    kamera_x = sonic.rect.x - (GENISLIK // 2)

        # Düşman ve Boss Çarpışmaları
        for d in dusmanlar:
            if d.yasiyor and sonic.rect.colliderect(d.rect):
                if sonic.hiz_y > 0 and sonic.rect.bottom < d.rect.centery + 10:
                    d.yasiyor = False
                    sonic.hiz_y = -12
                    sonic.score += 200
                else:
                    if sonic.hasar_al(): kamera_x = sonic.rect.x - (GENISLIK // 2)

        if eggman.yasiyor and sonic.rect.colliderect(eggman.rect):
            if sonic.hiz_y > 0 and sonic.rect.bottom < eggman.rect.centery + 15:
                eggman.can -= 1
                sonic.hiz_y = -14
                if eggman.can <= 0:
                    eggman.yasiyor = False
                    sonic.score += 2000
            else:
                if sonic.hasar_al(): kamera_x = sonic.rect.x - (GENISLIK // 2)

        if sonic.lives <= 0:
            oyun_bitti = True

    # --- 8. Çizimler ---
    ekran.fill(GOKYUZU)

    for p in platformlar:
        cizim_x = p.x - int(kamera_x)
        pygame.draw.rect(ekran, YESIL, (cizim_x, p.y, p.width, p.height))
        pygame.draw.rect(ekran, KAHVERENGI, (cizim_x, p.y + 12, p.width, p.height - 12))

    for r in yuzukler: r.ciz(ekran, int(kamera_x))
    for y in yaylar: y.ciz(ekran, int(kamera_x))
    for dk in dikenler: dk.ciz(ekran, int(kamera_x))
    for c in checkpointler: c.ciz(ekran, int(kamera_x))
    for d in dusmanlar: d.ciz(ekran, int(kamera_x))
    
    eggman.ciz(ekran, int(kamera_x))
    sonic.ciz(ekran, int(kamera_x))

    # Arayüz
    skor_metni = font.render(f"SCORE: {sonic.score}", True, BEYAZ)
    yuzuk_metni = font.render(f"RINGS: {sonic.rings}", True, ALTIN_SARISI if sonic.rings > 0 else EGGMAN_KIRMIZISI)
    can_metni = font.render(f"LIVES: {sonic.lives}", True, BEYAZ)
    
    pygame.draw.rect(ekran, (0, 0, 0, 150), (10, 10, 180, 95), border_radius=5)
    ekran.blit(skor_metni, (20, 20))
    ekran.blit(yuzuk_metni, (20, 45))
    ekran.blit(can_metni, (20, 70))

    if not eggman.yasiyor:
        ekran.blit(font.render("TEBRİKLER! BÖLÜM TAMAMLANDI!", True, ALTIN_SARISI), (250, YUKSEKLIK // 2))
        oyun_bitti = True
    elif oyun_bitti:
        ekran.blit(font.render("OYUN BİTTİ! Yeniden Başlamak İçin 'R' Bas", True, (255, 50, 50)), (150, YUKSEKLIK // 2))

    pygame.display.flip()
    saat.tick(60)

pygame.quit()
sys.exit()
