# ExTetris_Rand

A Tetris variant written in pure Python 3 with `tkinter`. Besides the seven classic tetrominoes, the game throws randomly generated six-cell pieces at you (their share grows with your score), and a built-in editor lets you draw your own pieces and add them to the game while it runs.

Built as a university course project: object-oriented, functional where it counts, and designed to be easy to extend.

## Features

- 16 x 20 board with left, right and down moves and clockwise / counter-clockwise rotation
- 7 classic tetrominoes plus randomly generated **hexominoes** (6 connected cells)
- Progressive difficulty: the more you score, the more hexominoes appear
- Triangular scoring with a streak multiplier
- Next-piece preview
- Pause / play, New Game (with confirmation) and a speed slider (0.1x to 5x)
- Key help window
- **Piece creator**: click out your own shape on a 5 x 5 grid; it is validated and added to the piece pool for the rest of the session
- Game over screen drawn with block letters

## Requirements

- Python **3.10 or newer** (the code uses the `match` statement); developed and run on Python 3.14
- Standard library only: `tkinter`, `random`, `copy`, `math`, `collections`
- Tcl/Tk, which `tkinter` needs. On Debian / Ubuntu it is a separate package: `sudo apt install python3-tk`
- A desktop display (the game is a GUI program and will not run headless)

No third-party packages, no network access, and no files are read or written.

## Running

```bash
python Main.py
```

Run it from the project folder so the modules can import each other.

## Controls

| Key / button | Action |
|---|---|
| Left / Right arrow | Move the piece sideways |
| Down arrow | Move the piece down one row |
| `g` | Rotate counter-clockwise |
| `h` | Rotate clockwise |
| Pause / Play button | Suspend or resume the game |
| New Game button | Restart (asks for confirmation unless the game is over) |
| Move Set button | Open the key help window |
| Create Piece button | Open the piece creator |
| Speed slider | Change how fast pieces fall |

Keys are ignored while the game is paused or over. The Move Set and Create Piece windows pause the game while open and resume it afterwards, unless it was already paused.

## How the game works

**Ticks.** A tick is one gravity step. On each tick the piece tries to move down. If it cannot, it locks into the board, full rows are cleared, the next piece spawns, and the game-over check runs. Key presses are handled separately as events, not on ticks.

**Scoring.** Clearing `n` rows with one piece scores `n(n+1)/2` times the current multiplier, so at 1X that is 100, 300, 600 and 1000 for one, two, three and four rows.

**Multiplier.** A streak counts consecutive pieces that each cleared at least one row. From the third piece of a streak the multiplier is `streak - 1` (2X, 3X, ...). A piece that clears nothing resets it to 1X. The multiplier used for a clear is the one from before that piece's streak update.

**Difficulty.** `difficulty = min(10, floor(sqrt(score / 1000)))`. It is the number of tenths of newly rolled pieces that are generated hexominoes: 0 means classic pieces only, 10 means hexominoes only. Difficulty is independent of the speed slider.

**Next piece.** The next piece is rolled one lock ahead and shown in the preview. A difficulty change therefore affects the piece *after* the one in the preview.

**Piece pool.** When a piece is not a hexomino, it is drawn uniformly from one list that holds the 7 classic pieces and every custom piece added this session, so each piece in the list is equally likely.

**Hexomino generator.** Pieces are grown inside a 4 x 4 box. Start from a random cell, then repeatedly pick an existing cell and add a random neighbouring cell (diagonals count) until there are six. Connectivity is guaranteed by construction. The shape is then normalised so its top-left cell sits at row 0, column 0.

## Piece creator

Click cells on the 5 x 5 grid to select or unselect them, then press Save. A shape is accepted only if:

1. at least `Pieces.MIN_CELL_REQUIREMENT` cells (3 by default) are selected, and
2. every cell is connected to the others by sides or diagonals (checked with a breadth-first flood fill).

On success the shape is normalised, its bounding box size is computed, and it is appended to the piece pool. Custom pieces last until the program closes. If a shape is rejected, a message explains why and the editor stays open with your selection intact.

## Project structure

```
Main.py          entry point: builds the window and the game, wires buttons and callbacks
Game.py          Game: state and rules (board, current/next piece, movement, rotation,
                 collision, row clearing, score, difficulty, ticks, pause/resume)
GameWindow.py    Display, PieceEditor, GameWindow: everything drawn on screen
Pieces.py        Pieces: piece data, piece factory, shape validation and the piece pool
```

### Classes

| Class | Responsibility |
|---|---|
| `Pieces` | Never instantiated. Holds the classic pieces and the shared piece pool; picks pieces (`piece_maker`), generates hexominoes, validates and normalises editor shapes (`grid_to_piece`, `is_connected`). |
| `Display` (extends `tk.Canvas`) | A grid-based drawing surface with `draw_cell`, `draw_piece`, `draw_grid` and `clear`. Used for the board, the preview and the editor grid. |
| `PieceEditor` (extends `tk.Toplevel`) | The modal piece-creation window. Owns its 5 x 5 selection matrix, handles clicks, Clear and Save. |
| `GameWindow` | Builds the main window layout (board, preview, labels, slider, buttons) and provides display operations such as `show_next`, `game_over_screen` and the key help window. |
| `Game` | Owns all game state and rules. Talks to the screen only through `GameWindow`. |

`Main.py` is a module with a `main()` function rather than a class.

### Design notes

- **Logic is separate from display.** `Game` never touches a widget directly, and `GameWindow` / `Display` never apply game rules. State changes reach the buttons through an `on_state_change` callback, so `Game` stays free of widgets.
- **The board is data.** It is a 20 x 16 matrix of 0 / 1. The screen is redrawn from that data after every change; canvas items are never moved.
- **A piece is plain data:** a tuple `(cells, N)`, where `cells` are `(row, col)` offsets inside an `N x N` box. A reference point (the box's top-left corner) places it on the board.
- **One legality check.** `Game.is_Legal` decides whether a set of cells is inside the board and free. Walls, floor, landed blocks, rotation and the game-over test all go through it.
- **Rotation** maps `(r, c)` to `(c, N-1-r)` clockwise and `(N-1-c, r)` counter-clockwise inside the piece's own box. An illegal rotation is simply refused (there is no wall kick).
- **One event loop, no threads.** Ticks use `root.after`; key presses and ticks run one at a time to completion, so there are no races.

## Customising

All of these are plain edits in the code:

- Classic pieces: `Pieces.base_tetrominos`
- Minimum cells for custom pieces: `Pieces.MIN_CELL_REQUIREMENT`
- Hexomino size and box: the loop condition and bounds in `Pieces._random_piece_generator`
- Base fall delay: `BASE_GAME_TICK_DELAY` in `Game.py` (milliseconds at 1x speed)
- Board size, cell size and spacing: constructor arguments of `GameWindow`

## Known limitations

- Only the 16 x 20 board is supported, because the game over letters are laid out for it, even though the board size is a constructor parameter.
- The window is not resizable.
- Custom pieces are not saved between sessions.
- No wall kick for rotation and no hard drop.
- Saving the same custom shape twice adds it twice, which makes it twice as likely.

## Testing

Checks were done with print-based tracing and small assert scripts, including a 100,000-piece run of the piece generator that verifies every piece is connected and normalised, and hand-written asserts for `is_connected` and `grid_to_piece` (valid shapes, too few cells, disconnected shapes, diagonal-only connections).

## Author

Pranjal Sharma, Principles of Programming Languages course project.
