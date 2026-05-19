import sys
import pygame
import math
from game import Board
from ai import get_ai_move
from ui import (
    init_pygame, get_fonts, get_cell_from_click,
    draw_menu, draw_game, draw_benchmark, Button,
    ACCENT_COLOR, ACCENT_HOVER, BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, GREEN_TEXT
)
from config import HUMAN, AI, EMPTY, SEARCH_DEPTH

def main():
    screen = init_pygame()
    fonts = get_fonts()
    font_body = fonts[2]
    font_header = fonts[1]

    # Game state variables
    game_state = "MENU"
    depth = SEARCH_DEPTH

    # Create two board instances
    board_mm = Board()
    board_ab = Board()

    # Trackers for current step statistics
    stats_mm = {'nodes': 0, 'score': 0, 'time': 0.0}
    stats_ab = {'nodes': 0, 'score': 0, 'time': 0.0}

    # Cumulative session stats for the Benchmark view
    results = {
        'winner': None,
        'mm_nodes': 0,
        'mm_time': 0.0,
        'mm_moves': 0,
        'ab_nodes': 0,
        'ab_time': 0.0,
        'ab_moves': 0
    }

    # Tracking mouse hovers on grid
    hovered_cell_mm = None
    hovered_cell_ab = None

    # Helper function to reset all game variables
    def reset_game():
        nonlocal board_mm, board_ab, stats_mm, stats_ab, results, hovered_cell_mm, hovered_cell_ab
        board_mm = Board()
        board_ab = Board()
        stats_mm = {'nodes': 0, 'score': 0, 'time': 0.0}
        stats_ab = {'nodes': 0, 'score': 0, 'time': 0.0}
        results = {
            'winner': None,
            'mm_nodes': 0,
            'mm_time': 0.0,
            'mm_moves': 0,
            'ab_nodes': 0,
            'ab_time': 0.0,
            'ab_moves': 0
        }
        hovered_cell_mm = None
        hovered_cell_ab = None

    # Construct UI Buttons
    # Menu Screen Buttons
    menu_buttons = [
        Button(425, 380, 250, 50, "PLAY GAME", ACCENT_COLOR, ACCENT_HOVER, TEXT_WHITE, font_header, "PLAY"),
        Button(425, 450, 250, 50, "EXIT", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_header, "EXIT")
    ]

    # Game Screen Buttons
    game_buttons = [
        Button(50, 685, 130, 40, "RESET", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_body, "RESET"),
        Button(200, 685, 130, 40, "UNDO", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_body, "UNDO"),
        
        # Depth Selection Buttons
        Button(760, 30, 35, 30, "1", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D1"),
        Button(805, 30, 35, 30, "2", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D2"),
        Button(850, 30, 35, 30, "3", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D3"),
        Button(895, 30, 35, 30, "4", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D4"),
    ]

    # Benchmark Screen Buttons
    bench_buttons = [
        Button(310, 620, 220, 50, "PLAY AGAIN", ACCENT_COLOR, ACCENT_HOVER, TEXT_WHITE, font_header, "PLAY_AGAIN"),
        Button(570, 620, 220, 50, "MAIN MENU", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_header, "MAIN_MENU")
    ]

    # Helper function to highlight selected depth
    def update_depth_buttons():
        for btn in game_buttons:
            if btn.action_id.startswith("D"):
                d_val = int(btn.action_id[1])
                if d_val == depth:
                    btn.bg_color = ACCENT_COLOR
                    btn.hover_color = ACCENT_COLOR
                else:
                    btn.bg_color = BUTTON_BG
                    btn.hover_color = BUTTON_HOVER

    update_depth_buttons()

    running = True
    clock = pygame.time.Clock()

    while running:
        pos = pygame.mouse.get_pos()

        # Handle Event loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.MOUSEMOTION:
                # Update button hover states based on cursor pos
                if game_state == "MENU":
                    for btn in menu_buttons:
                        btn.check_hover(pos)
                elif game_state == "GAME":
                    for btn in game_buttons:
                        btn.check_hover(pos)
                    # Update grid hover highlighting
                    board_type, cell = get_cell_from_click(pos)
                    if cell:
                        hovered_cell_mm = cell
                        hovered_cell_ab = cell
                    else:
                        hovered_cell_mm = None
                        hovered_cell_ab = None
                elif game_state == "BENCHMARK":
                    for btn in bench_buttons:
                        btn.check_hover(pos)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_state == "MENU":
                    for btn in menu_buttons:
                        if btn.handle_click(pos):
                            if btn.action_id == "PLAY":
                                reset_game()
                                game_state = "GAME"
                            elif btn.action_id == "EXIT":
                                running = False
                                break

                elif game_state == "GAME":
                    # Check UI control button clicks
                    clicked_control = False
                    for btn in game_buttons:
                        if btn.handle_click(pos):
                            clicked_control = True
                            if btn.action_id == "RESET":
                                reset_game()
                            elif btn.action_id == "UNDO":
                                # Undo human move & AI move for both boards
                                board_mm.undo()
                                board_mm.undo()
                                board_ab.undo()
                                board_ab.undo()
                                # Reset metrics from the UI stats panel (not benchmark stats)
                                stats_mm = {'nodes': 0, 'score': 0, 'time': 0.0}
                                stats_ab = {'nodes': 0, 'score': 0, 'time': 0.0}
                            elif btn.action_id.startswith("D"):
                                depth = int(btn.action_id[1])
                                update_depth_buttons()
                            break

                    # If not clicking UI controls, check board clicks
                    if not clicked_control:
                        board_type, cell = get_cell_from_click(pos)
                        if cell:
                            # Verify cell is empty on both boards
                            if board_mm.grid[cell[0], cell[1]] == EMPTY:
                                # 1. Human makes a move
                                board_mm.place(cell, HUMAN)
                                board_ab.place(cell, HUMAN)
                                
                                # Check if human win or draw
                                if board_mm.is_terminal():
                                    results['winner'] = board_mm.check_winner() or EMPTY
                                    game_state = "BENCHMARK"
                                    continue

                                # Draw temporary loading state
                                draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, game_buttons, depth, None, None)
                                
                                # 2. Run AI algorithms
                                # Run Minimax
                                move_mm, score_mm, nodes_mm, time_mm = get_ai_move(board_mm, use_ab=False, depth=depth)
                                # Run Alpha-Beta
                                move_ab, score_ab, nodes_ab, time_ab = get_ai_move(board_ab, use_ab=True, depth=depth)

                                # Apply AI Moves
                                if move_mm:
                                    board_mm.place(move_mm, AI)
                                if move_ab:
                                    board_ab.place(move_ab, AI)

                                # Update step stats panel
                                stats_mm = {'nodes': nodes_mm, 'score': score_mm, 'time': time_mm}
                                stats_ab = {'nodes': nodes_ab, 'score': score_ab, 'time': time_ab}

                                # Accumulate benchmark records
                                results['mm_nodes'] += nodes_mm
                                results['mm_time'] += time_mm
                                results['mm_moves'] += 1
                                
                                results['ab_nodes'] += nodes_ab
                                results['ab_time'] += time_ab
                                results['ab_moves'] += 1

                                # Check terminal state
                                if board_mm.is_terminal():
                                    # Wait a bit so user sees the last AI move before transition
                                    draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, game_buttons, depth, None, None)
                                    pygame.time.wait(1000)
                                    results['winner'] = board_mm.check_winner() or EMPTY
                                    game_state = "BENCHMARK"

                elif game_state == "BENCHMARK":
                    for btn in bench_buttons:
                        if btn.handle_click(pos):
                            if btn.action_id == "PLAY_AGAIN":
                                reset_game()
                                game_state = "GAME"
                            elif btn.action_id == "MAIN_MENU":
                                game_state = "MENU"
                            break

        # Render corresponding game state screens
        if game_state == "MENU":
            draw_menu(screen, menu_buttons)
        elif game_state == "GAME":
            draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, game_buttons, depth, hovered_cell_mm, hovered_cell_ab)
        elif game_state == "BENCHMARK":
            draw_benchmark(screen, results, bench_buttons)

        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
