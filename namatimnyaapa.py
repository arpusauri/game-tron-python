# Kelompok 7 : ARYA PURNAMA SAURI, DHIYA ULHAQ, NADHIF ARVA ANARGYA
# import library
import random
import time
from collections import deque

# return nama tim untuk ditampilkan di game
def get_name():
    return "NamaTimNyaApa"

# mencari semua langkah valid
def get_valid_moves(board, pos, opponent_pos):
    GRID_SIZE = len(board)
    r, c = pos
    moves = []
    # cek semua arah
    for dr, dc in [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]:
        nr, nc = r + dr, c + dc
        if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
            board[nr][nc] == 0 and (nr, nc) != opponent_pos):
            moves.append((nr, nc))

    # return moves yang valid
    return moves

# menghitung jarak dari posisi start ke semua posisi lain menggunakan BFS
def bfs_distance(board, start_pos, max_distance=999):
    GRID_SIZE = len(board)
    distances = {}
    queue = deque([(start_pos, 0)])
    distances[start_pos] = 0
    
    while queue:
        (r, c), dist = queue.popleft()
        
        if dist >= max_distance:
            continue
        
        for dr, dc in [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                board[nr][nc] == 0 and (nr, nc) not in distances):
                distances[(nr, nc)] = dist + 1
                queue.append(((nr, nc), dist + 1))
    
    # return jarak dari start_pos ke semua posisi lain
    return distances

# menghitung territory voronoi untuk kedua pemain
def calculate_voronoi(board, my_pos, opp_pos):
    GRID_SIZE = len(board)
    
    # hitung jarak dari kedua pemain 
    my_distances = bfs_distance(board, my_pos)
    opp_distances = bfs_distance(board, opp_pos)
    
    my_territory = 0 # jumlah sel yang lebih dekat ke saya
    opp_territory = 0 # jumlah sel yang lebih dekat ke musuh
    my_edges = 0 # jumlah edges (tetangga kosong) saya
    opp_edges = 0 # jumlah edges (tetangga kosong) musuh
    contested = 0 # jumlah sel kosong yang sama jaraknya (draw)
    
    # analisis tiap sel
    # cek semua sel di board
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            # skip sel yang sudah diisi
            if board[r][c] != 0:
                continue
            
            # buat dictionary posisi
            pos = (r, c)
            # ambil jarak sel lalu masukan ke variabel baru
            my_dist = my_distances.get(pos, float('inf'))
            opp_dist = opp_distances.get(pos, float('inf'))
            
            # tentukan kepemilikan sel berdasarkan jarak
            # misal kalo distance saya lebih kecil dari musuh berati ini "territory" saya
            if my_dist < opp_dist:
                # tambah territory saya
                my_territory += 1
                for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                        board[nr][nc] == 0):
                        # tambahin edges juga kalau di sekitar posisi sel kosong
                        my_edges += 1
                    
            # misal kalo distance musuh lebih kecil dari saya berati ini "territory" musuh
            elif opp_dist < my_dist:
                # tambah territory musuh
                opp_territory += 1
                for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                        board[nr][nc] == 0):
                        # tambahin edges juga kalau di sekitar posisi sel kosong
                        opp_edges += 1
            else:
                # jarak sama, berarti draw terus tambah
                # kemudian tidak tambah edges karena bukan "milik" siapa siapa
                contested += 1
    
    return my_territory, opp_territory, my_edges, opp_edges, contested

# evaluasi seberapa bagus suatu move
def evaluate_move(board, my_pos, opp_pos, move):
    GRID_SIZE = len(board)
    
    # simulasikan board baru
    new_board = [row[:] for row in board]
    new_board[my_pos[0]][my_pos[1]] = 1 # tandai posisi kita yang lama
    
    # hitung voronoi nya dari posisi baru
    my_terr, opp_terr, my_edges, opp_edges, contested = calculate_voronoi(
        new_board, move, opp_pos
    )
    
    # hitung score
    score = 0
    
    # score untuk teritory control 
    territory_diff = my_terr - opp_terr
    score += territory_diff * 100
    
    # score untuk edge control
    edge_diff = my_edges - opp_edges
    score += edge_diff * 2
    
    # score contested territory
    score += contested * 5
    
    # cek apakah move ini membuat kita masuk ruang sempit
    open_neighbors = 0
    for dr, dc in [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]:
        nr, nc = move[0] + dr, move[1] + dc
        if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
            new_board[nr][nc] == 0):
            open_neighbors += 1
    
    # hindari move ke ruang sempit kecuali terpaksa
    if open_neighbors <= 2:
        score -= 50
    elif open_neighbors >= 5:
        score += 20
    
    # strategi jarak optimal ke lawan
    mr, mc = move
    or_, oc = opp_pos
    distance_to_opp = abs(mr - or_) + abs(mc - oc)
    
    # strategi berdasarkan fase permainan
    empty_cells = sum(1 for r in range(GRID_SIZE) for c in range(GRID_SIZE) if board[r][c] == 0)
    total_cells = GRID_SIZE * GRID_SIZE
    game_progress = 1 - (empty_cells / total_cells)
    
    # tahapan permainan awal 
    if game_progress < 0.3:  
        # jaga jarak dengan lawan
        if 4 <= distance_to_opp <= 8:
            score += 30
        elif distance_to_opp < 3:
            score -= 20
    else:  
        pass
    
    # tahapan permainan saat baru di start
    # preferensi ke tengah saat mulai permainan
    if game_progress < 0.2:
        center = GRID_SIZE // 2
        dist_to_center = abs(mr - center) + abs(mc - center)
        score += (GRID_SIZE - dist_to_center) * 3
    
    # hindari articulation points
    articulation_penalty = check_articulation(new_board, move, my_terr)
    score -= articulation_penalty
    
    return score

# cek apakah posisi adalah articulation point
def check_articulation(board, pos, territory_size):
    GRID_SIZE = len(board)
    r, c = pos
    
    # cek tetangga 4 arah atas, bawah, kiri, kanan
    # hanya cek tetangga yang kosong dan dalam batas board
    neighbors = []
    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
        nr, nc = r + dr, c + dc
        if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
            board[nr][nc] == 0):
            neighbors.append((nr, nc))
    
    if len(neighbors) <= 1:
        return 0  # bukan articulation point
    
    # lakukan DFS dari salah satu tetangga untuk cek konektivitas (articulation point)
    visited = set()
    
    def dfs(start, avoid):
        stack = [start]
        component = set()
        while stack:
            curr = stack.pop()
            if curr in visited or curr == avoid:
                continue
            visited.add(curr)
            component.add(curr)
            cr, cc = curr
            for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                nr, nc = cr + dr, cc + dc
                if (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and 
                    board[nr][nc] == 0 and (nr, nc) not in visited):
                    stack.append((nr, nc))
        return len(component)
    
    if territory_size < 20:
        return 100
    else:
        return 30

# mendapatkan move terbaik berdasarkan hasil evaluasi
def get_move(board, pos, opp_pos, time_limit):
    start_time = time.time()
    moves = get_valid_moves(board, pos, opp_pos)
    
    if not moves:
        return None
    
    if len(moves) == 1:
        return moves[0]
    
    # evaluasi semua moves
    best_move = None
    best_score = float('-inf')
    
    for move in moves:
        # timeout protection
        if time.time() - start_time > time_limit * 0.95:
            break
        
        score = evaluate_move(board, pos, opp_pos, move)
        
        if score > best_score:
            best_score = score
            best_move = move
    
    return best_move if best_move else random.choice(moves)