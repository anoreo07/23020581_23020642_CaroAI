import time
import math
from game import Board
from ai import minimax, alphabeta, nodes_visited
from config import BOARD_SIZE, HUMAN, AI, EMPTY

def get_state_1():
    # Empty board
    return [[EMPTY]*BOARD_SIZE for _ in range(BOARD_SIZE)]

def get_state_2():
    # Mid-game, ~10 pieces
    grid = [[EMPTY]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    pieces = [(4,4,AI), (3,3,HUMAN), (4,3,AI), (5,5,HUMAN), (4,5,AI), (3,4,HUMAN), (2,2,AI), (6,6,HUMAN), (5,4,AI), (2,3,HUMAN)]
    for r, c, p in pieces:
        grid[r][c] = p
    return grid

def get_state_3():
    # AI can win in 1 move (3 in a row, one end open)
    grid = [[EMPTY]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    pieces = [(4,4,AI), (4,5,AI), (4,6,AI)]
    for r, c, p in pieces:
        grid[r][c] = p
    return grid

def get_state_4():
    # Human about to win, AI must block
    grid = [[EMPTY]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    pieces = [(1,1,HUMAN), (1,2,HUMAN), (1,3,HUMAN)]
    for r, c, p in pieces:
        grid[r][c] = p
    return grid

def get_state_5():
    # Complex scenario
    grid = [[EMPTY]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    pieces = [(4,4,AI), (3,3,HUMAN), (4,5,AI), (2,2,HUMAN), (4,6,AI), (1,1,HUMAN), (3,4,AI), (5,4,HUMAN)]
    for r, c, p in pieces:
        grid[r][c] = p
    return grid

def run_benchmark():
    states = [get_state_1(), get_state_2(), get_state_3(), get_state_4(), get_state_5()]
    depths = [1, 2, 3]
    
    results = []
    print(f"{'State':<6} | {'Depth':<5} | {'Algorithm':<10} | {'Move':<8} | {'Score':<8} | {'Nodes':<8} | {'Time(ms)':<10}")
    print("-" * 75)
    
    for i, state in enumerate(states):
        for depth in depths:
            board = Board(state)
            
            # Minimax
            import ai as ai_mod
            ai_mod.nodes_visited = 0
            start = time.perf_counter()
            mv_move, mv_score = minimax(board, depth, True)
            mv_time = (time.perf_counter() - start) * 1000
            mv_nodes = ai_mod.nodes_visited
            results.append([i+1, depth, "Minimax", mv_move, mv_score, mv_nodes, mv_time])
            
            # Alphabeta
            ai_mod.nodes_visited = 0
            start = time.perf_counter()
            ab_move, ab_score = alphabeta(board, depth, -math.inf, math.inf, True)
            ab_time = (time.perf_counter() - start) * 1000
            ab_nodes = ai_mod.nodes_visited
            results.append([i+1, depth, "Alphabeta", ab_move, ab_score, ab_nodes, ab_time])
            
            print(f"{i+1:<6} | {depth:<5} | {'Minimax':<10} | {str(mv_move):<8} | {mv_score:<8} | {mv_nodes:<8} | {mv_time:<10.2f}")
            print(f"{i+1:<6} | {depth:<5} | {'Alphabeta':<10} | {str(ab_move):<8} | {ab_score:<8} | {ab_nodes:<8} | {ab_time:<10.2f}")

    # Ghi ra CSV để làm báo cáo
    import csv
    with open("benchmark_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["State", "Depth", "Algorithm", "Move", "Score", "Nodes", "Time_ms"])
        writer.writerows(results)
    print("\n[OK] Results saved to benchmark_results.csv")

if __name__ == "__main__":
    run_benchmark()
