import pygame
import math

WIDTH, HEIGHT = 1920, 1080
SIZE = 60
RADIUS = 4
COLOR_RED = (200, 50, 50)
COLOR_BLUE = (80, 120, 255)
COLOR_GREEN = (60, 200, 80)
COLOR_YELLOW = (230, 220, 70)
COLOR_BACKGROUND = (20, 20, 30)
COLOR_WHITE = (240, 240, 255)
COLOR_GRAY = (180, 180, 180)
COLOR_DARK_GRAY = (77, 72, 71)
COLOR_MENU = (32, 35, 57)
COLOR_BROWN = (94, 48, 35)
COLOR_MENU_HOVER = (50, 55, 80)
COLOR_TEST = (10, 10, 20)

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
        self.board_background = pygame.transform.scale(self.board_background, (1000, 1000))


        self.center_x = WIDTH // 2
        self.center_y = HEIGHT // 2

        self.rotation = 0
        self.selected = None

        self.hovered = None
        self.valid_moves = []

        self.points = self.hex_shape(RADIUS)
        self.point_set = {(p.q, p.r) for p in self.points}

        self.nb_players = 2

        self.all_players = ["red", "blue", "green", "yellow"]
        self.players = self.all_players[:self.nb_players]

        self.current_player = 0

        self.pions_per_player = 10

        self.pions_to_place = {
            player: self.pions_per_player for player in self.players
        }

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

        self.apply_config(self.config_lvl1)

        self.directions = [
            (1, 0), (1, -1), (0, -1),
            (-1, 0), (-1, 1), (0, 1)
        ]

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
        
    def apply_config(self, config):

        for p in self.points:
            p.category = config.get((p.q, p.r), "normal")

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

    def compute_valid_moves(self, point):

        moves = []

        for dq, dr in self.directions:

            nq, nr = point.q + dq, point.r + dr

            for p in self.points:

                if p.q == nq and p.r == nr:

                    if p.pion is None:
                        moves.append(p)

        return moves

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.leave_button.collidepoint(event.pos):
                    return "menu"
                if self.phase == "placement":
                    self.place_pion()

                elif self.phase == "jeu":

                    if self.selected is None:
                        self.select_point()
                    else:
                        self.move_selected()

        return True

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

        if self.hovered is None:
            return

        player = self.players[self.current_player]

        if self.hovered.pion != player:
            return

        self.selected = self.hovered
        self.valid_moves = self.compute_valid_moves(self.selected)

    def move_selected(self):

        if self.selected is None or self.hovered is None:
            return

        if self.hovered not in self.valid_moves:
            return

        self.hovered.pion = self.selected.pion
        self.selected.pion = None

        self.selected = None
        self.valid_moves = []

        self.current_player = (self.current_player + 1) % len(self.players)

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

            if p == self.selected:
                color = (255, 220, 100)

            pygame.draw.circle(self.screen, color, (px, py), size)

            if p == self.hovered:
                pygame.draw.circle(self.screen, COLOR_WHITE, (px, py), size)

    def draw_button(self, rect, text):
        mouse = pygame.mouse.get_pos()
        self.font_button = pygame.font.SysFont("Verdana", 30)

        color = COLOR_MENU
        if rect.collidepoint(mouse):
            color = COLOR_MENU_HOVER

        pygame.draw.rect(self.screen, color, rect, border_radius=15)

        label = self.font_button.render(text, True, COLOR_WHITE)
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
        pygame.draw.circle(self.screen, COLOR_BACKGROUND, (75, 75), 50, 10)


        pygame.draw.polygon(self.screen, COLOR_MENU, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + 150, largeur), (WIDTH, largeur)])
        pygame.draw.circle(self.screen, COLOR_BLUE, (WIDTH - 75, 75), 50)
        pygame.draw.circle(self.screen, COLOR_BACKGROUND, (WIDTH - 75, 75), 50, 10)

        if self.nb_players >= 3:

            pygame.draw.polygon(self.screen, COLOR_MENU, [(0, HEIGHT), (length, HEIGHT), (length-150, HEIGHT-largeur), (0, HEIGHT-largeur)])
            pygame.draw.circle(self.screen, COLOR_GREEN, (75, HEIGHT - 75), 50)
            pygame.draw.circle(self.screen, COLOR_BACKGROUND, (75, HEIGHT - 75), 50, 10)
            if self.nb_players == 4:

                pygame.draw.polygon(self.screen, COLOR_MENU, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + 150, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])
                pygame.draw.circle(self.screen, COLOR_YELLOW, (WIDTH - 75, HEIGHT - 75), 50)
                pygame.draw.circle(self.screen, COLOR_BACKGROUND, (WIDTH - 75, HEIGHT - 75), 50, 10)


    def render_state(self):
        length = 620
        largeur = 160
        diff = 160
        pygame.draw.polygon(self.screen, COLOR_TEST, [(0, 0), (length, 0), (length-160, largeur), (0, largeur)])
        pygame.draw.polygon(self.screen, COLOR_TEST, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + 160, largeur), (WIDTH, largeur)])
        if self.nb_players >= 3:
            pygame.draw.polygon(self.screen, COLOR_TEST, [(0, HEIGHT), (length, HEIGHT), (length-160, HEIGHT-largeur), (0, HEIGHT-largeur)])
            if self.nb_players == 4:
                pygame.draw.polygon(self.screen, COLOR_TEST, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + 160, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])

        if self.current_player == 0:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(0, 0), (length, 0), (length-diff, largeur), (0, largeur)])
        elif self.current_player == 1:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(WIDTH, 0), (WIDTH - length, 0), (WIDTH - length + diff, largeur), (WIDTH, largeur)])
        elif self.current_player == 2:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(0, HEIGHT), (length, HEIGHT), (length-diff, HEIGHT-largeur), (0, HEIGHT-largeur)])
        elif self.current_player == 3:
            pygame.draw.polygon(self.screen, COLOR_WHITE, [(WIDTH, HEIGHT), (WIDTH - length, HEIGHT), (WIDTH - length + diff, HEIGHT-largeur), (WIDTH, HEIGHT-largeur)])
        if self.phase == "placement":
            self.phasetext = "Phase de placement"
        elif self.phase == "jeu":
            self.phasetext = "Phase de jeu"
        elif self.phase == "game_end":
            self.phasetext = "Fin du jeu"
        self.font_title = pygame.font.SysFont("Verdana", 50)

        self.state_info = self.font_title.render(str(self.phasetext), True, COLOR_WHITE)
        self.screen.blit(self.state_info, ((WIDTH - self.state_info.get_width()) // 2, 15))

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

    def render(self):

        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.board_background, (WIDTH // 2 - 500, HEIGHT // 2 - 500))
        self.draw_edges()
        self.draw_points()
        self.draw_valid_moves()
        self.draw_pions()
        self.render_state()
        self.render_menu()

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