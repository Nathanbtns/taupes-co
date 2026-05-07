import pygame
import sys
from game import Game

COLOR_BACKGROUND = (20, 20, 30)
COLOR_WHITE = (240, 240, 255)
COLOR_GRAY = (180, 180, 180)
COLOR_DARK_GRAY = (77, 72, 71)
COLOR_MENU = (94, 48, 35)
COLOR_MENU_HOVER = (120, 60, 40)
COLOR_WARMWHITE = (245, 237, 220)

class GameRender:
    def __init__(self):
        pygame.init()

        self.WIDTH, self.HEIGHT = 1920, 1080
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Taupes et Compagnie")

        self.background = pygame.image.load("assets/background.jpeg")
        self.background = pygame.transform.scale(self.background, (1920, 1080))
        self.button_image = pygame.image.load("assets/button.png").convert_alpha()
        self.button_image = pygame.transform.scale(self.button_image, (435, 140))
        self.button_image_alt = pygame.transform.scale(self.button_image, (600, 70))
        self.arrow_left = pygame.image.load("assets/arrow_left.png").convert_alpha()
        self.arrow_left = pygame.transform.scale(self.arrow_left, (80, 80))
        self.arrow_right = pygame.image.load("assets/arrow_right.png").convert_alpha()
        self.arrow_right = pygame.transform.scale(self.arrow_right, (80, 80))

        self.font_title = pygame.font.SysFont("Verdana", 50)
        self.font_button = pygame.font.SysFont("Verdana", 35, bold=True)

        self.game = Game()

        self.state = "MENU"
        self.button_new = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 25, 435, 140)
        self.button_quit = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 200, 435, 140)

        self.button_next = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 200, 435, 140)
        self.button_return = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 350, 435, 140)


        self.nb_title = pygame.Rect(self.WIDTH // 2 - 300, self.HEIGHT // 2 - 20, 600, 70)
        self.nb_rect = pygame.Rect(self.WIDTH // 2 - 40, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_add = pygame.Rect(self.WIDTH // 2 + 80, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_sub = pygame.Rect(self.WIDTH // 2 - 160, self.HEIGHT // 2 + 80, 80, 80)

    def shadow(self, screen, image, pos, offset=(4, 10), alpha=250):
        shadow = image.copy()
        shadow.fill((94, 48, 35, alpha), special_flags=pygame.BLEND_RGBA_MULT)

        screen.blit(shadow, (pos[0] + offset[0], pos[1] + offset[1]))
        screen.blit(image, pos)

    def draw_button(self, rect, text, type="default"):
        mouse = pygame.mouse.get_pos()

        color = COLOR_MENU
        if rect.collidepoint(mouse):
            color = COLOR_MENU_HOVER
        if type == "default":
            self.screen.blit(self.button_image, rect)
            self.shadow(self.screen, self.button_image, rect)
        elif type == "arrow_left":
            self.screen.blit(self.arrow_left, rect)
            self.shadow(self.screen, self.arrow_left, rect)
        elif type == "arrow_right":
            self.screen.blit(self.arrow_right, rect)
            self.shadow(self.screen, self.arrow_right, rect)
        elif type == "number":
            self.button_alt = pygame.transform.scale(self.button_image, (80, 80))
            self.screen.blit(self.button_alt, rect)
            self.shadow(self.screen, self.button_alt, rect)
        elif type == "title":
            self.screen.blit(self.button_image_alt, rect)
            self.shadow(self.screen, self.button_image_alt, rect)

        label = self.font_button.render(text, True, COLOR_WARMWHITE)
        self.screen.blit(label, (
            rect.x + (rect.width - label.get_width()) // 2 + 2,
            rect.y + (rect.height - label.get_height()) // 2
        ))

    def menu(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.button_new, "Nouvelle partie")
        
        self.draw_button(self.button_quit, "Quitter")

    def player_selection(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.nb_title, "Nombre de joueurs", type="title")
        self.draw_button(self.nb_rect, str(self.game.nb_players), type="number")
        self.draw_button(self.nb_add, "", type="arrow_right")
        self.draw_button(self.nb_sub, "", type="arrow_left")
        self.draw_button(self.button_next, "Lancer le jeu")
        self.draw_button(self.button_return, "Retour au menu")

    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if self.state == "MENU":
                    if self.button_new.collidepoint(event.pos):
                        self.state = "PLAYER"

                    if self.button_quit.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

                elif self.state == "PLAYER":

                    if self.button_next.collidepoint(event.pos):
                        self.state = "PLAYING"

                    elif self.button_return.collidepoint(event.pos):
                        self.state = "MENU"

                    elif self.nb_add.collidepoint(event.pos):
                        self.game.nb_players = min(4, self.game.nb_players + 1)
                        self.game.update_players()

                    elif self.nb_sub.collidepoint(event.pos):
                        self.game.nb_players = max(2, self.game.nb_players - 1)
                        self.game.update_players()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = "MENU"

    def run(self):
        while True:
            self.handle_events()

            if self.state == "MENU":
                self.menu()
            elif self.state == "PLAYER":
                self.player_selection()
            elif self.state == "PLAYING":
                result = self.game.run()

                if result == "menu":
                    self.state = "MENU"
            
            pygame.display.flip()

if __name__ == "__main__":
    GameRender().run()