import pygame
import math

WIDTH, HEIGHT = 1920, 1080
SIZE = 60
RADIUS = 4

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
                    return False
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
                pygame.draw.circle(self.screen, (255, 255, 255), (px, py), size)

    def draw_button(self, rect, text):
        mouse = pygame.mouse.get_pos()
        self.WHITE = (255, 255, 255)
        self.GRAY = (180, 180, 180)
        self.DARK_GRAY = (77, 72, 71)
        self.font_button = pygame.font.SysFont("arial", 30)

        color = self.DARK_GRAY
        if rect.collidepoint(mouse):
            color = self.GRAY

        pygame.draw.rect(self.screen, color, rect)

        label = self.font_button.render(text, True, self.WHITE)
        self.screen.blit(label, (
            rect.x + (rect.width - label.get_width()) // 2,
            rect.y + (rect.height - label.get_height()) // 2
        ))

    def render_item(self):
        self.leave_button = pygame.Rect(50, 50, 100, 100)
        self.draw_button(self.leave_button, "Quittez")
        

    def render_state(self):
        if self.phase == "placement":
            if self.current_player == 0:
                self.phasetext = "Placement : Joueur rouge"
            elif self.current_player == 1:
                self.phasetext = "Placement : Joueur bleu"
            elif self.current_player == 2:
                self.phasetext = "Placement : Joueur vert"
            elif self.current_player == 3:
                self.phasetext = "Placement : Joueur jaune"
        elif self.phase == "jeu":
            if self.current_player == 0:
                self.phasetext = "Au tour du joueur rouge"
            elif self.current_player == 1:
                self.phasetext = "Au tour du joueur bleu"
            elif self.current_player == 2:
                self.phasetext = "Au tour du joueur vert"
            elif self.current_player == 3:
                self.phasetext = "Au tour du joueur jaune"
        elif self.phase == "game_end":
            self.phasetext = "Fin du jeu"
        self.font_title = pygame.font.SysFont("arial", 50)

        self.state_info = self.font_title.render(str(self.phasetext), True, self.WHITE)
        self.screen.blit(self.state_info, (200,100))

    def draw_pions(self):

        color_map = {
            "red": (200, 50, 50),
            "blue": (80, 120, 255),
            "green": (60, 200, 80),
            "yellow": (230, 220, 70)
        }

        for p in self.points:

            if p.pion is not None:

                x, y = self.axial_to_pixel(p.q, p.r, SIZE)
                x, y = self.rotate_90(x, y, self.rotation)

                px = int(self.center_x + x)
                py = int(self.center_y + y)

                pygame.draw.circle(self.screen, color_map[p.pion], (px, py), 15)

    def render(self):

        self.screen.fill((20, 20, 30))

        self.draw_edges()
        self.draw_points()
        self.draw_valid_moves()
        self.draw_pions()
        self.render_item()
        self.render_state()

        pygame.display.flip()

    def run(self):

        running = True

        while running:

            running = self.handle_events()

            self.update_hover()

            self.render()

            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    Game().run()