import sys
import os
import time
import pygame
import math
from game import Board
from ai import get_ai_move
from ui import (
    init_pygame, get_fonts, get_cell_from_click,
    draw_menu, draw_game, draw_benchmark, Button,
    ACCENT_COLOR, ACCENT_HOVER, BUTTON_BG, BUTTON_HOVER, TEXT_WHITE
)
from config import HUMAN, AI, EMPTY, SEARCH_DEPTH

def main():
    screen = init_pygame()
    fonts = get_fonts()
    font_body = fonts[2]
    font_header = fonts[1]

    game_state = "MENU"
    depth = SEARCH_DEPTH
    ai_turn_pending = False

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

    def reset_game():
        nonlocal board_mm, board_ab, stats_mm, stats_ab, results, hovered_cell_mm, hovered_cell_ab, ai_turn_pending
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
        ai_turn_pending = False

    menu_buttons = [
        Button(425, 380, 250, 50, "PLAY GAME", ACCENT_COLOR, ACCENT_HOVER, TEXT_WHITE, font_header, "PLAY"),
        Button(425, 450, 250, 50, "EXIT", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_header, "EXIT")
    ]

    game_buttons = [
        Button(50, 685, 130, 40, "RESET", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_body, "RESET"),
        Button(200, 685, 130, 40, "UNDO", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_body, "UNDO"),
        Button(350, 685, 130, 40, "AI MOVE", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_body, "AI_MOVE"),
        
        Button(760, 30, 35, 30, "1", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D1"),
        Button(805, 30, 35, 30, "2", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D2"),
        Button(850, 30, 35, 30, "3", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D3"),
        Button(895, 30, 35, 30, "4", BUTTON_BG, ACCENT_COLOR, TEXT_WHITE, font_body, "D4"),
    ]

    bench_buttons = [
        Button(310, 620, 220, 50, "PLAY AGAIN", ACCENT_COLOR, ACCENT_HOVER, TEXT_WHITE, font_header, "PLAY_AGAIN"),
        Button(570, 620, 220, 50, "MAIN MENU", BUTTON_BG, BUTTON_HOVER, TEXT_WHITE, font_header, "MAIN_MENU")
    ]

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

        for btn in game_buttons:
            if btn.action_id == "AI_MOVE":
                if ai_turn_pending:
                    btn.bg_color = (34, 197, 94)
                    btn.hover_color = (22, 163, 74)
                else:
                    btn.bg_color = BUTTON_BG
                    btn.hover_color = BUTTON_HOVER

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    os.makedirs("screenshots", exist_ok=True)
                    filename = f"screenshots/screenshot_{int(time.time())}.png"
                    pygame.image.save(screen, filename)
                    print(f"Captured screenshot: {filename}")

            elif event.type == pygame.MOUSEMOTION:
                if game_state == "MENU":
                    for btn in menu_buttons:
                        btn.check_hover(pos)
                elif game_state == "GAME":
                    for btn in game_buttons:
                        btn.check_hover(pos)
                    if not ai_turn_pending:
                        board_type, cell = get_cell_from_click(pos)
                        if cell:
                            hovered_cell_mm = cell
                            hovered_cell_ab = cell
                        else:
                            hovered_cell_mm = None
                            hovered_cell_ab = None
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
                    clicked_control = False
                    for btn in game_buttons:
                        if btn.handle_click(pos):
                            clicked_control = True
                            if btn.action_id == "RESET":
                                reset_game()
                            elif btn.action_id == "UNDO":
                                if ai_turn_pending:
                                    board_mm.undo()
                                    board_ab.undo()
                                    ai_turn_pending = False
                                else:
                                    board_mm.undo()
                                    board_mm.undo()
                                    board_ab.undo()
                                    board_ab.undo()
                                stats_mm = {'nodes': 0, 'score': 0, 'time': 0.0}
                                stats_ab = {'nodes': 0, 'score': 0, 'time': 0.0}
                            elif btn.action_id == "AI_MOVE":
                                if ai_turn_pending:
                                    draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, game_buttons, depth, None, None)
                                    
                                    move_mm, score_mm, nodes_mm, time_mm = get_ai_move(board_mm, use_ab=False, depth=depth)
                                    move_ab, score_ab, nodes_ab, time_ab = get_ai_move(board_ab, use_ab=True, depth=depth)

                                    if move_mm:
                                        board_mm.place(move_mm, AI)
                                    if move_ab:
                                        board_ab.place(move_ab, AI)

                                    stats_mm = {'nodes': nodes_mm, 'score': score_mm, 'time': time_mm}
                                    stats_ab = {'nodes': nodes_ab, 'score': score_ab, 'time': time_ab}

                                    results['mm_nodes'] += nodes_mm
                                    results['mm_time'] += time_mm
                                    results['mm_moves'] += 1
                                    
                                    results['ab_nodes'] += nodes_ab
                                    results['ab_time'] += time_ab
                                    results['ab_moves'] += 1

                                    ai_turn_pending = False

                                    if board_mm.is_terminal():
                                        draw_game(screen, board_mm, board_ab, stats_mm, stats_ab, game_buttons, depth, None, None)
                                        pygame.time.wait(1000)
                                        results['winner'] = board_mm.check_winner() or EMPTY
                                        game_state = "BENCHMARK"
                            elif btn.action_id.startswith("D"):
                                depth = int(btn.action_id[1])
                                update_depth_buttons()
                            break

                    if not clicked_control and not ai_turn_pending:
                        board_type, cell = get_cell_from_click(pos)
                        if cell:
                            if board_mm.grid[cell[0], cell[1]] == EMPTY:
                                board_mm.place(cell, HUMAN)
                                board_ab.place(cell, HUMAN)
                                
                                if board_mm.is_terminal():
                                    results['winner'] = board_mm.check_winner() or EMPTY
                                    game_state = "BENCHMARK"
                                    continue
                                
                                ai_turn_pending = True

                elif game_state == "BENCHMARK":
                    for btn in bench_buttons:
                        if btn.handle_click(pos):
                            if btn.action_id == "PLAY_AGAIN":
                                reset_game()
                                game_state = "GAME"
                            elif btn.action_id == "MAIN_MENU":
                                game_state = "MENU"
                            break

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
