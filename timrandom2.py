import random
import time
from collections import deque

def get_name():
    """Mengembalikan nama Agen"""
    return "EliteAI"

# ===== VORONOI HEURISTIC =====
def calculate_voronoi_territories(board, pos, opp_pos):
    """
    Menghitung wilayah Voronoi - area yang dapat dijangkau lebih cepat oleh setiap pemain.
    Mengembalikan (my_territory, opp_territory, neutral_territory)
    """
    GRID_SIZE = len(board)
    distances_me = [[float('inf')] * GRID_SIZE for _ in range(GRID_SIZE)]
    distances_opp = [[float('inf')] * GRID_SIZE for _ in range(GRID_SIZE)]
    
    # BFS dari posisi saya
    queue = deque([pos])
    distances_me[pos[0]][pos[1]] = 0
    while queue:
        r, c = queue.popleft()
        current_dist = distances_me[r][c]
        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if board[nr][nc] == 0 and distances_me[nr][nc] == float('inf'):
                    distances_me[nr][nc] = current_dist + 1
                    queue.append((nr, nc))
    
    # BFS dari posisi lawan
    queue = deque([opp_pos])
    distances_opp[opp_pos[0]][opp_pos[1]] = 0
    while queue:
        r, c = queue.popleft()
        current_dist = distances_opp[r][c]
        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if board[nr][nc] == 0 and distances_opp[nr][nc] == float('inf'):
                    distances_opp[nr][nc] = current_dist + 1
                    queue.append((nr, nc))
    
    # Hitung wilayah
    my_territory = 0
    opp_territory = 0
    neutral = 0
    my_edges = 0
    opp_edges = 0
    
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if board[r][c] == 0:
                if distances_me[r][c] < distances_opp[r][c]:
                    my_territory += 1
                    # Hitung edges (tetangga kosong)
                    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and board[nr][nc] == 0:
                            my_edges += 1
                elif distances_opp[r][c] < distances_me[r][c]:
                    opp_territory += 1
                    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and board[nr][nc] == 0:
                            opp_edges += 1
                else:
                    neutral += 1
    
    return my_territory, opp_territory, neutral, my_edges, opp_edges

# ===== FLOOD FILL =====
def flood_fill(board, start_pos):
    """Menghitung jumlah sel yang dapat dijangkau dari posisi start"""
    GRID_SIZE = len(board)
    visited = set()
    queue = deque([start_pos])
    visited.add(start_pos)
    count = 0
    
    while queue:
        r, c = queue.popleft()
        count += 1
        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                board[nr][nc] == 0 and (nr, nc) not in visited):
                visited.add((nr, nc))
                queue.append((nr, nc))
    
    return count

def are_separated(board, pos1, pos2):
    """Cek apakah dua pemain sudah terpisah oleh dinding"""
    GRID_SIZE = len(board)
    visited = set()
    queue = deque([pos1])
    visited.add(pos1)
    
    while queue:
        r, c = queue.popleft()
        if (r, c) == pos2:
            return False
        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                board[nr][nc] == 0 and (nr, nc) not in visited):
                visited.add((nr, nc))
                queue.append((nr, nc))
    
    return True

# ===== MINIMAX WITH ALPHA-BETA PRUNING =====
def evaluate_position(board, my_pos, opp_pos):
    """
    Fungsi evaluasi posisi menggunakan Voronoi + Flood Fill
    """
    # Jika sudah terpisah, gunakan flood fill
    if are_separated(board, my_pos, opp_pos):
        my_space = flood_fill(board, my_pos)
        opp_space = flood_fill(board, opp_pos)
        return (my_space - opp_space) * 1000
    
    # Jika belum terpisah, gunakan Voronoi
    my_terr, opp_terr, neutral, my_edges, opp_edges = calculate_voronoi_territories(board, my_pos, opp_pos)
    
    # Heuristic berdasarkan riset Google AI Challenge winner
    # Kombinasi territory + edges (wall-hugging behavior)
    territory_diff = my_terr - opp_terr
    edge_diff = (my_edges - opp_edges) * 0.1
    
    return territory_diff + edge_diff

def get_valid_moves(board, pos, opponent_pos):
    """Mengembalikan daftar langkah valid"""
    GRID_SIZE = len(board)
    r, c = pos
    moves = []
    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
        nr, nc = r + dr, c + dc
        if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
            board[nr][nc] == 0 and (nr, nc) != opponent_pos):
            moves.append((nr, nc))
    return moves

def minimax(board, my_pos, opp_pos, depth, alpha, beta, is_maximizing, start_time, time_limit):
    """
    Minimax dengan alpha-beta pruning
    """
    # Timeout check
    if time.time() - start_time > time_limit * 0.95:
        return 0
    
    # Terminal conditions
    my_moves = get_valid_moves(board, my_pos, opp_pos)
    opp_moves = get_valid_moves(board, opp_pos, my_pos)
    
    if not my_moves:
        return -100000  # Saya kalah
    if not opp_moves:
        return 100000   # Lawan kalah
    
    if depth == 0:
        return evaluate_position(board, my_pos, opp_pos)
    
    if is_maximizing:
        max_eval = float('-inf')
        for move in my_moves:
            # Simulasi move
            new_board = [row[:] for row in board]
            new_board[my_pos[0]][my_pos[1]] = 1
            
            eval_score = minimax(new_board, move, opp_pos, depth - 1, alpha, beta, False, start_time, time_limit)
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval
    else:
        min_eval = float('inf')
        for move in opp_moves:
            # Simulasi move
            new_board = [row[:] for row in board]
            new_board[opp_pos[0]][opp_pos[1]] = 2
            
            eval_score = minimax(new_board, my_pos, move, depth - 1, alpha, beta, True, start_time, time_limit)
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval

def get_move(board, pos, opp_pos, time_limit):
    """
    Mengembalikan langkah terbaik menggunakan iterative deepening minimax
    """
    start_time = time.time()
    moves = get_valid_moves(board, pos, opp_pos)
    
    if not moves:
        return None
    
    if len(moves) == 1:
        return moves[0]
    
    best_move = moves[0]
    best_score = float('-inf')
    
    # Iterative deepening: coba depth 1, 2, 3, ... sampai waktu habis
    for depth in range(1, 10):
        if time.time() - start_time > time_limit * 0.8:
            break
        
        current_best_move = None
        current_best_score = float('-inf')
        
        for move in moves:
            # Simulasi move
            new_board = [row[:] for row in board]
            new_board[pos[0]][pos[1]] = 1
            
            score = minimax(new_board, move, opp_pos, depth - 1, 
                          float('-inf'), float('inf'), False, start_time, time_limit)
            
            if score > current_best_score:
                current_best_score = score
                current_best_move = move
            
            # Timeout check
            if time.time() - start_time > time_limit * 0.85:
                break
        
        # Update best move jika depth selesai
        if current_best_move:
            best_move = current_best_move
            best_score = current_best_score
        
        # Jika sudah pasti menang atau kalah, langsung return
        if abs(best_score) > 50000:
            break
    
    return best_move