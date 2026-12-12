import tkinter as tk
from collections import deque


BACKGROUND = "#10131f"
PANEL = "#1a1f30"
SLOT = "#252c42"
BUTTON = "#2b344d"
BORDER = "#333c54"
TEXT = "#f5f3ff"
MUTED = "#b2bbd3"
ACCENT = "#c4b5fd"
DARK_TEXT = "#17132a"

BOARD_SIZE = 432
TILE_SIZE = 96
TILE_GAP = 8
BOARD_INSET = 12
MOVE_DELAY_MS = 1000
TILE_COLORS = {
    "2": ("#303952", TEXT),
    "4": ("#424c70", TEXT),
    "8": ("#7869b7", "#ffffff"),
    "16": ("#b9a6fa", DARK_TEXT),
    "32": ("#e5aff3", DARK_TEXT),
    "64": ("#f5a9bb", DARK_TEXT),
    "128": ("#ffb586", DARK_TEXT),
    "256": ("#f8ce87", DARK_TEXT),
    "512": ("#f5e18f", DARK_TEXT),
    "1024": ("#c5edab", DARK_TEXT),
    "2048": ("#9aeddc", DARK_TEXT),
}

ARROWS = {"Up": "↑", "Left": "←", "Down": "↓", "Right": "→"}
KEYS = {
    "Up": "up", "Left": "left", "Down": "down", "Right": "right",
    "w": "up", "a": "left", "s": "down", "d": "right",
}


def rounded_rectangle(canvas, x, y, size, radius, color):
    right = x + size
    bottom = y + size
    canvas.create_polygon(
        x + radius, y, right - radius, y, right, y,
        right, y + radius, right, bottom - radius, right, bottom,
        right - radius, bottom, x + radius, bottom, x, bottom,
        x, bottom - radius, x, y + radius, x, y,
        smooth=True, splinesteps=16, fill=color, outline="",
    )


class GameWindow:
    def __init__(self, root, board_factory):
        self.make_board = board_factory
        self._pending_moves = deque()

        root.title("2048")
        root.configure(bg=BACKGROUND)
        root.geometry("824x620")
        root.minsize(788, 584)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        layout = tk.Frame(root, bg=BACKGROUND)
        layout.grid(row=0, column=0)
        layout.columnconfigure(1, minsize=266)

        header = tk.Frame(layout, bg=BACKGROUND)
        header.grid(row=0, column=0, sticky="w", pady=(0, 20))
        tk.Label(header, text="2048", bg=BACKGROUND, fg=TEXT,
                 font=("Segoe UI", -58, "bold"), padx=0, pady=0).pack(anchor="w")
        tk.Label(header, text="Merge matching tiles to reach 2048.", bg=BACKGROUND,
                 fg=MUTED, font=("Segoe UI", -16), padx=0, pady=0).pack(anchor="w")

        restart = tk.Button(
            layout, text="New Game", command=self.new_game, cursor="hand2",
            bg=ACCENT, fg=DARK_TEXT, activebackground="#ded4ff", activeforeground=DARK_TEXT,
            font=("Segoe UI", -15, "bold"), padx=23, pady=9,
            borderwidth=0, highlightthickness=2, highlightbackground=BACKGROUND,
            highlightcolor=TEXT, relief="flat", takefocus=True,
        )
        restart.grid(row=0, column=1, sticky="e", pady=(0, 18))

        self.canvas = tk.Canvas(layout, width=BOARD_SIZE, height=BOARD_SIZE,
                                bg=BACKGROUND, highlightthickness=0)
        self.canvas.grid(row=1, column=0, padx=(0, 24))

        sidebar = tk.Frame(layout, bg=BACKGROUND)
        sidebar.grid(row=1, column=1, sticky="nsew")
        sidebar.columnconfigure((0, 1), weight=1, uniform="stats")
        sidebar.rowconfigure(2, weight=1)
        self.score = self._stat(sidebar, 0, "Score", (0, 5))
        self.moves = self._stat(sidebar, 1, "Moves", (5, 0))

        controls = tk.Frame(sidebar, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        tk.Label(controls, text="Controls", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", -18, "bold")).pack(anchor="w", padx=16, pady=(13, 0))
        tk.Label(controls, text="Arrow keys or WASD", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", -14)).pack(anchor="w", padx=16, pady=(1, 10))

        pad = tk.Frame(controls, bg=PANEL)
        pad.pack(pady=(0, 13))
        for key, row, column in (("Up", 0, 1), ("Left", 1, 0), ("Down", 1, 1), ("Right", 1, 2)):
            button = tk.Button(
                pad, text=ARROWS[key], command=lambda direction=KEYS[key]: self._move(direction),
                font=("Segoe UI", -21), width=3, bg=BUTTON, fg=TEXT,
                activebackground=BORDER, activeforeground=TEXT, cursor="hand2",
                borderwidth=0, highlightthickness=2, highlightbackground=PANEL,
                highlightcolor=ACCENT, relief="flat", takefocus=True,
            )
            button.grid(row=row, column=column, padx=2, pady=2)

        status = tk.Frame(sidebar, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        status.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(14, 0))
        self.status_title = tk.Label(status, bg=PANEL, fg=ACCENT, font=("Segoe UI", -17, "bold"))
        self.status_title.pack(anchor="w", padx=16, pady=(14, 3))
        self.status_detail = tk.Label(status, bg=PANEL, fg=MUTED, font=("Segoe UI", -14),
                                      wraplength=220, justify="left", anchor="w")
        self.status_detail.pack(anchor="w", padx=16, pady=(0, 12))

        for key, direction in KEYS.items():
            root.bind(f"<KeyPress-{key}>", lambda event, move=direction: self._move(move))
            if len(key) == 1:
                root.bind(f"<KeyPress-{key.upper()}>", lambda event, move=direction: self._move(move))

        self.new_game()
        root.focus_set()

    def _stat(self, parent, column, label, padding):
        card = tk.Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        card.grid(row=0, column=column, sticky="ew", padx=padding)
        tk.Label(card, text=label, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", -14)).pack(anchor="w", padx=14, pady=(9, 0))
        value = tk.Label(card, bg=PANEL, fg=TEXT, font=("Segoe UI", -28, "bold"))
        value.pack(anchor="w", padx=14, pady=(0, 9))
        return value

    def new_game(self):
        self.game = self.make_board()
        self.move_count = 0
        self.reached_goal = False
        self._draw_board()
        self._set_status("Ready to play", "Choose a direction to slide the tiles.")

    def _move(self, direction):
        if self.game.is_game_over():
            return

        moved = self.game.move(direction)
        if moved:
            self.move_count += 1
            self.reached_goal = self.reached_goal or self.game.win()
            self._draw_board()

        if self.game.is_game_over():
            detail = (
                "You reached 2048! Start a new game to play again."
                if self.reached_goal else "No moves left. Start a new game to try again."
            )
            self._set_status("Game over", detail)
        elif self.reached_goal:
            self._set_status("You reached 2048!", "Keep playing to build a higher tile.")
        elif moved:
            self._set_status("Game in progress", "A new tile appears after each valid move.")
        else:
            self._set_status("Tiles can't move that way", "Try a different direction.")

    def _set_status(self, title, detail):
        self.status_title.configure(text=title)
        self.status_detail.configure(text=detail)

    def _draw_board(self):
        self.canvas.delete("all")
        rounded_rectangle(self.canvas, 0, 0, BOARD_SIZE, 19, PANEL)
        for row, values in enumerate(self.game.get_board()):
            for column, value in enumerate(values):
                x = BOARD_INSET + column * (TILE_SIZE + TILE_GAP)
                y = BOARD_INSET + row * (TILE_SIZE + TILE_GAP)
                color, foreground = TILE_COLORS.get(value, ("#a0caff", DARK_TEXT))
                rounded_rectangle(self.canvas, x, y, TILE_SIZE, 13, SLOT if value == " " else color)
                if value != " ":
                    font_size = min(42, 138 // len(value))
                    self.canvas.create_text(x + TILE_SIZE / 2, y + TILE_SIZE / 2, text=value,
                                            fill=foreground, font=("Segoe UI", -font_size, "bold"))
        self.score.configure(text=f"{self.game.score:,}")
        self.moves.configure(text=f"{self.move_count:,}")


def make_move(root, window, direction):
    """Queue one direction to run after the previous move and its delay."""
    pending_moves = window._pending_moves
    pending_moves.append(direction)
    if len(pending_moves) > 1:
        return

    def run_next_move():
        window._move(pending_moves[0])
        pending_moves.popleft()
        if pending_moves:
            root.after(MOVE_DELAY_MS, run_next_move)

    root.after(MOVE_DELAY_MS, run_next_move)


def launch(board_factory):
    root = tk.Tk()
    window = GameWindow(root, board_factory)
    make_move(root, window, "up")
    make_move(root, window, "down")
    make_move(root, window, "left")
    make_move(root, window, "right")
    root.mainloop()
