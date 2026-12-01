GRID_SIZES = (4, 6, 8)
GENERATION_LIMIT = 200


def neighbor_count(board, row, column):
    size = len(board)
    count = 0

    for i in range(-1, 2):
        for j in range(-1, 2):

            if i == 0 and j == 0:
                continue

            r = row + i
            c = column + j

            if 0 <= r < size and 0 <= c < size:
                if board[r][c]:
                    count += 1

    return count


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
