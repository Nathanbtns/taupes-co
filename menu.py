import pygame
import sys
from game import Game


class GameRender:
    def __init__(self):
        pygame.init()

        self.WIDTH, self.HEIGHT = 1920, 1080
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Taupes et Compagnie")

        self.WHITE = (255, 255, 255)
        self.GRAY = (180, 180, 180)
        self.DARK_GRAY = (77, 72, 71)
        self.BG = (20, 20, 30)

        self.font_title = pygame.font.SysFont("arial", 50)
        self.font_button = pygame.font.SysFont("arial", 30)

        self.game = Game()

        self.state = "MENU"

        self.title_text = self.font_title.render(
            "Taupes et Compagnie", True, self.WHITE
        )

        self.button_new = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 - 50, 300, 60)
        self.button_quit = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 + 50, 300, 60)

        self.button_next = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 + 150, 300, 60)
        self.button_return = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 + 250, 300, 60)

        self.nb_rect = pygame.Rect(self.WIDTH // 2 - 50, self.HEIGHT // 2 + 50, 100, 40)
        self.nb_add = pygame.Rect(self.WIDTH // 2 + 60, self.HEIGHT // 2 + 50, 40, 40)
        self.nb_sub = pygame.Rect(self.WIDTH // 2 - 100, self.HEIGHT // 2 + 50, 40, 40)

    def draw_button(self, rect, text):
        mouse = pygame.mouse.get_pos()

        color = self.DARK_GRAY
        if rect.collidepoint(mouse):
            color = self.GRAY

        pygame.draw.rect(self.screen, color, rect)

        label = self.font_button.render(text, True, self.WHITE)
        self.screen.blit(label, (
            rect.x + (rect.width - label.get_width()) // 2,
            rect.y + (rect.height - label.get_height()) // 2
        ))

    def menu(self):
        self.screen.fill(self.BG)

        self.screen.blit(self.title_text, (
            (self.WIDTH - self.title_text.get_width()) // 2,
            100
        ))

        self.draw_button(self.button_new, "Nouveau jeu")
        self.draw_button(self.button_quit, "Quitter")

    def player_selection(self):
        self.screen.fill(self.BG)

        title = self.font_title.render("Nombre de joueurs", True, self.WHITE)
        self.screen.blit(title, (
            (self.WIDTH - title.get_width()) // 2,
            100
        ))

        self.draw_button(self.nb_rect, str(self.game.nb_players))
        self.draw_button(self.nb_add, "+")
        self.draw_button(self.nb_sub, "-")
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
                self.game.run()
            
            pygame.display.flip()

if __name__ == "__main__":
    GameRender().run()