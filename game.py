import pygame
import math
import random

WIDTH, HEIGHT = 1920, 1080
SIZE = 58

COLOR_RED = (200, 50, 50)
COLOR_BLUE = (80, 120, 255)
COLOR_GREEN = (60, 200, 80)
COLOR_YELLOW = (230, 220, 70)

COLOR_WHITE = (240, 240, 255)
COLOR_GRAY = (180, 180, 180)

COLOR_MENU = (94, 48, 35)
COLOR_MENU_HOVER = (120, 60, 40)

class Point:
    def __init__(self, q, r, category="normal", pion=None):
        self.q = q
        self.r = r
        self.category = category
        self.pion = pion

class Game:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.background = pygame.image.load("assets/background2.jpeg")
        self.background = pygame.transform.scale(self.background, (1920, 1080))
        self.board_background = pygame.image.load("assets/circle.png").convert_alpha()
        self.board_background = pygame.transform.scale(self.board_background, (950, 950))

        self.center_x = WIDTH // 2
        self.center_y = HEIGHT // 2

        self.rotation = 0
        self.selected = None

        self.hovered = None
        self.valid_moves = []

        self.move_distance = 1

        self.points = self.hex_shape(4)
        self.point_set = {(p.q, p.r) for p in self.points}

        self.nb_players = 2
        self.nb_boards = 4


        self.all_players = ["red", "blue", "green", "yellow"]
        self.players = self.all_players[:self.nb_players]

        self.current_player = 0

        self.pions_per_player = 10

        self.pions_to_place = {player: self.pions_per_player for player in self.players}

        self.set_mode = "classique"
        self.phase = "placement"

        self.config_lvl1 = {
            (-2, -2): "hole",
            (2, -4): "hole",
            (-1, -1): "hole",
            (1, -2): "hole",
            (0, 0): "hole",
            (-1, 2): "hole",
            (1, 1): "hole",
            (3, 1): "hole",
            (4, -1): "hole",
            (-1, 4): "hole",
            (-4, 3): "hole",
            (-4, 1): "hole",
            (2, -2): "hole"
        }
        
        self.config_lvl2 = {
            (-1, -2): "hole",
            (-3, 1): "hole",
            (-4, 4): "hole",
            (-2,3): "hole",
            (1, 2): "hole",
            (4, 0): "hole",
            (3, -3): "hole",
            (3, -1): "hole",
            (0, -1): "bonus",
            (0, 4): "bonus",
            (-3, 0): "bonus",
            (4, -4): "bonus",
        }
        self.config_lvl2bis = {
            (-1, -2): "hole",
            (4, 4): "hole",
            (-2,3): "hole",
            (1, 2): "hole",
            (4, 0): "hole",
            (-3, -1): "hole",
            (0, -1): "bonus",
            (0, 4): "bonus",
            (-3, 0): "bonus",
            (3, -4): "bonus",
        }

        self.config_lvl3 = {
            (-2, 1): "hole",
            (4, -2): "hole",
            (-1, -3): "hole",
            (-1, 4): "hole",
            (1, -1): "bonus",
            (2, -4): "bonus",
            (-4, 2): "bonus",
            (1, 3): "bonus",
        }

        self.config_lvl3bis = {
            (2, -1): "hole",
            (-2, -2): "hole",
            (1, -1): "bonus",
            (2, -4): "bonus",
            (2, -3): "bonus",
            (1, 3): "bonus",
        }

        self.config_lvl4= {
            (0, 0): "hole",
            (4, 0): "bonus",
            (-2, 3): "bonus",
            (2, -3): "bonus",
            (-4, 0) : "bonus",
        }

        self.apply_config(self.config_lvl1)

        self.directions = [
            (1, 0), (1, -1), (0, -1),
            (-1, 0), (-1, 1), (0, 1)
        ]

        self.disks = {
            player: self.create_disks()
            for player in self.players
        }
        self.current_disk = None
        self.disk_drawn_this_turn = False
        self.move_distance = 0

        self.tirage_auto = False

    def update_players(self):

        self.all_players = ["red", "blue", "green", "yellow"]
        self.players = self.all_players[:self.nb_players]

        self.current_player = 0

        if self.nb_players == 2:
            self.pions_per_player = 10
        elif self.nb_players == 3:
            self.pions_per_player = 7
        elif self.nb_players == 4:
            self.pions_per_player = 6

        self.pions_to_place = {
            player: self.pions_per_player for player in self.players
    }
        self.disks = {
            player: self.create_disks()
            for player in self.players
        }

    def update_boards(self):
        if self.nb_boards == 3 and self.set_mode == "custom":
            self.apply_config(self.config_lvl2)
        else :
            self.apply_config(self.config_lvl1)

    # Functions grille

    def apply_config(self, config):

        for p in self.points:
            p.category = config.get((p.q, p.r), "normal")
        self.current_config = config

    def hex_shape(self, radius):

        points = []

        for q in range(-radius, radius + 1):

            r1 = max(-radius, -q - radius)
            r2 = min(radius, -q + radius)

            for r in range(r1, r2 + 1):

                points.append(Point(q, r))

        return points

    def axial_to_pixel(self, q, r, size):

        x = size * (3 / 2 * q)
        y = size * (math.sqrt(3) * (r + q / 2))

        return x, y

    def rotate_90(self, x, y, k):

        k %= 4

        if k == 0:
            return x, y
        elif k == 1:
            return -y, x
        elif k == 2:
            return -x, -y
        else:
            return y, -x

    def nextboard(self):
        self.remove_pions()
        if self.nb_boards == 4:
            if self.current_config == self.config_lvl1:
                self.apply_config(self.config_lvl2)

            elif self.current_config == self.config_lvl2:
                if self.set_mode == "custom" and self.nb_boards == 5:
                    self.apply_config(self.config_lvl2bis)
                self.apply_config(self.config_lvl3)

            elif self.current_config == self.config_lvl2bis:
                self.apply_config(self.config_lvl3)
                
            elif self.current_config == self.config_lvl3:
                if self.set_mode == "custom" and self.nb_boards == 6:
                    self.apply_config(self.config_lvl3bis)
                self.apply_config(self.config_lvl4)

            elif self.current_config == self.config_lvl3bis:
                self.apply_config(self.config_lvl4)
                
            else:
                self.apply_config(self.config_lvl1)
    
    # Functions disques

    def create_disks(self):

        values = [1, 2, 2, 3, 3, 4]
        random.shuffle(values)

        return [{"value": v, "revealed": False} for v in values]
    
    def tirage_disk(self):

        if self.disk_drawn_this_turn:
            return

        player = self.players[self.current_player]

        hidden = [d for d in self.disks[player] if not d["revealed"]]

        if not hidden:
            self.reset_disks(player)
            hidden = self.disks[player]

        disk = random.choice(hidden)
        disk["revealed"] = True

        self.current_disk = disk
        self.move_distance = disk["value"]
        self.disk_drawn_this_turn = True

    def reset_disks(self, player):

        values = [d["value"] for d in self.disks[player]]
        random.shuffle(values)

        for i, d in enumerate(self.disks[player]):
            d["value"] = values[i]
            d["revealed"] = False


    # Selection / mouvements

    def compute_valid_moves(self, point):

        moves = []

        for dq, dr in self.directions:

            blocked = False

            for dist in range(1, self.move_distance + 1):

                nq = point.q + dq * dist
                nr = point.r + dr * dist

                for p in self.points:

                    if p.q == nq and p.r == nr:

                        if p.pion is not None:
                            blocked = True
                            break

                        if dist == self.move_distance and not blocked:
                            moves.append(p)

                if blocked:
                    break

        return moves

    def place_pion(self):

        if self.hovered is None:
            return

        if self.hovered.category != "normal":
            return

        if self.hovered.pion is not None:
            return

        player = self.players[self.current_player]

        if self.pions_to_place[player] <= 0:
            return

        self.hovered.pion = player
        self.pions_to_place[player] -= 1

        self.current_player = (self.current_player + 1) % len(self.players)

        if all(v == 0 for v in self.pions_to_place.values()):
            self.phase = "jeu"

    def update_hover(self):

        mx, my = pygame.mouse.get_pos()

        closest = None
        min_dist = float("inf")

        MAX_DIST = 60

        for p in self.points:

            x, y = self.axial_to_pixel(p.q, p.r, SIZE)
            x, y = self.rotate_90(x, y, self.rotation)

            px = self.center_x + x
            py = self.center_y + y

            dist = math.hypot(mx - px, my - py)

            if dist < min_dist:
                min_dist = dist
                closest = p

        if min_dist <= MAX_DIST:
            self.hovered = closest
        else:
            self.hovered = None

    def select_point(self):
        if self.move_distance == 0:
            return
        if self.hovered is None:
            return

        player = self.players[self.current_player]

        if self.hovered.pion == player:
            self.selected = self.hovered
            self.valid_moves = self.compute_valid_moves(self.selected)

    def move_selected(self):

        if self.move_distance == 0:
            return
        if self.hovered is None:
            return

        player = self.players[self.current_player]

        if self.hovered.pion == player:
            self.selected = self.hovered
            self.valid_moves = self.compute_valid_moves(self.selected)
            return

        if self.selected is None:
            return

        if self.hovered not in self.valid_moves:
            return

        self.hovered.pion = self.selected.pion
        self.selected.pion = None

        destination = self.hovered

        self.selected = None
        self.valid_moves = []

        if destination.category == "bonus":
            self.disk_drawn_this_turn = False
            self.current_disk = None
            self.move_distance = 0
        else:
            self.end_turn()
    
    # Functions de vérifications

    def player_all_in_holes(self, player):

        for p in self.points:
            if p.pion == player and not p.category == "hole":
                return False

        return True

    def player_has_moves(self, player):

        for p in self.points:

            if p.pion == player:

                moves = self.compute_valid_moves(p)

                if len(moves) > 0:
                    return True

        return False

    def all_holes_filled(self):

        for p in self.points:
            if p.category == "hole" and p.pion is None:
                return False
        return True

    def remove_pions(self):

        for p in self.points:
            if p.pion is not None and p.category != "hole":
                p.pion = None

    def check_pion(self, player):

        for p in self.points:
            if p.pion == player:
                return True

        return False
    
    def remove_players(self):

        for player in self.players[:]:
            if not self.check_pion(player):
                index = self.players.index(player)
                self.players.remove(player)

                if index <= self.current_player and self.current_player > 0:
                    self.current_player -= 1

    def check_winner(self):

        if len(self.players) == 1:
            return self.players[0]

        return None
    # Functions de logique

    def pass_turn(self):

        self.selected = None
        self.valid_moves = []
        self.end_turn()

    def end_turn(self):
        if self.all_holes_filled():
            self.nextboard()

        self.remove_players()

        winner = self.check_winner()
        if winner:
            self.phase = "game_end"
            self.winner = winner
            return

        self.current_player = (self.current_player + 1) % len(self.players)

        self.selected = None
        self.valid_moves = []

        self.disk_drawn_this_turn = False
        self.current_disk = None
        self.move_distance = 0

        if self.tirage_auto:
            self.tirage_disk()

    # Functions d'affichages

    def draw_edges(self):

        for p in self.points:

            x1, y1 = self.axial_to_pixel(p.q, p.r, SIZE)
            x1, y1 = self.rotate_90(x1, y1, self.rotation)

            px1 = int(self.center_x + x1)
            py1 = int(self.center_y + y1)

            for dq, dr in self.directions:

                n = (p.q + dq, p.r + dr)

                if n in self.point_set and (p.q, p.r) < n:

                    x2, y2 = self.axial_to_pixel(n[0], n[1], SIZE)
                    x2, y2 = self.rotate_90(x2, y2, self.rotation)

                    px2 = int(self.center_x + x2)
                    py2 = int(self.center_y + y2)

                    pygame.draw.line(self.screen, (120, 120, 120), (px1, py1), (px2, py2), 2)

    def draw_valid_moves(self):

        for p in self.valid_moves:

            x, y = self.axial_to_pixel(p.q, p.r, SIZE)
            x, y = self.rotate_90(x, y, self.rotation)

            px = int(self.center_x + x)
            py = int(self.center_y + y)

            pygame.draw.circle(self.screen, (80, 255, 120), (px, py), 18, 3)

    def draw_points(self):

        for p in self.points:

            size = 30

            x, y = self.axial_to_pixel(p.q, p.r, SIZE)
            x, y = self.rotate_90(x, y, self.rotation)

            px = int(self.center_x + x)
            py = int(self.center_y + y)

            color = (240, 240, 255)

            if p.category == "hole":
                color = (120, 120, 120)
                size = 40

            if p.category == "bonus":
                size = 35
                color = (180,180,180)

            if p == self.selected:
                color = (255, 220, 100)

            pygame.draw.circle(self.screen, color, (px, py), size)

            if p.category == "bonus":
                pygame.draw.circle(self.screen, (120, 120, 120), (px, py), size, 5)

            if p == self.hovered:
                pygame.draw.circle(self.screen, COLOR_GRAY, (px, py), size)

    def draw_button(self, rect, text, color=COLOR_MENU, color_hover=COLOR_MENU_HOVER, font="default", size=30):
        mouse = pygame.mouse.get_pos()
        if font == "default":
            self.font_button = pygame.font.SysFont("Verdana", size)
        else:
            self.font_button = pygame.font.SysFont(font, size)

        color = color
        if rect.collidepoint(mouse):
            color = color_hover

        pygame.draw.rect(self.screen, color, rect, border_radius=15)

        label = self.font_button.render(text, True, COLOR_GRAY)
        self.screen.blit(label, (
            rect.x + (rect.width - label.get_width()) // 2,
            rect.y + (rect.height - label.get_height()) // 2
        ))

    def render_menu(self):
        self.leave_button = pygame.Rect(WIDTH//2 - 150, HEIGHT - 60, 300, 50)
        self.draw_button(self.leave_button, "Quitter la partie")

        length = 600
        largeur = 150

        pygame.draw.polygon(self.screen, COLOR_MENU, [(0, 0), (length, 0), (length-150, largeur), (0, largeur)])
        pygame.draw.circle(self.screen, COLOR_RED, (75, 75), 50)
        pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (75, 75), 50, 10)


        pygame.draw.polygon(self.screen, COLOR_MENU, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + 150, largeur), (WIDTH, largeur)])
        pygame.draw.circle(self.screen, COLOR_BLUE, (WIDTH - 75, 75), 50)
        pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (WIDTH - 75, 75), 50, 10)

        if self.nb_players >= 3:

            pygame.draw.polygon(self.screen, COLOR_MENU, [(0, HEIGHT), (length, HEIGHT), (length-150, HEIGHT-largeur), (0, HEIGHT-largeur)])
            pygame.draw.circle(self.screen, COLOR_GREEN, (75, HEIGHT - 75), 50)
            pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (75, HEIGHT - 75), 50, 10)
            if self.nb_players == 4:

                pygame.draw.polygon(self.screen, COLOR_MENU, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + 150, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])
                pygame.draw.circle(self.screen, COLOR_YELLOW, (WIDTH - 75, HEIGHT - 75), 50)
                pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (WIDTH - 75, HEIGHT - 75), 50, 10)

    def render_state(self):
        length = 620
        largeur = 160
        diff = 160
        pygame.draw.polygon(self.screen, COLOR_MENU_HOVER, [(0, 0), (length, 0), (length-160, largeur), (0, largeur)])
        pygame.draw.polygon(self.screen, COLOR_MENU_HOVER, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + 160, largeur), (WIDTH, largeur)])
        if self.nb_players >= 3:
            pygame.draw.polygon(self.screen, COLOR_MENU_HOVER, [(0, HEIGHT), (length, HEIGHT), (length-160, HEIGHT-largeur), (0, HEIGHT-largeur)])
            if self.nb_players == 4:
                pygame.draw.polygon(self.screen, COLOR_MENU_HOVER, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + 160, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])

        if self.current_player == 0:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(0, 0), (length, 0), (length-diff, largeur), (0, largeur)])
        elif self.current_player == 1:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + diff, largeur), (WIDTH, largeur)])
        elif self.current_player == 2:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(0, HEIGHT), (length, HEIGHT), (length-diff, HEIGHT-largeur), (0, HEIGHT-largeur)])
        elif self.current_player == 3:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + diff, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])
        if self.phase == "placement":
            self.phasetext = "Placez vos pions !"
        elif self.phase == "jeu":
            self.phasetext = "Phase de jeu"
        elif self.phase == "game_end":
            self.phasetext = "Fin du jeu"
        self.font_title = pygame.font.SysFont("Verdana", 40)
        self.title_box = pygame.Rect(WIDTH // 2 - 250, 18, 500, 60)
        pygame.draw.rect(self.screen, COLOR_MENU, self.title_box, border_radius=15)
        self.state_info = self.font_title.render(str(self.phasetext), True, COLOR_GRAY)
        self.screen.blit(self.state_info, ((WIDTH - self.state_info.get_width()) // 2, 20))

    def turn_menu(self):
        if self.phase == "jeu":
            pygame.draw.rect(self.screen, COLOR_MENU_HOVER, (-15, HEIGHT//2 - 260, 410, 520), border_radius=15)
            pygame.draw.rect(self.screen, COLOR_MENU, (-15, HEIGHT//2 - 250, 400, 500), border_radius=15)
            self.draw_disks()
            self.draw_current_disk()
            self.disk_button = pygame.Rect(20, HEIGHT // 2 - 150, 350, 50)
            self.disk_auto_button = pygame.Rect(70, HEIGHT // 2 - 95, 250, 30)
            self.draw_button(self.disk_auto_button, "Tirage automatique : ✗", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU, font="Segoe UI Symbol", size=20)
            if self.tirage_auto:
                self.draw_button(self.disk_auto_button, "Tirage automatique : ✓", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU, font="Segoe UI Symbol", size=20)
            if not self.disk_drawn_this_turn:
                self.draw_button(self.disk_button, "Tirer un disque", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU)
            else:
                self.draw_button(self.disk_button, "Disque tiré", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU_HOVER)

            player = self.players[self.current_player]
            if self.disk_drawn_this_turn and (self.player_all_in_holes(player) or not self.player_has_moves(player)):
                self.nextplayer_button = pygame.Rect(50, HEIGHT // 2 + 150, 300, 50)
                self.draw_button(self.nextplayer_button, "Passez votre tour", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU)

    def draw_pions(self):

        color_map = {
            "red": COLOR_RED,
            "blue": COLOR_BLUE,
            "green": COLOR_GREEN,
            "yellow": COLOR_YELLOW
        }

        for p in self.points:

            if p.pion is not None:

                x, y = self.axial_to_pixel(p.q, p.r, SIZE)
                x, y = self.rotate_90(x, y, self.rotation)

                px = int(self.center_x + x)
                py = int(self.center_y + y)

                pygame.draw.circle(self.screen, color_map[p.pion], (px, py), 15)

    def draw_disks(self):

        player = self.players[self.current_player]

        x = 50

        for d in self.disks[player]:

            if d["revealed"]:
                text = str(d["value"])
            else:
                text = "?"

            pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (x, HEIGHT // 2 - 200), 25)
            font = pygame.font.SysFont("Verdana", 25)
            label = font.render(text, True, COLOR_WHITE)
            self.screen.blit(label, (x - 7, HEIGHT // 2 - 200 - 15))

            x += 60
   
    def draw_current_disk(self):

        if not self.current_disk:
            return

        font = pygame.font.SysFont("Verdana", 100)

        value = str(self.current_disk["value"])
        pygame.draw.circle(self.screen, COLOR_MENU_HOVER, (200, HEIGHT // 2 + 40), 70)
        pygame.draw.circle(self.screen, COLOR_GRAY, (200, HEIGHT // 2 + 40), 70, 4)

        label = font.render(value, True, COLOR_GRAY)
        self.screen.blit(label, (200 - label.get_width() // 2, HEIGHT // 2 + 40 - label.get_height() // 2 - 2))

    def game_end_render(self):
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.board_background, (WIDTH // 2 - 475, HEIGHT // 2 - 475))

        if self.players[0] == "red":
            winner = " Joueur Rouge "
        elif self.players[0] == "blue":
            winner = " Joueur Bleu "
        elif self.players[0] == "green":
            winner = " Joueur Vert "
        elif self.players[0] == "yellow":
            winner = " Joueur Jaune "
        text = f"Le{winner}a gagné !"
        font = pygame.font.SysFont("Verdana", 30)
        label = font.render(text, True, COLOR_WHITE)
        self.screen.blit(label, (WIDTH // 2 - label.get_width() // 2, HEIGHT // 2 - 200))

        self.retour_menu = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 100, 300, 100)
        self.draw_button(self.retour_menu, "Revenir au menu", color=COLOR_MENU_HOVER, color_hover=COLOR_MENU)

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if hasattr(self, "leave_button") and self.leave_button.collidepoint(event.pos):
                    self.__init__()
                    return "menu"
                
                if hasattr(self, "nextplayer_button") and self.nextplayer_button.collidepoint(event.pos):
                    self.pass_turn()
                    return True
                if hasattr(self, "disk_button") and self.disk_button.collidepoint(event.pos):
                    self.tirage_disk()
                    return True
                
                if hasattr(self, "disk_auto_button") and self.disk_auto_button.collidepoint(event.pos):
                    self.tirage_auto = not self.tirage_auto
                    return True

                if self.phase == "placement":
                    self.place_pion()
                    
                if hasattr(self, "retour_menu") and self.retour_menu.collidepoint(event.pos):
                    return "menu"
                

                elif self.phase == "jeu":
                    if self.selected is None:
                        self.select_point()
                    else:
                        self.move_selected()

        return True

    def render(self):

        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.board_background, (WIDTH // 2 - 475, HEIGHT // 2 - 475))
        if self.phase == "game_end":
            pygame.time.wait(100)
            self.game_end_render()
            pygame.display.flip()
            return
        self.draw_edges()
        self.draw_points()
        self.draw_valid_moves()
        self.draw_pions()
        self.render_state()
        self.render_menu()
        self.turn_menu()

        pygame.display.flip()

    def run(self):

        running = True

        while running:

            result = self.handle_events()

            if result == "menu":
                return "menu"

            running = result

            self.update_hover()
            self.render()

            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    Game().run()