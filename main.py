import pygame
import random
import sys

pygame.init()

CELL_SIZE = 40
GRID_SIZE = 8
GRID_WIDTH = CELL_SIZE * GRID_SIZE
INFO_HEIGHT = 180
SCREEN_WIDTH = GRID_WIDTH + 40
SCREEN_HEIGHT = GRID_WIDTH + INFO_HEIGHT + 40

BLACK = (18, 18, 28)
GRID_BG = (42, 42, 62)
GRID_LINE = (58, 58, 82)
TEXT_COLOR = (235, 235, 245)

COLORS = [
    (255, 70, 70),
    (70, 130, 255),
    (80, 220, 100),
    (255, 200, 50),
    (200, 80, 255),
    (255, 140, 50),
    (50, 220, 220),
]

SHAPES = [
    [(0, 0)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3)],
    [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
    [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)],
    [(0, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1)],
    [(0, 0), (0, 1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (2, 1)],
    [(1, 0), (1, 1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (0, 1), (1, 1), (0, 2)],
    [(1, 0), (2, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (1, 1)],
    [(0, 0), (0, 1), (1, 0)],
]


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


class Piece:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.x = 0
        self.y = 0
        self.dragging = False
        self.offset_x = 0
        self.offset_y = 0

    def width(self):
        return max(p[0] for p in self.shape) + 1

    def height(self):
        return max(p[1] for p in self.shape) + 1


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Block Blast")
        self.clock = pygame.time.Clock()
        try:
            self.font = pygame.font.SysFont(None, 28, bold=True)
            self.big_font = pygame.font.SysFont(None, 44, bold=True)
        except Exception:
            self.font = pygame.font.Font(None, 28)
            self.big_font = pygame.font.Font(None, 44)
        self.reset()

    def reset(self):
        self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.score = 0
        self.pieces = []
        self.generate_pieces()
        self.game_over = False
        self.particles = []
        self.combo = 0

    def generate_pieces(self):
        self.pieces = []
        for i in range(3):
            shape = random.choice(SHAPES)
            color = random.choice(COLORS)
            piece = Piece(shape, color)
            self.position_piece(piece, i)
            self.pieces.append(piece)

    def position_piece(self, piece, slot):
        slot_width = GRID_WIDTH // 3
        pw = piece.width() * CELL_SIZE
        piece.x = 20 + slot * slot_width + (slot_width - pw) // 2
        piece.y = GRID_WIDTH + 40 + 60

    def get_grid_origin(self):
        return (20, 20)

    def can_place(self, piece, grid_col, grid_row):
        for (dc, dr) in piece.shape:
            c = grid_col + dc
            r = grid_row + dr
            if c < 0 or c >= GRID_SIZE or r < 0 or r >= GRID_SIZE:
                return False
            if self.grid[r][c] is not None:
                return False
        return True

    def place_piece(self, piece, grid_col, grid_row):
        count = len(piece.shape)
        for (dc, dr) in piece.shape:
            c = grid_col + dc
            r = grid_row + dr
            self.grid[r][c] = piece.color
        self.score += count * 2 + 5

    def clear_lines(self):
        cleared_rows = []
        cleared_cols = []
        for r in range(GRID_SIZE):
            if all(self.grid[r][c] is not None for c in range(GRID_SIZE)):
                cleared_rows.append(r)
        for c in range(GRID_SIZE):
            if all(self.grid[r][c] is not None for r in range(GRID_SIZE)):
                cleared_cols.append(c)

        total = len(cleared_rows) + len(cleared_cols)
        origin_x, origin_y = self.get_grid_origin()

        for r in cleared_rows:
            for c in range(GRID_SIZE):
                color = self.grid[r][c]
                if color:
                    self.add_particles(origin_x + c * CELL_SIZE + CELL_SIZE // 2,
                                       origin_y + r * CELL_SIZE + CELL_SIZE // 2, color)
        for c in cleared_cols:
            for r in range(GRID_SIZE):
                color = self.grid[r][c]
                if color:
                    self.add_particles(origin_x + c * CELL_SIZE + CELL_SIZE // 2,
                                       origin_y + r * CELL_SIZE + CELL_SIZE // 2, color)

        for r in cleared_rows:
            for c in range(GRID_SIZE):
                self.grid[r][c] = None
        for c in cleared_cols:
            for r in range(GRID_SIZE):
                self.grid[r][c] = None

        if total > 0:
            self.combo += 1
            self.score += total * total * 10 * self.combo
        else:
            self.combo = 0

    def add_particles(self, x, y, color):
        for _ in range(8):
            self.particles.append({
                'x': x, 'y': y,
                'vx': random.uniform(-4, 4),
                'vy': random.uniform(-4, 1),
                'life': random.randint(20, 45),
                'color': color,
                'size': random.randint(3, 8)
            })

    def update_particles(self):
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.35
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)

    def can_piece_be_placed_anywhere(self, piece):
        for r in range(GRID_SIZE - piece.height() + 1):
            for c in range(GRID_SIZE - piece.width() + 1):
                if self.can_place(piece, c, r):
                    return True
        return False

    def check_game_over(self):
        for piece in self.pieces:
            if piece is not None and self.can_piece_be_placed_anywhere(piece):
                return False
        return True

    def draw(self):
        self.screen.fill(BLACK)
        origin_x, origin_y = self.get_grid_origin()

        pygame.draw.rect(self.screen, GRID_BG,
                         (origin_x - 4, origin_y - 4, GRID_WIDTH + 8, GRID_WIDTH + 8),
                         border_radius=12)

        for i in range(GRID_SIZE + 1):
            pygame.draw.line(self.screen, GRID_LINE,
                             (origin_x + i * CELL_SIZE, origin_y),
                             (origin_x + i * CELL_SIZE, origin_y + GRID_WIDTH), 1)
            pygame.draw.line(self.screen, GRID_LINE,
                             (origin_x, origin_y + i * CELL_SIZE),
                             (origin_x + GRID_WIDTH, origin_y + i * CELL_SIZE), 1)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                color = self.grid[r][c]
                if color:
                    self.draw_block(origin_x + c * CELL_SIZE, origin_y + r * CELL_SIZE, color)

        for piece in self.pieces:
            if piece is not None and piece.dragging:
                px = piece.x
                py = piece.y
                grid_col = round((px - origin_x) / CELL_SIZE)
                grid_row = round((py - origin_y) / CELL_SIZE)

                if 0 <= grid_col <= GRID_SIZE and 0 <= grid_row <= GRID_SIZE:
                    if self.can_place(piece, grid_col, grid_row):
                        for (dc, dr) in piece.shape:
                            gc = grid_col + dc
                            gr = grid_row + dr
                            if 0 <= gc < GRID_SIZE and 0 <= gr < GRID_SIZE:
                                ghost = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4), pygame.SRCALPHA)
                                pygame.draw.rect(ghost, (*piece.color, 110),
                                                 (0, 0, CELL_SIZE - 4, CELL_SIZE - 4),
                                                 border_radius=7)
                                self.screen.blit(ghost, (origin_x + gc * CELL_SIZE + 2,
                                                         origin_y + gr * CELL_SIZE + 2))
                        self.draw_line_preview(grid_col, grid_row, piece)

        for piece in self.pieces:
            if piece is not None and not piece.dragging:
                self.draw_piece(piece)

        for piece in self.pieces:
            if piece is not None and piece.dragging:
                self.draw_piece(piece, lift=True)

        for p in self.particles:
            alpha = min(255, p['life'] * 6)
            s = pygame.Surface((p['size'] * 2, p['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['color'], alpha), (p['size'], p['size']), p['size'])
            self.screen.blit(s, (p['x'] - p['size'], p['y'] - p['size']))

        score_text = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (20, GRID_WIDTH + 30))

        if self.combo > 1:
            combo_text = self.font.render(f"Combo x{self.combo}", True, (255, 220, 100))
            self.screen.blit(combo_text, (SCREEN_WIDTH - 180, GRID_WIDTH + 30))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            go_text = self.big_font.render("GAME OVER", True, (255, 80, 80))
            self.screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2,
                                       SCREEN_HEIGHT // 2 - 60))
            sc_text = self.font.render(f"Final Score: {self.score}", True, (255, 255, 255))
            self.screen.blit(sc_text, (SCREEN_WIDTH // 2 - sc_text.get_width() // 2,
                                       SCREEN_HEIGHT // 2))
            r_text = self.font.render("Tap to Restart", True, TEXT_COLOR)
            self.screen.blit(r_text, (SCREEN_WIDTH // 2 - r_text.get_width() // 2,
                                      SCREEN_HEIGHT // 2 + 50))

        pygame.display.flip()

    def draw_line_preview(self, grid_col, grid_row, piece):
        temp = [row[:] for row in self.grid]
        for (dc, dr) in piece.shape:
            c = grid_col + dc
            r = grid_row + dr
            if 0 <= c < GRID_SIZE and 0 <= r < GRID_SIZE:
                temp[r][c] = piece.color

        origin_x, origin_y = self.get_grid_origin()
        for r in range(GRID_SIZE):
            if all(temp[r][c] is not None for c in range(GRID_SIZE)):
                s = pygame.Surface((GRID_WIDTH, CELL_SIZE), pygame.SRCALPHA)
                s.fill((255, 255, 255, 70))
                self.screen.blit(s, (origin_x, origin_y + r * CELL_SIZE))
        for c in range(GRID_SIZE):
            if all(temp[r][c] is not None for r in range(GRID_SIZE)):
                s = pygame.Surface((CELL_SIZE, GRID_WIDTH), pygame.SRCALPHA)
                s.fill((255, 255, 255, 70))
                self.screen.blit(s, (origin_x + c * CELL_SIZE, origin_y))

    def draw_block(self, x, y, color):
        rect = pygame.Rect(x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        highlight = shade(color, 1.35)
        pygame.draw.rect(self.screen, highlight,
                         (x + 4, y + 4, CELL_SIZE - 8, 7), border_radius=4)
        shadow = shade(color, 0.72)
        pygame.draw.rect(self.screen, shadow,
                         (x + 4, y + CELL_SIZE - 9, CELL_SIZE - 8, 5), border_radius=3)
        pygame.draw.rect(self.screen, shade(color, 1.15),
                         rect, 1, border_radius=8)

    def draw_piece(self, piece, lift=False):
        for (dc, dr) in piece.shape:
            bx = piece.x + dc * CELL_SIZE
            by = piece.y + dr * CELL_SIZE
            if lift:
                s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                pygame.draw.rect(s, (0, 0, 0, 70), (4, 6, CELL_SIZE - 4, CELL_SIZE - 4),
                                 border_radius=8)
                self.screen.blit(s, (bx, by))
            self.draw_block(bx, by, piece.color)

    def find_piece_at(self, pos):
        mx, my = pos
        for piece in reversed(self.pieces):
            if piece is None:
                continue
            for (dc, dr) in piece.shape:
                bx = piece.x + dc * CELL_SIZE
                by = piece.y + dr * CELL_SIZE
                if bx <= mx <= bx + CELL_SIZE and by <= my <= by + CELL_SIZE:
                    return piece
        return None

    def start_drag(self, pos):
        mx, my = pos
        piece = self.find_piece_at(pos)
        if piece:
            piece.dragging = True
            piece.offset_x = mx - piece.x
            piece.offset_y = my - piece.y
            self.pieces.remove(piece)
            self.pieces.append(piece)
            return True
        return False

    def update_drag(self, pos):
        mx, my = pos
        for piece in self.pieces:
            if piece is not None and piece.dragging:
                piece.x = mx - piece.offset_x
                piece.y = my - piece.offset_y

    def end_drag(self, pos):
        mx, my = pos
        origin_x, origin_y = self.get_grid_origin()
        for piece in self.pieces:
            if piece is not None and piece.dragging:
                piece.dragging = False
                px = mx - piece.offset_x
                py = my - piece.offset_y
                grid_col = round((px - origin_x) / CELL_SIZE)
                grid_row = round((py - origin_y) / CELL_SIZE)
                if (0 <= grid_col <= GRID_SIZE - piece.width() and
                        0 <= grid_row <= GRID_SIZE - piece.height() and
                        self.can_place(piece, grid_col, grid_row)):
                    self.place_piece(piece, grid_col, grid_row)
                    self.pieces.remove(piece)
                    self.pieces.append(None)
                    self.clear_lines()
                    if all(p is None for p in self.pieces):
                        self.pieces = []
                        self.combo = 0
                        self.generate_pieces()
                    if self.check_game_over():
                        self.game_over = True
                else:
                    idx = self.pieces.index(piece)
                    self.position_piece(piece, idx)
                return

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.FINGERDOWN:
                    x = int(event.x * SCREEN_WIDTH)
                    y = int(event.y * SCREEN_HEIGHT)
                    if self.game_over:
                        self.reset()
                    else:
                        self.start_drag((x, y))
                elif event.type == pygame.FINGERMOTION:
                    x = int(event.x * SCREEN_WIDTH)
                    y = int(event.y * SCREEN_HEIGHT)
                    self.update_drag((x, y))
                elif event.type == pygame.FINGERUP:
                    x = int(event.x * SCREEN_WIDTH)
                    y = int(event.y * SCREEN_HEIGHT)
                    self.end_drag((x, y))

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.game_over:
                        self.reset()
                    else:
                        self.start_drag(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    self.update_drag(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.end_drag(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset()

            self.update_particles()
            self.draw()
            self.clock.tick(60)


if __name__ == "__main__":
    game = Game()
    game.run()
