import pygame
from config import BOARD_SIZE, CELL_SIZE, HUMAN, AI, EMPTY

# Color Palette (Slate Dark Theme)
BG_COLOR = (15, 23, 42)         # slate-900
PANEL_BG = (30, 41, 59)         # slate-800
GRID_COLOR = (51, 65, 85)       # slate-700
GRID_BORDER = (71, 85, 105)     # slate-600
TEXT_WHITE = (241, 245, 249)    # slate-100
TEXT_MUTED = (148, 163, 184)    # slate-400
X_COLOR = (56, 189, 248)        # sky-400 (Cyan/Blue)
O_COLOR = (244, 63, 94)         # rose-500 (Crimson/Rose)
ACCENT_COLOR = (99, 102, 241)   # indigo-500
ACCENT_HOVER = (79, 70, 229)    # indigo-600
BUTTON_BG = (71, 85, 105)       # slate-600
BUTTON_HOVER = (100, 116, 139)  # slate-500
GREEN_TEXT = (34, 197, 94)      # emerald-500

class Button:
    def __init__(self, x, y, width, height, text, bg_color, hover_color, text_color, font, action_id):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = font
        self.action_id = action_id
        self.is_hovered = False

    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.bg_color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        # Add a subtle border
        pygame.draw.rect(screen, GRID_COLOR, self.rect, width=1, border_radius=8)
        
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

    def handle_click(self, pos):
        return self.rect.collidepoint(pos)

def init_pygame():
    pygame.init()
    pygame.font.init()
    # Width = 1100, Height = 750
    screen = pygame.display.set_mode((1100, 750))
    pygame.display.set_caption("Caro AI: Dual-View Comparison Engine")
    return screen

def get_fonts():
    try:
        font_title = pygame.font.SysFont("Segoe UI", 42, bold=True)
        font_header = pygame.font.SysFont("Segoe UI", 24, bold=True)
        font_body = pygame.font.SysFont("Segoe UI", 18)
        font_body_bold = pygame.font.SysFont("Segoe UI", 18, bold=True)
        font_small = pygame.font.SysFont("Segoe UI", 14)
    except Exception:
        font_title = pygame.font.SysFont("Arial", 42, bold=True)
        font_header = pygame.font.SysFont("Arial", 24, bold=True)
        font_body = pygame.font.SysFont("Arial", 18)
        font_body_bold = pygame.font.SysFont("Arial", 18, bold=True)
        font_small = pygame.font.SysFont("Arial", 14)
    return font_title, font_header, font_body, font_body_bold, font_small

def get_cell_from_click(pos):
    x, y = pos
    # Left board rect: 50 <= x < 50 + 450, 100 <= y < 100 + 450
    if 50 <= x < 50 + 450 and 100 <= y < 100 + 450:
        row = (y - 100) // CELL_SIZE
        col = (x - 50) // CELL_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return "MM", (row, col)
    # Right board rect: 600 <= x < 600 + 450, 100 <= y < 100 + 450
    elif 600 <= x < 600 + 450 and 100 <= y < 100 + 450:
        row = (y - 100) // CELL_SIZE
        col = (x - 600) // CELL_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return "AB", (row, col)
    return None, None

def draw_single_board(screen, board, start_x, start_y, hovered_cell):
    # Draw board container panel
    board_rect = pygame.Rect(start_x - 10, start_y - 10, BOARD_SIZE * CELL_SIZE + 20, BOARD_SIZE * CELL_SIZE + 20)
    pygame.draw.rect(screen, PANEL_BG, board_rect, border_radius=12)
    pygame.draw.rect(screen, GRID_BORDER, board_rect, width=2, border_radius=12)

    # Highlight hovered cell
    if hovered_cell:
        r, c = hovered_cell
        cell_rect = pygame.Rect(start_x + c * CELL_SIZE, start_y + r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, (51, 65, 85, 100), cell_rect)

    # Draw grid lines
    for i in range(BOARD_SIZE + 1):
        # Horizontal lines
        pygame.draw.line(screen, GRID_COLOR, 
                         (start_x, start_y + i * CELL_SIZE), 
                         (start_x + BOARD_SIZE * CELL_SIZE, start_y + i * CELL_SIZE), 1)
        # Vertical lines
        pygame.draw.line(screen, GRID_COLOR, 
                         (start_x + i * CELL_SIZE, start_y), 
                         (start_x + i * CELL_SIZE, start_y + BOARD_SIZE * CELL_SIZE), 1)

    # Draw pieces
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = board.grid[r, c]
            center = (start_x + c * CELL_SIZE + CELL_SIZE // 2, start_y + r * CELL_SIZE + CELL_SIZE // 2)
            if piece == HUMAN:
                # Draw X
                offset = CELL_SIZE // 4
                pygame.draw.line(screen, X_COLOR, (center[0] - offset, center[1] - offset), (center[0] + offset, center[1] + offset), 4)
                pygame.draw.line(screen, X_COLOR, (center[0] + offset, center[1] - offset), (center[0] - offset, center[1] + offset), 4)
            elif piece == AI:
                # Draw O
                radius = CELL_SIZE // 4
                pygame.draw.circle(screen, O_COLOR, center, radius, 4)

def draw_menu(screen, buttons):
    screen.fill(BG_COLOR)
    fonts = get_fonts()
    
    # Title
    title_surf = fonts[0].render("CARO DUAL-AI ENGINE", True, TEXT_WHITE)
    title_rect = title_surf.get_rect(center=(550, 220))
    screen.blit(title_surf, title_rect)
    
    # Subtitle
    sub_surf = fonts[2].render("Real-Time Comparison: Minimax vs. Alpha-Beta Pruning", True, TEXT_MUTED)
    sub_rect = sub_surf.get_rect(center=(550, 280))
    screen.blit(sub_surf, sub_rect)

    # Decorative line
    pygame.draw.line(screen, ACCENT_COLOR, (400, 310), (700, 310), 3)

    # Draw buttons
    for btn in buttons:
        btn.draw(screen)

    pygame.display.flip()

def draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, buttons, current_depth, hovered_cell_mm, hovered_cell_ab):
    screen.fill(BG_COLOR)
    fonts = get_fonts()

    # Draw Title Header
    header_surf = fonts[1].render("CARO DUAL-AI VIEW", True, TEXT_WHITE)
    screen.blit(header_surf, (50, 30))
    
    desc_surf = fonts[4].render("Synchronized Real-Time Move Comparison", True, TEXT_MUTED)
    screen.blit(desc_surf, (50, 60))

    # Draw Boards
    draw_single_board(screen, board_mm, 50, 100, hovered_cell_mm)
    draw_single_board(screen, board_ab, 600, 100, hovered_cell_ab)

    # Draw Board Labels
    lbl_mm = fonts[1].render("MINIMAX ALGORITHM", True, X_COLOR)
    screen.blit(lbl_mm, (50, 570))

    lbl_ab = fonts[1].render("ALPHA-BETA PRUNING", True, O_COLOR)
    screen.blit(lbl_ab, (600, 570))

    # Draw Statistics Cards
    # Minimax stats
    mm_panel = pygame.Rect(50, 610, 450, 60)
    pygame.draw.rect(screen, PANEL_BG, mm_panel, border_radius=8)
    pygame.draw.rect(screen, GRID_COLOR, mm_panel, width=1, border_radius=8)
    
    txt_nodes_mm = fonts[2].render(f"Nodes: {stats_mm['nodes']:,}", True, TEXT_WHITE)
    txt_time_mm = fonts[2].render(f"Time: {stats_mm['time']*1000:.1f} ms", True, TEXT_WHITE)
    txt_score_mm = fonts[2].render(f"Score: {stats_mm['score']}", True, TEXT_WHITE)
    
    screen.blit(txt_nodes_mm, (65, 627))
    screen.blit(txt_time_mm, (220, 627))
    screen.blit(txt_score_mm, (390, 627))

    # Alpha-Beta stats
    ab_panel = pygame.Rect(600, 610, 450, 60)
    pygame.draw.rect(screen, PANEL_BG, ab_panel, border_radius=8)
    pygame.draw.rect(screen, GRID_COLOR, ab_panel, width=1, border_radius=8)
    
    txt_nodes_ab = fonts[2].render(f"Nodes: {stats_ab['nodes']:,}", True, TEXT_WHITE)
    txt_time_ab = fonts[2].render(f"Time: {stats_ab['time']*1000:.1f} ms", True, TEXT_WHITE)
    txt_score_ab = fonts[2].render(f"Score: {stats_ab['score']}", True, TEXT_WHITE)
    
    screen.blit(txt_nodes_ab, (615, 627))
    screen.blit(txt_time_ab, (770, 627))
    screen.blit(txt_score_ab, (940, 627))

    # Draw Controls Area
    # Depth indicator
    depth_lbl = fonts[3].render(f"Search Depth: {current_depth}", True, TEXT_WHITE)
    screen.blit(depth_lbl, (600, 35))

    # Draw buttons
    for btn in buttons:
        btn.draw(screen)

    pygame.display.flip()

def draw_benchmark(screen, results, buttons):
    screen.fill(BG_COLOR)
    fonts = get_fonts()

    # Title
    winner_text = "MATCH TERMINATED!"
    if results['winner'] == HUMAN:
        winner_text = "CONGRATULATIONS! HUMAN WINS"
    elif results['winner'] == AI:
        winner_text = "GAME OVER! AI WINS"
    elif results['winner'] == EMPTY:
        winner_text = "DRAW MATCH!"
        
    winner_surf = fonts[0].render(winner_text, True, GREEN_TEXT if results['winner'] == HUMAN else O_COLOR)
    winner_rect = winner_surf.get_rect(center=(550, 100))
    screen.blit(winner_surf, winner_rect)

    # Subtitle
    sub_surf = fonts[1].render("EVALUATION & BENCHMARK COMPARISON", True, TEXT_WHITE)
    sub_rect = sub_surf.get_rect(center=(550, 170))
    screen.blit(sub_surf, sub_rect)

    # Table Container
    table_rect = pygame.Rect(200, 220, 700, 360)
    pygame.draw.rect(screen, PANEL_BG, table_rect, border_radius=12)
    pygame.draw.rect(screen, GRID_BORDER, table_rect, width=2, border_radius=12)

    # Table Header
    pygame.draw.rect(screen, GRID_COLOR, (200, 220, 700, 50), border_top_left_radius=12, border_top_right_radius=12)
    
    header_metric = fonts[3].render("Performance Metric", True, TEXT_WHITE)
    header_mm = fonts[3].render("Minimax", True, X_COLOR)
    header_ab = fonts[3].render("Alpha-Beta", True, O_COLOR)
    
    screen.blit(header_metric, (230, 232))
    screen.blit(header_mm, (530, 232))
    screen.blit(header_ab, (730, 232))

    # Calculate statistics
    avg_time_mm = results['mm_time'] / max(1, results['mm_moves'])
    avg_time_ab = results['ab_time'] / max(1, results['ab_moves'])
    
    nodes_reduction = 0
    if results['mm_nodes'] > 0:
        nodes_reduction = ((results['mm_nodes'] - results['ab_nodes']) / results['mm_nodes']) * 100

    # Table Rows
    rows = [
        ("Total Placed Moves", f"{results['mm_moves']}", f"{results['ab_moves']}"),
        ("Total Visited Nodes", f"{results['mm_nodes']:,}", f"{results['ab_nodes']:,}"),
        ("Average Step Latency", f"{avg_time_mm*1000:.1f} ms", f"{avg_time_ab*1000:.1f} ms"),
        ("Accumulated Time", f"{results['mm_time']:.2f} s", f"{results['ab_time']:.2f} s"),
        ("Search Space Reduction", "0.0%", f"{nodes_reduction:.2f}%")
    ]

    for idx, (metric, mm_val, ab_val) in enumerate(rows):
        y_pos = 270 + idx * 50
        # Draw alternate background for rows
        if idx % 2 == 1:
            pygame.draw.rect(screen, (23, 37, 84, 50), (201, y_pos, 698, 50))
        # Draw line separator
        pygame.draw.line(screen, GRID_COLOR, (200, y_pos + 50), (900, y_pos + 50), 1)
        
        m_surf = fonts[2].render(metric, True, TEXT_MUTED if idx == 4 else TEXT_WHITE)
        mm_surf = fonts[2].render(mm_val, True, TEXT_WHITE)
        ab_surf = fonts[2].render(ab_val, True, GREEN_TEXT if idx == 4 else TEXT_WHITE)
        
        screen.blit(m_surf, (230, y_pos + 12))
        screen.blit(mm_surf, (530, y_pos + 12))
        screen.blit(ab_surf, (730, y_pos + 12))

    # Draw buttons
    for btn in buttons:
        btn.draw(screen)

    pygame.display.flip()
