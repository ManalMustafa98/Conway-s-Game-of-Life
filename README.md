# Conway's Game of Life

A simple, light-themed Python/Tkinter version of Conway's Game of Life.

## Requirements

- Python 3
- Tkinter (included with standard Python installations on Windows)

## Run the program

From this folder, run:

```powershell
python main.py
```

The app opens maximized and adapts the board and side panels to the available
window size.

## Project layout

- `main.py` starts the application.
- `gui\game_window.py` contains the Tkinter interface.
- `logic\game_logic.py` contains the Game of Life rules and board calculations.
- `test_game_of_life.py` tests the game logic.

## How to play

1. Choose a 4x4, 6x6, or 8x8 board and the number of starting living cells.
2. Select **Build Empty Board**, then click exactly that many cells.
3. As soon as the requested number of cells is selected, the simulation starts
   automatically.
4. Select **New Game** to clear the board and make another pattern.

Green cells are alive and pale cells are empty. The right panel explains each
Game of Life rule and displays a play-by-play decision for every cell at every
generation, including its living-neighbor count and outcome.

## Report

### Rules

For each cell, the program counts the eight neighboring cells, ignoring
positions outside the board.

- A living cell with fewer than 2 or more than 3 living neighbors dies.
- A living cell with 2 or 3 living neighbors survives.
- A dead cell with exactly 3 living neighbors becomes alive.

### Implementation

`next_generation(board)` returns a new board, so every cell's decision is made
from the same prior generation. Tkinter's `after()` timer advances the board
automatically as soon as the requested starting pattern is complete. The
activity panel explains every cell decision as the game runs.

The program stops when the board becomes empty, stabilizes or repeats a
previous state, or reaches the 200-generation limit.

## Test

```powershell
python -m unittest test_game_of_life.py
```

## Executable

The Windows executable is generated at `dist\GameOfLife.exe`. To rebuild it,
install PyInstaller and run:

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name GameOfLife main.py
```
