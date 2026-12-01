import tkinter as tk
from tkinter import messagebox

from logic.game_logic import (
    GENERATION_LIMIT,
    GRID_SIZES,
    neighbor_count,
    next_generation,
)

STEP_DELAY_MS = 700

COLORS = {
    "background": "#f1f3f5",
    "panel": "#ffffff",
    "panel_light": "#f7f8fa",
    "border": "#d2d7dd",
    "text": "#27313b",
    "muted": "#59636e",
    "accent": "#536f8c",
    "alive": "#9bc79b",
    "alive_active": "#afd4af",
    "dead": "#fafbfc",
    "dead_active": "#e8edf1",
    "danger": "#a45454",
}


class GameOfLifeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Conway's Game of Life")
        self.root.configure(bg=COLORS["background"])
        self.root.minsize(1000, 620)
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry(
                f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}+0+0"
            )

        self.grid_size = 4
        self.requested_alive = 5
        self.board = []
        self.generation = 0
        self.started = False
        self.after_id = None
        self.buttons = []
        self.seen_states = set()

        self.build_dashboard()
        self.log_activity(
            "Choose a grid size and click Create empty board to begin."
        )

    def build_dashboard(self):
        header = tk.Frame(self.root, bg=COLORS["background"], padx=24, pady=14)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        tk.Label(
            header,
            text="Conway's Game of Life",
            font=("Segoe UI", 21, "bold"),
            fg=COLORS["text"],
            bg=COLORS["background"],
        ).grid(row=0, column=0, sticky="w", pady=(1, 2))
        tk.Label(
            header,
            text="A simple simulation of cells and their neighbors",
            font=("Segoe UI", 10),
            fg=COLORS["muted"],
            bg=COLORS["background"],
        ).grid(row=1, column=0, sticky="w")

        self.generation_badge = tk.Label(
            header,
            text="Generation 0",
            font=("Segoe UI", 11, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["background"],
        )
        self.generation_badge.grid(row=0, column=1, rowspan=2, sticky="e")

        content = tk.Frame(self.root, bg=COLORS["background"], padx=18)
        content.grid(row=1, column=0, sticky="nsew", pady=(0, 18))
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=0, minsize=235)
        content.columnconfigure(1, weight=1, minsize=360)
        content.columnconfigure(2, weight=0, minsize=310)

        self.build_controls(content)
        self.build_board_panel(content)
        self.build_info_panel(content)

    def make_panel(self, parent, column, title, subtitle=None):
        panel = tk.Frame(
            parent,
            bg=COLORS["panel"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=18,
            pady=18,
        )
        panel.grid(row=0, column=column, sticky="nsew", padx=6)
        panel.columnconfigure(0, weight=1)
        tk.Label(
            panel,
            text=title,
            font=("Segoe UI", 13, "bold"),
            fg=COLORS["text"],
            bg=COLORS["panel"],
        ).grid(row=0, column=0, sticky="w")
        if subtitle:
            tk.Label(
                panel,
                text=subtitle,
                font=("Segoe UI", 9),
                fg=COLORS["muted"],
                bg=COLORS["panel"],
                wraplength=250,
                justify="left",
            ).grid(row=1, column=0, sticky="w", pady=(4, 15))
        return panel

    def build_controls(self, parent):
        panel = self.make_panel(
            parent, 0, "Game setup", "Choose a board size and starting population."
        )
        tk.Label(
            panel,
            text="Grid size",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        ).grid(row=2, column=0, sticky="w", pady=(2, 5))
        self.size_variable = tk.StringVar(value="4 x 4")
        size_menu = tk.OptionMenu(
            panel,
            self.size_variable,
            "4 x 4",
            "6 x 6",
            "8 x 8",
            command=self.update_alive_limit,
        )
        size_menu.config(
            bg=COLORS["panel_light"],
            fg=COLORS["text"],
            activebackground=COLORS["dead_active"],
            activeforeground=COLORS["text"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            relief="solid",
            anchor="w",
            font=("Segoe UI", 10),
        )
        size_menu["menu"].config(
            bg=COLORS["panel"], fg=COLORS["text"], activebackground=COLORS["dead_active"]
        )
        size_menu.grid(row=3, column=0, sticky="ew", pady=(0, 14), ipady=5)

        tk.Label(
            panel,
            text="Living cells to start",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        ).grid(row=4, column=0, sticky="w", pady=(0, 5))
        self.alive_variable = tk.StringVar(value="5")
        self.alive_entry = tk.Entry(
            panel,
            textvariable=self.alive_variable,
            bg=COLORS["panel_light"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="solid",
            bd=1,
            font=("Segoe UI", 11),
        )
        self.alive_entry.grid(row=5, column=0, sticky="ew", ipady=8, pady=(0, 4))
        self.limit_label = tk.Label(
            panel,
            text="Enter a number from 1 to 16",
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        )
        self.limit_label.grid(row=6, column=0, sticky="w", pady=(0, 14))

        self.create_button = self.make_button(
            panel, "Create empty board", self.create_grid_from_setup, COLORS["accent"]
        )
        self.create_button.grid(row=7, column=0, sticky="ew", ipady=7)

        self.setup_status = tk.Label(
            panel,
            text="Build a board to begin.",
            font=("Segoe UI", 10),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
            wraplength=200,
            justify="left",
        )
        self.setup_status.grid(row=8, column=0, sticky="w", pady=(15, 10))

        self.reset_button = self.make_button(
            panel, "New game", self.reset_game, COLORS["panel_light"]
        )
        self.reset_button.grid(row=9, column=0, sticky="ew", ipady=6, pady=(4, 0))

        tk.Label(
            panel,
            text="Click cells to place your starting pattern. The simulation begins automatically when your selection is complete.",
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
            wraplength=205,
            justify="left",
        ).grid(row=10, column=0, sticky="w", pady=(18, 0))

    def build_board_panel(self, parent):
        panel = self.make_panel(
            parent, 1, "Game board", "Click the squares to choose living cells."
        )
        panel.rowconfigure(2, weight=1)
        self.board_status = tk.Label(
            panel,
            text="Build a board to get started",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["panel"],
        )
        self.board_status.grid(row=2, column=0, sticky="n", pady=(0, 10))
        self.grid_frame = tk.Frame(panel, bg=COLORS["panel"], padx=4, pady=4)
        self.grid_frame.grid(row=3, column=0, sticky="nsew")
        panel.rowconfigure(3, weight=1)
        for index in range(8):
            self.grid_frame.rowconfigure(index, weight=1, uniform="board")
            self.grid_frame.columnconfigure(index, weight=1, uniform="board")
        self.draw_board()

        legend = tk.Frame(panel, bg=COLORS["panel"])
        legend.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        tk.Label(
            legend,
            text="●  Alive",
            font=("Segoe UI", 9),
            fg=COLORS["alive"],
            bg=COLORS["panel"],
        ).pack(side="left")
        tk.Label(
            legend,
            text="■  Empty",
            font=("Segoe UI", 9),
            fg=COLORS["muted"],
            bg=COLORS["panel"],
        ).pack(side="right")

    def build_info_panel(self, parent):
        panel = self.make_panel(parent, 2, "Rules and activity", "Each cell checks its eight neighbors.")
        rules = [
            ("Underpopulation", "A living cell with fewer than 2 neighbors dies."),
            ("Survival", "A living cell with 2 or 3 neighbors stays alive."),
            ("Overpopulation", "A living cell with more than 3 neighbors dies."),
            ("Birth", "An empty cell with exactly 3 neighbors becomes alive."),
        ]
        for index, (title, description) in enumerate(rules, start=2):
            card = tk.Frame(panel, bg=COLORS["panel_light"], padx=9, pady=7)
            card.grid(row=index, column=0, sticky="ew", pady=3)
            card.columnconfigure(0, weight=1)
            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 10, "bold"),
                fg=COLORS["text"],
                bg=COLORS["panel_light"],
            ).grid(row=0, column=0, sticky="w")
            tk.Label(
                card,
                text=description,
                font=("Segoe UI", 9),
                fg=COLORS["muted"],
                bg=COLORS["panel_light"],
                wraplength=220,
                justify="left",
            ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        tk.Label(
            panel,
            text="What happens each generation",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text"],
            bg=COLORS["panel"],
        ).grid(row=6, column=0, sticky="w", pady=(13, 6))
        activity_frame = tk.Frame(panel, bg=COLORS["panel_light"])
        activity_frame.grid(row=7, column=0, sticky="nsew")
        panel.rowconfigure(7, weight=1)
        activity_frame.rowconfigure(0, weight=1)
        activity_frame.columnconfigure(0, weight=1)
        self.activity = tk.Text(
            activity_frame,
            height=12,
            wrap="word",
            bg=COLORS["panel"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            selectbackground=COLORS["border"],
            relief="solid",
            bd=1,
            padx=8,
            pady=6,
            font=("Segoe UI", 9),
            state="disabled",
        )
        self.activity.grid(row=0, column=0, sticky="nsew")
        scrollbar = tk.Scrollbar(
            activity_frame, command=self.activity.yview, relief="flat"
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.activity.configure(yscrollcommand=scrollbar.set)
        self.activity.tag_configure("heading", foreground=COLORS["accent"])
        self.activity.tag_configure("birth", foreground="#527b55")
        self.activity.tag_configure("death", foreground=COLORS["danger"])
        self.activity.tag_configure("muted", foreground=COLORS["muted"])

    def make_button(self, parent, text, command, background):
        foreground = COLORS["panel"] if background == COLORS["accent"] else COLORS["text"]
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=background,
            fg=foreground,
            activebackground=COLORS["dead_active"],
            activeforeground=COLORS["text"],
            disabledforeground=COLORS["muted"],
            relief="raised",
            bd=1,
            cursor="hand2",
            font=("Segoe UI", 10),
        )

    def update_alive_limit(self, _selection=None):
        try:
            size = int(self.size_variable.get().split()[0])
        except ValueError:
            return
        maximum = size * size
        self.limit_label.config(text=f"Enter a number from 1 to {maximum}")
        try:
            current = int(self.alive_variable.get())
        except ValueError:
            current = 1
        if current > maximum:
            self.alive_variable.set(str(maximum))

    def create_grid_from_setup(self):
        try:
            self.grid_size = int(self.size_variable.get().split()[0])
            alive = int(self.alive_variable.get().strip())
        except (AttributeError, ValueError):
            messagebox.showerror(
                "Invalid input", "Enter a whole number for the starting alive cells."
            )
            return

        if self.grid_size not in GRID_SIZES:
            messagebox.showerror("Invalid grid", "Choose a 4 x 4, 6 x 6, or 8 x 8 grid.")
            return
        maximum = self.grid_size * self.grid_size
        if alive < 1 or alive > maximum:
            messagebox.showerror("Invalid number", f"Enter a number from 1 to {maximum}.")
            return

        self.stop_timer()
        self.requested_alive = alive
        self.board = [[False for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.generation = 0
        self.started = False
        self.seen_states.clear()
        self.draw_board()
        self.generation_badge.config(text="Generation 0")
        self.board_status.config(text=f"Choose {alive} cells to bring to life")
        self.setup_status.config(text=f"Selected 0 of {alive} starting cells.")
        self.log_activity(
            f"New {self.grid_size} x {self.grid_size} board created. "
            f"Select exactly {alive} starting cells."
        )

    def draw_board(self):
        for child in self.grid_frame.winfo_children():
            child.destroy()
        self.buttons = []
        if not self.board:
            placeholder = tk.Label(
                self.grid_frame,
                text="Your world is waiting\nBuild a board to begin",
                font=("Segoe UI", 16, "bold"),
                fg=COLORS["muted"],
                bg=COLORS["panel"],
                justify="center",
            )
            placeholder.grid(row=0, column=0, rowspan=8, columnspan=8, sticky="nsew")
            return

        for row in range(self.grid_size):
            button_row = []
            for column in range(self.grid_size):
                button = tk.Button(
                    self.grid_frame,
                    text="●" if self.board[row][column] else "",
                    command=lambda r=row, c=column: self.toggle_starting_cell(r, c),
                    bg=COLORS["alive"] if self.board[row][column] else COLORS["dead"],
                    activebackground=(
                        COLORS["alive_active"]
                        if self.board[row][column]
                        else COLORS["dead_active"]
                    ),
                    fg=COLORS["text"],
                    activeforeground=COLORS["text"],
                    disabledforeground=COLORS["text"],
                    relief="raised",
                    bd=1,
                    highlightthickness=1,
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["accent"],
                    cursor="hand2" if not self.started else "arrow",
                    font=("Segoe UI", 18, "bold"),
                )
                button.grid(
                    row=row,
                    column=column,
                    sticky="nsew",
                    padx=3,
                    pady=3,
                    ipadx=7,
                    ipady=7,
                )
                button_row.append(button)
            self.buttons.append(button_row)

    def update_board_colors(self):
        for row in range(self.grid_size):
            for column in range(self.grid_size):
                alive = self.board[row][column]
                self.buttons[row][column].config(
                    text="●" if alive else "",
                    bg=COLORS["alive"] if alive else COLORS["dead"],
                    activebackground=(
                        COLORS["alive_active"] if alive else COLORS["dead_active"]
                    ),
                )

    def selected_alive_count(self):
        return sum(cell for row in self.board for cell in row)

    def toggle_starting_cell(self, row, column):
        if not self.board or self.started:
            return
        if self.board[row][column]:
            self.board[row][column] = False
        elif self.selected_alive_count() < self.requested_alive:
            self.board[row][column] = True
        else:
            self.log_activity(
                f"Selection limit reached: choose exactly {self.requested_alive} cells."
            )
            return

        self.update_board_colors()
        selected = self.selected_alive_count()
        self.setup_status.config(
            text=f"Selected {selected} of {self.requested_alive} starting cells."
        )
        if selected == self.requested_alive:
            self.board_status.config(text="Pattern complete - simulation starting")
            self.start_game()
        else:
            self.board_status.config(
                text=f"Choose {self.requested_alive - selected} more cell(s)"
            )

    def start_game(self):
        if self.started or self.selected_alive_count() != self.requested_alive:
            return
        self.started = True
        self.generation = 0
        self.seen_states = {self.board_state()}
        self.set_board_enabled(False)
        self.generation_badge.config(text="Generation 0")
        self.board_status.config(text="Generation 0 - counting neighbors...")
        self.log_activity(
            f"Simulation started with {self.requested_alive} living cells.",
            "The board is read as one snapshot; all cells update together.",
        )
        self.after_id = self.root.after(STEP_DELAY_MS, self.advance_generation)

    def advance_generation(self):
        self.after_id = None
        if not self.started:
            return

        old_board = self.board
        new_board = next_generation(old_board)
        self.generation += 1
        self.board = new_board
        self.update_board_colors()
        self.generation_badge.config(text=f"Generation {self.generation}")

        details, born, died, alive_count = self.describe_generation(old_board, new_board)
        self.log_activity(
            f"Generation {self.generation}: {alive_count} alive, "
            f"{born} born, {died} died",
            *details,
        )
        self.board_status.config(
            text=f"Generation {self.generation} - {alive_count} living cells"
        )

        if alive_count == 0:
            self.end_game("The board is empty.")
            return

        state = self.board_state()
        if state in self.seen_states:
            self.end_game("The board is stable or has repeated a previous pattern.")
            return
        self.seen_states.add(state)

        if self.generation >= GENERATION_LIMIT:
            self.end_game(f"The {GENERATION_LIMIT}-generation limit was reached.")
            return
        self.after_id = self.root.after(STEP_DELAY_MS, self.advance_generation)

    def describe_generation(self, old_board, new_board):
        details = []
        born = 0
        died = 0
        size = len(old_board)
        for row in range(size):
            for column in range(size):
                neighbors = neighbor_count(old_board, row, column)
                was_alive = old_board[row][column]
                is_alive = new_board[row][column]
                position = f"Cell ({row + 1}, {column + 1})"
                if was_alive and not is_alive:
                    reason = (
                        "underpopulation" if neighbors < 2 else "overpopulation"
                    )
                    details.append(
                        f"{position}: dies - {neighbors} neighbors ({reason})."
                    )
                    died += 1
                elif not was_alive and is_alive:
                    details.append(
                        f"{position}: born - exactly 3 living neighbors."
                    )
                    born += 1
                elif was_alive:
                    details.append(
                        f"{position}: survives — {neighbors} living neighbors."
                    )
                else:
                    details.append(
                        f"{position}: stays dead — {neighbors} neighbors."
                    )
        return details, born, died, sum(cell for row in new_board for cell in row)

    def end_game(self, reason):
        self.started = False
        self.stop_timer()
        self.board_status.config(text=f"Simulation ended at generation {self.generation}")
        self.log_activity(f"Game ended: {reason}")

    def set_board_enabled(self, enabled):
        for row in self.buttons:
            for button in row:
                button.config(
                    state="normal" if enabled else "disabled",
                    cursor="hand2" if enabled else "arrow",
                )

    def board_state(self):
        return tuple(tuple(row) for row in self.board)

    def reset_game(self):
        self.stop_timer()
        self.started = False
        self.seen_states.clear()
        self.board = []
        self.generation = 0
        self.draw_board()
        self.generation_badge.config(text="Generation 0")
        self.board_status.config(text="Build a board to get started")
        self.setup_status.config(text="Build a board to begin.")
        self.log_activity("Game reset. Choose your setup to begin again.")

    def stop_timer(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def log_activity(self, heading, *details):
        self.activity.config(state="normal")
        self.activity.insert("end", heading + "\n", "heading")
        for detail in details:
            if "born" in detail.lower():
                tag = "birth"
            elif "dies" in detail.lower():
                tag = "death"
            else:
                tag = "muted"
            self.activity.insert("end", "  " + detail + "\n", tag)
        self.activity.insert("end", "\n")
        line_count = int(self.activity.index("end-1c").split(".")[0])
        if line_count > 500:
            self.activity.delete("1.0", f"{line_count - 500}.0")
        self.activity.see("end")
        self.activity.config(state="disabled")
