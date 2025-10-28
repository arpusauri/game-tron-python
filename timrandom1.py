import random
import time

def get_name():
    """Mengembalikan nama Agen"""
    return "TimRandom1"

def get_valid_moves(board, pos, opponent_pos):
    """Mengembalikan daftar langkah valid (tidak boleh keluar papan, tidak ke sel lawan, tidak ke sel yang sudah dilalui)."""
    GRID_SIZE = len(board[0])
    r, c = pos
    or_, oc = opponent_pos
    moves = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < GRID_SIZE and
                0 <= nc < GRID_SIZE and
                board[nr][nc] == 0
            ):
                moves.append((nr, nc))
    return moves

def get_move(board, pos, opp_pos, time_limit):
    """Mengembalikan langkah terbaik versi Agen."""
    moves = get_valid_moves(board, pos,opp_pos)
    best_move = random.choice(moves) if moves else None
    return best_move
