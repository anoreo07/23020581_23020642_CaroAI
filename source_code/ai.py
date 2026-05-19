import math
import time
from config import HUMAN, AI, EMPTY, WIN_LENGTH, SEARCH_DEPTH, BOARD_SIZE

nodes_visited = 0

def evaluate(board):
    score = 0
    grid = board.grid
    
    # Directions to scan: horizontal, vertical, diag, anti-diag
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            for dr, dc in directions:
                # Get a window of WIN_LENGTH cells
                window = []
                valid_window = True
                for i in range(WIN_LENGTH):
                    nr, nc = r + dr * i, c + dc * i
                    if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                        window.append(grid[nr, nc])
                    else:
                        valid_window = False
                        break
                
                if not valid_window:
                    continue
                
                # Count pieces in window
                ai_count = window.count(AI)
                human_count = window.count(HUMAN)
                empty_count = window.count(EMPTY)
                
                if ai_count == 4:
                    score += 100000
                elif human_count == 4:
                    score -= 100000
                elif ai_count == 3 and empty_count == 1:
                    score += 1000
                elif human_count == 3 and empty_count == 1:
                    score -= 2000
                elif ai_count == 2 and empty_count == 2:
                    score += 100
                elif human_count == 2 and empty_count == 2:
                    score -= 150
                    
    return score

def minimax(board, depth, is_maximizing):
    global nodes_visited
    nodes_visited += 1
    
    winner = board.check_winner()
    if winner == AI:
        return None, 100000 + depth
    if winner == HUMAN:
        return None, -100000 - depth
    if board.is_full() or depth == 0:
        return None, evaluate(board)
    
    best_move = None
    if is_maximizing:
        best_val = -math.inf
        for move in board.get_valid_moves():
            board.place(move, AI)
            _, val = minimax(board, depth - 1, False)
            board.undo()
            if val > best_val:
                best_val = val
                best_move = move
        return best_move, best_val
    else:
        best_val = math.inf
        for move in board.get_valid_moves():
            board.place(move, HUMAN)
            _, val = minimax(board, depth - 1, True)
            board.undo()
            if val < best_val:
                best_val = val
                best_move = move
        return best_move, best_val

def alphabeta(board, depth, alpha, beta, is_maximizing):
    global nodes_visited
    nodes_visited += 1
    
    winner = board.check_winner()
    if winner == AI:
        return None, 100000 + depth
    if winner == HUMAN:
        return None, -100000 - depth
    if board.is_full() or depth == 0:
        return None, evaluate(board)
    
    best_move = None
    if is_maximizing:
        best_val = -math.inf
        for move in board.get_valid_moves():
            board.place(move, AI)
            _, val = alphabeta(board, depth - 1, alpha, beta, False)
            board.undo()
            if val > best_val:
                best_val = val
                best_move = move
            alpha = max(alpha, best_val)
            if beta <= alpha:
                break
        return best_move, best_val
    else:
        best_val = math.inf
        for move in board.get_valid_moves():
            board.place(move, HUMAN)
            _, val = alphabeta(board, depth - 1, alpha, beta, True)
            board.undo()
            if val < best_val:
                best_val = val
                best_move = move
            beta = min(beta, best_val)
            if beta <= alpha:
                break
        return best_move, best_val

def get_ai_move(board, use_ab=True, depth=SEARCH_DEPTH):
    global nodes_visited
    nodes_visited = 0
    start_time = time.perf_counter()
    
    if use_ab:
        move, score = alphabeta(board, depth, -math.inf, math.inf, True)
    else:
        move, score = minimax(board, depth, True)
        
    elapsed = time.perf_counter() - start_time
    return move, score, nodes_visited, elapsed
