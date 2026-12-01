import tkinter as tk

from gui.game_window import GameOfLifeApp


def main():
    root = tk.Tk()
    GameOfLifeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
