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
        self.button_return_player = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 + 380, 300, 120)

        self.button_regle = pygame.Rect(self.WIDTH - 300, self.HEIGHT - 200, 200, 100)

        self.button_classique = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 - 50, 435, 140)
        self.button_personnalise = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 100, 435, 140)
        self.button_return_mode = pygame.Rect(self.WIDTH // 2 - 150, self.HEIGHT // 2 + 350, 300, 120)

        self.nb_title = pygame.Rect(self.WIDTH // 2 - 300, self.HEIGHT // 2 - 20, 600, 70)
        self.nb_rect = pygame.Rect(self.WIDTH // 2 - 40, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_add = pygame.Rect(self.WIDTH // 2 + 80, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_sub = pygame.Rect(self.WIDTH // 2 - 160, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_add_board = pygame.Rect(self.WIDTH // 2 + 80, self.HEIGHT // 2 + 80, 80, 80)
        self.nb_sub_board = pygame.Rect(self.WIDTH // 2 - 160, self.HEIGHT // 2 + 80, 80, 80)

        pygame.mixer.init()
        pygame.mixer.music.load("assets/musique.mp3")
        pygame.mixer.music.play(-1)

    # Fonctions graphiques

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
        elif type == "small":
            self.button_small = pygame.transform.scale(self.button_image, (200, 100))
            self.screen.blit(self.button_small, rect)
            self.shadow(self.screen, self.button_small, rect)
        elif type == "medium":
            self.button_medium = pygame.transform.scale(self.button_image, (300, 120))
            self.screen.blit(self.button_medium, rect)
            self.shadow(self.screen, self.button_medium, rect)

        label = self.font_button.render(text, True, COLOR_WARMWHITE)
        self.screen.blit(label, (
            rect.x + (rect.width - label.get_width()) // 2 + 2,
            rect.y + (rect.height - label.get_height()) // 2
        ))

    # Fonctions menus

    def regles_menu(self):
        self.screen.blit(self.background, (0, 0))
        pygame.draw.rect(self.screen, COLOR_MENU, (self.WIDTH // 2 - 500, self.HEIGHT // 2 - 500, 1000, 1000), border_radius=20)

        self.button_regle_return = pygame.Rect(self.WIDTH // 2 - 217, self.HEIGHT // 2 + 300, 435, 140)
        self.draw_button(self.button_regle_return, "Retour au menu")

        title = "Règles du jeu"
        self.font_text = pygame.font.SysFont("Verdana", 50)
        label = self.font_text.render(title, True, COLOR_WARMWHITE)
        self.screen.blit(label, (self.WIDTH // 2 - label.get_width() // 2, 100))
        
        texte="""
        Phase de pose :

        Les joueurs posent à tour de rôle chacun de leurs pions sur les cases.
        On ne peut poser qu'au plus un pion par case.
        Le but pour les joueurs étant de déplacer leurs pions vers les trous du plateau.

        Phase de mouvement :

        Le joueur dont c'est le tour commence par tirer au hasard l'un de ses disques
        et le retourne afin de voir le numéro inscrit dessus.
        Ce joueur va maintenant devoir déplacer l'un de ses pions, au choix, 
        du nombre de cases inscrit sur le disque qu'il vient de retourner
        Dès que tous les trous d'un plateau sont occupés, 
        on soulève alors ce plateau ce qui élimine de fait tous les pions n'étant pas dans des trous. 
        Si un joueur n'a plus de pions après un soulèvement de plateau il est éliminé.
        On continue ainsi de plateau en plateau, 
        le vainqueur étant le premier à atteindre le seul trou du plateau inférieur. 
        Quand un joueur déplace l'un de ses pions vers une case spéciale, 
        il a le droit à un second déplacement. 
        """

        for i, line in enumerate(texte.split('\n')):
            self.font_text = pygame.font.SysFont("Verdana", 20)
            label = self.font_text.render(line, True, COLOR_WARMWHITE)
            self.screen.blit(label, (self.WIDTH // 2 - label.get_width() // 2 - 30, 180 + i * 30))
            
    def menu_choice_mode(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.button_classique, "Mode Classique")

        self.draw_button(self.button_personnalise, "Mode Personnalisé")

        self.draw_button(self.button_return_mode, "Retour", type="medium")

    def menu(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.button_new, "Nouvelle partie")
        
        self.draw_button(self.button_quit, "Quitter")

        self.draw_button(self.button_regle, "Règles", type="small")

    def player_selection(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.nb_title, "Nombre de joueurs", type="title")
        self.draw_button(self.nb_rect, str(self.game.nb_players), type="number")
        self.draw_button(self.nb_add, "", type="arrow_right")
        self.draw_button(self.nb_sub, "", type="arrow_left")
        self.draw_button(self.button_next, "Lancer le jeu")
        self.draw_button(self.button_return_player, "Retour", type="medium")

    def board_selection(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_button(self.nb_title, "Nombre de plateaux", type="title")
        self.draw_button(self.nb_rect, str(self.game.nb_boards), type="number")
        self.draw_button(self.nb_add_board, "", type="arrow_right")
        self.draw_button(self.nb_sub_board, "", type="arrow_left")
        self.draw_button(self.button_next, "Lancer le jeu")
        self.draw_button(self.button_return_player, "Retour", type="medium")

    # Fonctions principales

    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if self.state == "MENU":
                    if self.button_new.collidepoint(event.pos):
                        self.state = "MODE_CHOICE"

                    if self.button_quit.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

                    if self.button_regle.collidepoint(event.pos):
                        self.state = "REGLE"
                
                elif self.state == "REGLE":
                    if hasattr(self, 'button_regle_return') and self.button_regle_return.collidepoint(event.pos):
                        self.state = "MENU"
            
                elif self.state == "MODE_CHOICE":
                    if hasattr(self, 'button_classique') and self.button_classique.collidepoint(event.pos):
                        self.state = "PLAYER"
                        self.game.set_mode = "classique"

                    elif hasattr(self, 'button_personnalise') and self.button_personnalise.collidepoint(event.pos):
                        self.state = "PLAYER"
                        self.game.set_mode = "custom"

                    elif hasattr(self, 'button_return_mode') and self.button_return_mode.collidepoint(event.pos):
                        self.state = "MENU"

                elif self.state == "PLAYER":

                    if hasattr(self, 'button_next') and self.button_next.collidepoint(event.pos):
                        if self.game.set_mode == "classique":
                            self.state = "PLAYING"
                        else:
                            self.state = "BOARD_SELECTION"

                    elif hasattr(self, 'button_return_player') and self.button_return_player.collidepoint(event.pos):
                        self.state = "MODE_CHOICE"

                        
                    elif hasattr(self, 'nb_add') and self.nb_add.collidepoint(event.pos):
                        self.game.nb_players = min(4, self.game.nb_players + 1)
                        self.game.update_players()

                    elif hasattr(self, 'nb_sub') and self.nb_sub.collidepoint(event.pos):
                        self.game.nb_players = max(2, self.game.nb_players - 1)
                        self.game.update_players()
                    
                elif self.state == "BOARD_SELECTION":

                    if hasattr(self, 'nb_add_board') and self.nb_add_board.collidepoint(event.pos):
                        self.game.nb_boards = min(6, self.game.nb_boards + 1)
                        self.game.update_boards()

                    elif hasattr(self, 'nb_sub_board') and self.nb_sub_board.collidepoint(event.pos):
                        self.game.nb_boards = max(3, self.game.nb_boards - 1)
                        self.game.update_boards()

                    elif hasattr(self, 'button_next') and self.button_next.collidepoint(event.pos):
                        self.state = "PLAYING"
                    elif hasattr(self, 'button_return_player') and self.button_return_player.collidepoint(event.pos):
                        self.state = "PLAYER"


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
            elif self.state == "REGLE":
                self.regles_menu()
            elif self.state == "MODE_CHOICE":
                self.menu_choice_mode()
            elif self.state == "BOARD_SELECTION":
                self.board_selection()
            pygame.display.flip()

if __name__ == "__main__":
    GameRender().run()