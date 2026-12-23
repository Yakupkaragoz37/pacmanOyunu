
import tkinter as tk
import math
import time
from collections import deque

# ---------------- AYARLAR ----------------
CELL = 28
COLS = 25
ROWS = 20
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL

BG = "#080b20"
WALL = "#263b91"
YELLOW = "#ffe600"
WHITE = "#ffffff"
CYAN = "#00e5ff"

PLAYER_START = (1, 1)

MONSTER_COLORS = [
    "#ff3030",
    "#00d9ff",
    "#ff69b4",
    "#ff9f1c"
]

MONSTER_STARTS = [
    (23, 1),
    (23, 18),
    (1, 18),
    (12, 10)
]

MONSTER_RADIUS = 10
MONSTER_SPEED = 1.65

# ---------------- PENCERE ----------------
root = tk.Tk()
root.title("Neon Pac-Man - Monster Edition")
root.resizable(False, False)
root.configure(bg=BG)

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=BG,
    highlightthickness=0
)
canvas.pack(padx=10, pady=10)

# ---------------- HARİTA OLUŞTURMA ----------------
def build_map(horizontal, vertical):
    result = set()

    for row, start, end in horizontal:
        for col in range(start, end + 1):
            result.add((col, row))

    for col, start, end in vertical:
        for row in range(start, end + 1):
            result.add((col, row))

    return result


# HARİTA 1
map1 = build_map(
    [
        (4, 2, 8),
        (4, 11, 17),
        (4, 20, 23),
        (8, 1, 5),
        (8, 8, 15),
        (8, 18, 23),
        (12, 2, 7),
        (12, 10, 14),
        (12, 17, 22)
    ],
    [
        (5, 1, 3),
        (10, 5, 7),
        (15, 1, 3),
        (19, 5, 7),
        (7, 13, 17),
        (12, 14, 18),
        (17, 13, 17)
    ]
)

# HARİTA 2
map2 = build_map(
    [
        (3, 3, 9),
        (3, 14, 21),
        (6, 1, 5),
        (6, 8, 16),
        (6, 19, 23),
        (10, 3, 10),
        (10, 14, 21),
        (14, 1, 6),
        (14, 9, 15),
        (14, 18, 23),
        (17, 3, 10),
        (17, 14, 21)
    ],
    [
        (4, 7, 9),
        (8, 1, 5),
        (12, 1, 5),
        (16, 7, 9),
        (20, 7, 9),
        (6, 15, 18),
        (11, 15, 18),
        (18, 15, 18)
    ]
)

# HARİTA 3
map3 = build_map(
    [
        (2, 2, 6),
        (2, 10, 14),
        (2, 18, 22),
        (5, 4, 11),
        (5, 14, 20),
        (8, 1, 7),
        (8, 10, 16),
        (8, 19, 23),
        (11, 3, 9),
        (11, 15, 21),
        (14, 1, 5),
        (14, 8, 13),
        (14, 17, 23),
        (17, 3, 8),
        (17, 11, 16),
        (17, 19, 22)
    ],
    [
        (6, 1, 2),
        (9, 3, 4),
        (15, 3, 4),
        (19, 1, 2),
        (3, 6, 7),
        (12, 6, 7),
        (21, 6, 7),
        (5, 9, 10),
        (10, 9, 10),
        (17, 9, 10),
        (7, 12, 13),
        (14, 12, 13),
        (20, 12, 13),
        (4, 15, 16),
        (11, 15, 16),
        (18, 15, 16)
    ]
)

MAPS = [map1, map2, map3]

MAP_NAMES = [
    "NEON LABİRENT",
    "ZİGZAG LABİRENT",
    "KARMAŞIK LABİRENT"
]

map_index = 0
walls = MAPS[map_index]

# ---------------- OYUNCU ----------------
player_radius = 10
speed = 3.2

player_x = CELL * 1.5
player_y = CELL * 1.5

target_x = player_x
target_y = player_y

score = 0
lives = 3

running = False
game_over = False

invulnerable_until = 0

# ---------------- NOKTALAR ----------------
def create_dots():
    result = set()

    for row in range(ROWS):
        for col in range(COLS):
            if (col, row) not in walls:
                if (col, row) != PLAYER_START:
                    result.add((col, row))

    return result


dots = create_dots()
dot_ids = {}

# ---------------- CANAVARLAR ----------------
def valid_monster_starts():
    available = []

    for col, row in MONSTER_STARTS:
        if (col, row) not in walls:
            available.append((col, row))

    return available


def create_monsters():
    result = []
    starts = valid_monster_starts()

    for i, (col, row) in enumerate(starts):
        result.append({
            "x": col * CELL + CELL / 2,
            "y": row * CELL + CELL / 2,
            "color": MONSTER_COLORS[i],
            "target": None,
            "last_path": 0
        })

    return result


monsters = create_monsters()

# ---------------- BİLGİ ----------------
def update_info():
    info_label.config(
        text=(
            f"SKOR: {score}     "
            f"CAN: {'♥ ' * lives}     "
            f"KALAN NOKTA: {len(dots)}"
        )
    )


def update_map_label():
    map_label.config(
        text=f"HARİTA {map_index + 1}/3: {MAP_NAMES[map_index]}"
    )

# ---------------- DUVAR ÇARPIŞMASI ----------------
def hits_wall(x, y):
    r = player_radius

    if x - r < 0 or x + r > WIDTH:
        return True

    if y - r < 0 or y + r > HEIGHT:
        return True

    left = int((x - r) // CELL)
    right = int((x + r) // CELL)
    top = int((y - r) // CELL)
    bottom = int((y + r) // CELL)

    for row in range(top, bottom + 1):
        for col in range(left, right + 1):

            if (col, row) in walls:

                wx1 = col * CELL
                wy1 = row * CELL
                wx2 = wx1 + CELL
                wy2 = wy1 + CELL

                closest_x = max(wx1, min(x, wx2))
                closest_y = max(wy1, min(y, wy2))

                dx = x - closest_x
                dy = y - closest_y

                if dx * dx + dy * dy < r * r:
                    return True

    return False

# ---------------- YOL BULMA ----------------
def find_path(start, goal):

    if start == goal:
        return [start]

    queue = deque([[start]])
    visited = {start}

    directions = [
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1)
    ]

    while queue:

        path = queue.popleft()
        col, row = path[-1]

        for dc, dr in directions:

            next_cell = (col + dc, row + dr)
            nc, nr = next_cell

            if not (0 <= nc < COLS and 0 <= nr < ROWS):
                continue

            if next_cell in walls or next_cell in visited:
                continue

            new_path = path + [next_cell]

            if next_cell == goal:
                return new_path

            visited.add(next_cell)
            queue.append(new_path)

    return []

# ---------------- CAN KAYBETME ----------------
def lose_life():
    global lives
    global player_x, player_y
    global target_x, target_y
    global monsters
    global game_over, running
    global invulnerable_until

    lives -= 1
    update_info()

    if lives <= 0:

        game_over = True
        running = False

        status_label.config(
            text="OYUN BİTTİ! TÜM CANLARINI KAYBETTİN!"
        )

        return

    # Oyuncuyu başlangıç noktasına taşı
    player_x = CELL * 1.5
    player_y = CELL * 1.5

    target_x = player_x
    target_y = player_y

    # Canavarları yeniden oluştur
    monsters = create_monsters()

    # 2 saniye koruma
    invulnerable_until = time.monotonic() + 2

    status_label.config(
        text=f"CAN KAYBETTİN! KALAN CAN: {lives}"
    )

# ---------------- CANAVAR HAREKETİ ----------------
def update_monsters():
    now = time.monotonic()

    player_cell = (
        int(player_x // CELL),
        int(player_y // CELL)
    )

    for monster in monsters:

        if (
            monster["target"] is None
            or now - monster["last_path"] > 0.25
        ):

            monster_cell = (
                int(monster["x"] // CELL),
                int(monster["y"] // CELL)
            )

            path = find_path(monster_cell, player_cell)

            if len(path) >= 2:
                monster["target"] = path[1]
            else:
                monster["target"] = None

            monster["last_path"] = now

        if monster["target"] is not None:

            col, row = monster["target"]

            destination_x = col * CELL + CELL / 2
            destination_y = row * CELL + CELL / 2

            dx = destination_x - monster["x"]
            dy = destination_y - monster["y"]

            distance = math.hypot(dx, dy)

            if distance <= MONSTER_SPEED:

                monster["x"] = destination_x
                monster["y"] = destination_y
                monster["target"] = None

            elif distance > 0:

                monster["x"] += dx / distance * MONSTER_SPEED
                monster["y"] += dy / distance * MONSTER_SPEED

        # Koruma bittiyse çarpışma kontrolü
        if now >= invulnerable_until:

            dx = monster["x"] - player_x
            dy = monster["y"] - player_y

            distance = math.hypot(dx, dy)

            if distance < MONSTER_RADIUS + player_radius:
                lose_life()
                return

# ---------------- OYUNCUYU ÇİZ ----------------
def draw_player():
    canvas.delete("player")

    if time.monotonic() < invulnerable_until:
        if int(time.monotonic() * 8) % 2 == 0:
            return

    canvas.create_oval(
        player_x - player_radius,
        player_y - player_radius,
        player_x + player_radius,
        player_y + player_radius,
        fill=YELLOW,
        outline="#fff49a",
        width=2,
        tags="player"
    )

# ---------------- CANAVARLARI ÇİZ ----------------
def draw_monsters():
    canvas.delete("monster")

    for monster in monsters:

        x = monster["x"]
        y = monster["y"]
        r = MONSTER_RADIUS

        canvas.create_oval(
            x-r, y-r,
            x+r, y+r,
            fill=monster["color"],
            outline="white",
            width=1,
            tags="monster"
        )

        canvas.create_oval(
            x-6, y-5,
            x-1, y+1,
            fill="white",
            outline="",
            tags="monster"
        )

        canvas.create_oval(
            x+1, y-5,
            x+6, y+1,
            fill="white",
            outline="",
            tags="monster"
        )

        canvas.create_oval(
            x-4, y-3,
            x-2, y-1,
            fill="black",
            outline="",
            tags="monster"
        )

        canvas.create_oval(
            x+3, y-3,
            x+5, y-1,
            fill="black",
            outline="",
            tags="monster"
        )

# ---------------- LABİRENT ÇİZ ----------------
def draw_maze():
    canvas.delete("all")
    dot_ids.clear()

    for col, row in walls:

        x1 = col * CELL
        y1 = row * CELL

        canvas.create_rectangle(
            x1, y1,
            x1 + CELL, y1 + CELL,
            fill=WALL,
            outline="#526bdb",
            width=1
        )

    for col, row in dots:

        x = col * CELL + CELL / 2
        y = row * CELL + CELL / 2

        dot_ids[(col, row)] = canvas.create_oval(
            x-3, y-3,
            x+3, y+3,
            fill=WHITE,
            outline=""
        )

    draw_player()
    draw_monsters()

# ---------------- FARE KONTROLÜ ----------------
def on_click(event):
    global target_x, target_y

    if not running or game_over:
        return

    target_x = event.x
    target_y = event.y


canvas.bind("<Button-1>", on_click)

# ---------------- OYUN DÖNGÜSÜ ----------------
def game_loop():

    global player_x, player_y
    global score, running, game_over

    if running and not game_over:

        dx = target_x - player_x
        dy = target_y - player_y

        distance = math.hypot(dx, dy)

        if distance > speed:

            move_x = dx / distance * speed
            move_y = dy / distance * speed

            new_x = player_x + move_x
            new_y = player_y + move_y

            if not hits_wall(new_x, player_y):
                player_x = new_x

            if not hits_wall(player_x, new_y):
                player_y = new_y

        # Nokta toplama
        col = int(player_x // CELL)
        row = int(player_y // CELL)

        if (col, row) in dots:

            dots.remove((col, row))
            canvas.delete(dot_ids.get((col, row)))

            score += 10
            update_info()

        # Canavarları hareket ettir
        update_monsters()

        draw_player()
        draw_monsters()

        # Bütün noktalar toplandı mı?
        if not game_over and len(dots) == 0:

            running = False
            game_over = True

            status_label.config(
                text="TEBRİKLER! TÜM NOKTALARI TOPLADIN!"
            )

    root.after(16, game_loop)

# ---------------- BAŞLAT ----------------
def start_game():

    global running

    if not game_over:

        running = True

        status_label.config(
            text="Fareyle hareket et! Canavarlara dikkat!"
        )

# ---------------- DURAKLAT ----------------
def pause_game():

    global running

    running = False

    if not game_over:
        status_label.config(text="Oyun duraklatıldı.")

# ---------------- YENİ HARİTA ----------------
def restart_game():

    global player_x, player_y
    global target_x, target_y
    global score, lives
    global running, game_over
    global dots, monsters, walls
    global map_index, invulnerable_until

    # Sıradaki haritaya geç
    map_index = (map_index + 1) % len(MAPS)
    walls = MAPS[map_index]

    player_x = CELL * 1.5
    player_y = CELL * 1.5

    target_x = player_x
    target_y = player_y

    score = 0
    lives = 3

    running = False
    game_over = False

    invulnerable_until = 0

    dots = create_dots()
    monsters = create_monsters()

    draw_maze()
    update_info()
    update_map_label()

    status_label.config(
        text="Yeni harita hazır! Başla butonuna bas!"
    )

# ---------------- ARAYÜZ ----------------
info_label = tk.Label(
    root,
    text="",
    font=("Arial", 14, "bold"),
    fg=YELLOW,
    bg=BG
)
info_label.pack()

map_label = tk.Label(
    root,
    text="",
    font=("Arial", 11, "bold"),
    fg=CYAN,
    bg=BG
)
map_label.pack(pady=3)

status_label = tk.Label(
    root,
    text="Başla butonuna basarak oyunu başlat!",
    font=("Arial", 10),
    fg=WHITE,
    bg=BG
)
status_label.pack(pady=5)

button_frame = tk.Frame(root, bg=BG)
button_frame.pack(pady=8)

tk.Button(
    button_frame,
    text="▶ BAŞLA",
    command=start_game,
    bg="#16a34a",
    fg="white",
    font=("Arial", 11, "bold"),
    width=12
).pack(side="left", padx=5)

tk.Button(
    button_frame,
    text="⏸ DURAKLAT",
    command=pause_game,
    bg="#d97706",
    fg="white",
    font=("Arial", 11, "bold"),
    width=12
).pack(side="left", padx=5)

tk.Button(
    button_frame,
    text="↻ YENİ HARİTA",
    command=restart_game,
    bg="#2563eb",
    fg="white",
    font=("Arial", 11, "bold"),
    width=14
).pack(side="left", padx=5)

# ---------------- OYUNU ÇALIŞTIR ----------------
draw_maze()
update_info()
update_map_label()

game_loop()

root.mainloop()


