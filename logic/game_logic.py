GRID_SIZES = (4, 6, 8)
GENERATION_LIMIT = 200


def neighbor_count(board, row, column):
    """Count living cells in the eight surrounding positions."""
    size = len(board)
    return sum(
        1
        for row_offset in (-1, 0, 1)
        for column_offset in (-1, 0, 1)
        if (row_offset != 0 or column_offset != 0)
        and 0 <= row + row_offset < size
        and 0 <= column + column_offset < size
        and board[row + row_offset][column + column_offset]
    )


def next_generation(board):
    """Return the next Game of Life board using simultaneous updates."""
    size = len(board)
    next_board = [[False for _ in range(size)] for _ in range(size)]

    for row in range(size):
        for column in range(size):
            neighbors = neighbor_count(board, row, column)
            if board[row][column]:
                next_board[row][column] = neighbors in (2, 3)
            else:
                next_board[row][column] = neighbors == 3

    return next_board
