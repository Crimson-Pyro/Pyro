import pygame
import random
import sys

# Initialisierung
pygame.init()   #aktiviert alle pygame module

# Konstanten
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
GRAVITY = 0.25      #wie schnell der Vogel fällt
FLAP_STRENGTH = -6  # wie stark der flap ist  
PIPE_SPEED = 3      # wie schnell die röhren auf den Vogel zukommen
PIPE_GAP = 150

# Farben
WHITE = (255, 255, 255)
BLUE = (135, 206, 235)
YELLOW = (255, 255, 0)
GREEN = (34, 139, 34)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()           #Steuerung der framerate um zu schnelles spiel zu verhindern

class Bird:                 #Funktionen des Vogels
    def __init__(self):     #Konstuiert den Vogel
        self.x = 50
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0  # Vogel fällt anfangs nicht
        self.rect = pygame.Rect(self.x, self.y, 30, 30)  # Modell des Vogels

    def update(self):
        self.velocity += GRAVITY          #Schwerkraft anwenden
        self.y += self.velocity           #Position des Vogels aktualisieren 
        self.rect.y = self.y              #Modellposition aktualisieren

    def flap(self):                       #Funktion für flap
        self.velocity = FLAP_STRENGTH     #eigengeschwindigkeit übernimmt variable der flap stärke  

class Pipe:
    def __init__(self, x):
        self.x = x
        self.height = random.randint(100, 400) #Zufällige höhe der oberen röhre
        self.passed = False   # ob röhre von vogel passiert wurde
        # Obere Röhre
        self.top_rect = pygame.Rect(self.x, 0, 50, self.height)
        # Untere Röhre
        self.bottom_rect = pygame.Rect(self.x, self.height + PIPE_GAP, 50, SCREEN_HEIGHT)

    def update(self):
        self.x -= PIPE_SPEED   #Röhrenbewegung nach links
        self.top_rect.x = self.x  #obere röhrenposition aktualisieren
        self.bottom_rect.x = self.x   #untere röhrenposition aktualisieren

def main():   #Hauptfunktion des spiels (Spiel loop)
    bird = Bird()
    pipes = [Pipe(SCREEN_WIDTH + 200)]      
    score = 0
    font = pygame.font.SysFont("Arial", 32)   #Schreibart und größe
    game_active = True

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and game_active:   #Hat user eine Taste Gedrückt ?
                    bird.flap()
                if event.key == pygame.K_SPACE and not game_active:
                    # Neustart
                    main()

        if game_active:
            # Hintergrund
            screen.fill(BLUE)

            # Vogel Logik                      #Screen bemalen
            bird.update()
            pygame.draw.ellipse(screen, YELLOW, bird.rect)

            # Röhren Logik
            if pipes[-1].x < SCREEN_WIDTH - 200:
                pipes.append(Pipe(SCREEN_WIDTH))    #neue röhren hinzufügen wen die letzte weit genug weg ist

            for pipe in pipes:
                pipe.update()        
                pygame.draw.rect(screen, GREEN, pipe.top_rect)
                pygame.draw.rect(screen, GREEN, pipe.bottom_rect)

                # Kollision prüfen
                if bird.rect.colliderect(pipe.top_rect) or bird.rect.colliderect(pipe.bottom_rect):
                    game_active = False                   #colliderect erkennt ob vogel oder röhre sich überschneiden

                # Punkt zählen
                if not pipe.passed and pipe.x < bird.x:
                    pipe.passed = True
                    score += 1

            # Entferne Röhren, die aus dem Bild sind
            pipes = [p for p in pipes if p.x > -50]   

            # Boden/Dach Kollision
            if bird.y <= 0 or bird.y >= SCREEN_HEIGHT:
                game_active = False

            # Score anzeigen
            score_surface = font.render(f"Score: {score}", True, WHITE) #score text erstellen
            screen.blit(score_surface, (10, 10))
        else:
            # Game Over Screen
            msg = font.render("Game Over! Leer taste zum Neustart", True, WHITE)  #Game over wird eingeblendet wenn vogel kollidiert
            screen.blit(msg, (20, SCREEN_HEIGHT // 2))       #setzt nachricht in die mitte des screens

        pygame.display.update()
        clock.tick(60)         #60 frames pro sekunde anstatt so viel wie der Rechner gibt

if __name__ == "__main__":      #Progamm startet nur wenn datei direkt ausgeführt wird
    main()