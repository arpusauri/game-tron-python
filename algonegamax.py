import time
from collections import deque

NAME = "AlgoNegamax"

# 8 arah gerak (termasuk diagonal)
DIR8 = [(-1,-1), (-1,0), (-1,1),
        (0,-1),          (0,1),
        (1,-1),  (1,0),  (1,1)]

# ---------- Utilitas Board & Gerak ----------

def in_bounds(n, r, c):
    return 0 <= r < n and 0 <= c < n

def valid_moves(board, pos, opp_pos):
    """Semua langkah valid dari pos sekarang, patuh aturan."""
    n = len(board)
    r, c = pos
    or_, oc = opp_pos
    moves = []
    for dr, dc in DIR8:
        nr, nc = r + dr, c + dc
        if in_bounds(n, nr, nc) and board[nr][nc] == 0 and (nr, nc) != (or_, oc):
            moves.append((nr, nc))
    return moves

def place_trail(board, r, c):
    """Tandai jejak pada sel (r,c). Nilai 1/2 sama-sama 'terlarang', jadi pakai 3 saja untuk simulasi."""
    # Engine membedakan 1 dan 2 hanya untuk warna, untuk simulasi cukup non-0 (terblok).
    board[r][c] = 3

def clone_board(board):
    """Salin papan (kecil, 9x9) agar simulasi aman."""
    return [row[:] for row in board]

# ---------- Heuristik Ruang (Flood-Fill & Voronoi) ----------

def bfs_dist(board, start):
    """Hitung jarak BFS ke semua sel kosong dari start. Sel terblok bernilai -1."""
    n = len(board)
    dist = [[-1]*n for _ in range(n)]
    rq, cq = start
    if board[rq][cq] != 0:
        return dist  # start tertutup, tak ada ruang
    q = deque([(rq, cq)])
    dist[rq][cq] = 0
    while q:
        r, c = q.popleft()
        d = dist[r][c] + 1
        for dr, dc in DIR8:
            nr, nc = r + dr, c + dc
            if in_bounds(n, nr, nc) and board[nr][nc] == 0 and dist[nr][nc] == -1:
                dist[nr][nc] = d
                q.append((nr, nc))
    return dist

def reachable_count(board, start):
    """Jumlah sel kosong yang bisa dicapai dari start (termasuk start jika kosong)."""
    n = len(board)
    seen = [[False]*n for _ in range(n)]
    rq, cq = start
    if not in_bounds(n, rq, cq) or board[rq][cq] != 0:
        return 0
    q = deque([(rq, cq)])
    seen[rq][cq] = True
    cnt = 1
    while q:
        r, c = q.popleft()
        for dr, dc in DIR8:
            nr, nc = r + dr, c + dc
            if in_bounds(n, nr, nc) and not seen[nr][nc] and board[nr][nc] == 0:
                seen[nr][nc] = True
                cnt += 1
                q.append((nr, nc))
    return cnt

def voronoi_score(board, me, opp):
    """
    Skor Voronoi: +1 untuk sel kosong yang lebih dekat ke kita, -1 jika lebih dekat ke lawan.
    Sel jarak sama = 0. Ini hanya dihitung pada sel kosong.
    """
    d_me = bfs_dist(board, me)
    d_opp = bfs_dist(board, opp)
    n = len(board)
    score = 0
    for r in range(n):
        for c in range(n):
            if board[r][c] != 0:
                continue
            dm = d_me[r][c]
            do = d_opp[r][c]
            if dm == -1 and do == -1:
                continue
            if dm == -1 and do != -1:
                score -= 1
            elif do == -1 and dm != -1:
                score += 1
            else:
                if dm < do:
                    score += 1
                elif do < dm:
                    score -= 1
                # sama -> 0
    return score

def disconnected(board, me, opp):
    """Apakah kedua pemain berada pada komponen ruang yang berbeda (tak saling mencapai)?"""
    # Cek via BFS dari me: apakah bisa menyentuh opp?
    n = len(board)
    rq, cq = me
    if board[rq][cq] != 0:
        return True
    q = deque([me])
    seen = set([me])
    while q:
        r, c = q.popleft()
        if (r, c) == opp:
            return False
        for dr, dc in DIR8:
            nr, nc = r + dr, c + dc
            if in_bounds(n, nr, nc) and board[nr][nc] == 0 and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append((nr, nc))
    return True

# ---------- Evaluasi Posisi ----------

def evaluate(board, me, opp):
    """
    Evaluasi campuran:
    - Jika terpisah: area kita - area lawan (flood fill).
    - Jika menyatu: skor Voronoi + bobot mobilitas.
    """
    my_moves = len(valid_moves(board, me, opp))
    opp_moves = len(valid_moves(board, opp, me))

    # Terminal cepat: jika lawan tak bisa bergerak sekarang -> posisi menang besar
    if opp_moves == 0:
        return 10_000
    if my_moves == 0:
        return -10_000

    if disconnected(board, me, opp):
        a_me = reachable_count(board, me)
        a_opp = reachable_count(board, opp)
        return 50 * (a_me - a_opp) + 3 * (my_moves - opp_moves)

    # Masih menyatu: pakai Voronoi + mobilitas
    v = voronoi_score(board, me, opp)
    return 10 * v + 5 * (my_moves - opp_moves)

# ---------- Pencarian (Negamax + Alpha-Beta) ----------

def negamax(board, me, opp, depth, alpha, beta, deadline):
    """
    Kembalikan (score, best_move). Skor dari sudut pandang 'me'.
    """
    # Pemeriksaan waktu
    if time.perf_counter() >= deadline:
        return evaluate(board, me, opp), None

    moves = valid_moves(board, me, opp)
    if not moves:
        return -10_000, None  # tak ada langkah -> kalah

    if depth == 0:
        return evaluate(board, me, opp), None

    # Move ordering: urutkan oleh heuristik lokal (mobilitas & kedekatan lawan)
    def move_key(mv):
        r, c = mv
        or_, oc = opp
        # prefer: lebih banyak mobilitas setelah bergerak, dan sedikit mendekati lawan (untuk menutup ruang).
        tmpb = clone_board(board)
        place_trail(tmpb, me[0], me[1])
        post_moves = len(valid_moves(tmpb, mv, opp))
        # jarak Manhattan (lebih murah) -> makin kecil makin prioritas (mendekati lawan)
        dist = abs(r - or_) + abs(c - oc)
        return (-post_moves, dist)

    moves.sort(key=move_key)

    best_score = -float("inf")
    best_move = moves[0]

    for mv in moves:
        if time.perf_counter() >= deadline:
            break
        r0, c0 = me
        # Simulasi: tinggalkan jejak di posisi sekarang, lalu pindah ke mv
        nb = clone_board(board)
        place_trail(nb, r0, c0)
        child_me = opp
        child_opp = mv
        score, _ = negamax(nb, child_me, child_opp, depth - 1, -beta, -alpha, deadline)
        score = -score

        if score > best_score:
            best_score = score
            best_move = mv
        if best_score > alpha:
            alpha = best_score
        if alpha >= beta:
            break  # cut-off

    return best_score, best_move

# ---------- API yang dipanggil engine ----------

def get_name():
    return NAME

def get_move(board, pos, opp_pos, time_limit):
    """
    Pilih langkah terbaik dalam ≤ time_limit detik.
    - Iterative deepening: depth 1,2,3,... sampai waktu habis.
    - Aman: jika kehabisan waktu/ tak ada langkah, kembali None (engine akan menangani).
    """
    moves = valid_moves(board, pos, opp_pos)
    if not moves:
        return None

    # Batas waktu sedikit disisakan agar tak 'timeout' di engine
    deadline = time.perf_counter() + max(0.05, time_limit - 0.05)

    best_move = moves[0]
    best_score = -float("inf")

    # Depth awal kecil agar selalu punya jawaban
    depth = 1
    # Batas maksimal yang wajar untuk 9x9 (branching 0-8): 10-14 sudah sangat mahal.
    MAX_DEPTH = 10

    while depth <= MAX_DEPTH and time.perf_counter() < deadline:
        score, mv = negamax(board, pos, opp_pos, depth, -float("inf"), float("inf"), deadline)
        # Jika kehabisan waktu di dalam negamax, ia tetap balas evaluasi & mv mungkin None.
        if mv is not None:
            best_move = mv
            best_score = score
        depth += 1

    # Fallback keamanan (seharusnya sudah ada)
    if best_move is None:
        best_move = moves[0]

    return best_move
