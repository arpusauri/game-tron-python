import pygame
import sys
import time
import importlib
import random

# --- Konstanta dasar ---
CELL_SIZE = 80
GRID_SIZE = 9
WIDTH = CELL_SIZE * GRID_SIZE
HEIGHT = CELL_SIZE * GRID_SIZE
TIME_LIMIT = 0.5 # detik per langkah

# Warna
WHITE = (240, 240, 240)
GRAY = (120, 120, 120)
BLUE = (50, 100, 255)
RED = (220, 60, 60)
BLUE_TRAIL = (170, 200, 255)
RED_TRAIL = (255, 160, 160)
BLACK = (20, 20, 20)
YELLOW = (30, 125, 63)

# Prefix Nama Tim
TRED = " (RED)"
TBLUE = " (BLUE)"

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arena Jejak Bom Digital - Turnamen AI ILKOM-UPI")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 36, bold=True)
small_font = pygame.font.SysFont("consolas", 24)

# --- Fungsi utilitas ---   
def draw_board(board, player_pos, opponent_pos, winner=None, paused=False):
    screen.fill(BLACK)
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            val = board[r][c]
            if val == 1:
                color = BLUE_TRAIL
            elif val == 2:
                color = RED_TRAIL
            elif val == 0:
                color = WHITE
            else:
                color = BLACK
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRAY, rect, 1)
    
    # Gambar pemain biru
    br, bc = player_pos
    screen.blit(img_blue, (bc * CELL_SIZE + 5, br * CELL_SIZE + 5))

    # Gambar pemain merah
    rr, rc = opponent_pos
    screen.blit(img_red, (rc * CELL_SIZE + 5, rr * CELL_SIZE + 5))


    # Pesan kemenangan / pause
    if winner:
        text = font.render(f"{winner} WIN!", True, YELLOW)
        rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(text, rect)
    elif paused:
        text = font.render("PAUSED", True, YELLOW)
        rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(text, rect)

    pygame.display.flip()


def get_valid_moves(board, pos, opponent_pos):
    """Mengembalikan daftar langkah valid (tidak boleh keluar papan, tidak ke sel lawan, tidak ke sel yang sudah dilalui)."""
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
                board[nr][nc] == 0 and
                (nr, nc) != (or_, oc)  # tidak boleh menginjak lawan
            ):
                moves.append((nr, nc))
    return moves


# --- Load AI tim ---
if len(sys.argv) < 3:
    print("Usage: python3 turnamen.py <ai_filename> <ai_filename>")
    sys.exit(1)
    
AI_BLUE = importlib.import_module(sys.argv[1])
AI_RED = importlib.import_module(sys.argv[2])

# --- Load gambar pemain ---
img_blue = pygame.image.load("logo_blue.png").convert_alpha()
img_red = pygame.image.load("logo_red.png").convert_alpha()

# Resize agar muat di sel grid
img_blue = pygame.transform.smoothscale(img_blue, (CELL_SIZE - 10, CELL_SIZE - 10))
img_red = pygame.transform.smoothscale(img_red, (CELL_SIZE - 10, CELL_SIZE - 10))


# --- Inisialisasi board ---
board = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
player_pos = (0, 0)
opponent_pos = (GRID_SIZE - 1, GRID_SIZE - 1)
turn = 0
winner = None
paused = False

# --- Game loop ---
running = True
while running:
    draw_board(board, player_pos, opponent_pos, winner, paused)

    # Tangkap event global
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                paused = not paused  # toggle pause/resume

    if paused:
        clock.tick(10)
        continue

    if winner:
        clock.tick(10)
        continue

    # Tentukan giliran main
    if turn == 0:
        pos, opp_pos, team_id, ai, team_name = player_pos, opponent_pos, 1, AI_BLUE, AI_BLUE.get_name()+TBLUE
    else:
        pos, opp_pos, team_id, ai, team_name = opponent_pos, player_pos, 2, AI_RED, AI_RED.get_name()+TRED

    # Jalankan AI dengan batas waktu
    start = time.time()
    try:
        move = ai.get_move(board, pos, opp_pos, TIME_LIMIT)
    except Exception as e:
        print(f"{team_name} ERROR:", e)
        move = None
    elapsed = time.time() - start

    # Jika AI melewati batas waktu maka langkah diacak
    if elapsed > TIME_LIMIT:
        print(f"{team_name} TIMEOUT ({elapsed:.2f}s) -> Random")
        valid_moves = get_valid_moves(board, pos, opp_pos)
        move = random.choice(valid_moves) if valid_moves else None

    # Jika langkah tidak valid maka kalah
    if move not in get_valid_moves(board, pos, opp_pos):
        winner = AI_RED.get_name()+TRED if turn == 0 else AI_BLUE.get_name()+TBLUE
        print(f"{team_name} bunuh diri -> {move}, kalah!")
        continue

    # Update papan dan posisi pemain
    r, c = pos
    board[r][c] = team_id
    pos = move

    if turn == 0:
        player_pos = pos
    else:
        opponent_pos = pos

    # Cek apakah lawan bisa bergerak
    if not get_valid_moves(board, opp_pos, pos):
        winner = team_name
        print(f"{team_name} wins!")
        continue
    print(f"{team_name} move to {move}, {round(1000*elapsed,0)}ms")
    turn = 1 - turn
    clock.tick(5)

pygame.quit()
