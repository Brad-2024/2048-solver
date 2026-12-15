import random
import numpy as np


def merge_rows(rows):

    # Put all the zeros at the end of each row, while keeping the order of the non-zero elements
    order = np.argsort(rows == 0, axis=1, kind="stable")

    # Rearrange the rows according to the order of non-zero elements
    rows = np.take_along_axis(rows, order, axis=1)

    # Initialize an array to hold the merged results
    result = np.zeros_like(rows)

    # Create an index array to keep track of the current position in each row
    index = np.arange(len(rows))

    # Create read and write pointers for each row
    read = np.zeros(len(rows), dtype=int)
    write = np.zeros(len(rows), dtype=int)

    # Initialize an array to hold the points scored for each row
    points = np.zeros(len(rows), dtype=np.int64)

    for _ in range(4):

        # Get the current and next tile values for each row based on the read pointer
        current = rows[index, np.minimum(read, 3)]

        next_tile = rows[index, np.minimum(read + 1, 3)]

        # Determine which rows are not done reading and have a non-zero current tile
        active = (read < 4) & (current != 0)

        # Determine which rows can merge the current and next tile
        merge = active & (read < 3) & (current == next_tile)

        # Update the result array with the merged values for the active rows
        values = np.where(merge, current * 2, current)

        # Update the result array with the new values for the active rows
        result[index[active], write[active]] = values[active]

        # Update the points scored for the active rows based on whether a merge occurred
        points += np.where(merge, values, 0)

        # Update the read and write pointers for the active rows based on whether a merge occurred
        read += np.where(merge, 2, 1)

        # Update the write pointer for the active rows
        write += active

    # Return the merged result and the points scored for each row
    return result, points


def move_boards(boards, direction):

    # create a copy of the boards to transform based on the direction of the move
    transformed = boards

    # flip the boards for up and down moves, and transpose for right and down moves
    if direction in ('up', 'down'):
        transformed = transformed.transpose(0, 2, 1)

    if direction in ('right', 'down'):
        transformed = transformed[:, :, ::-1]

    # reshape the transformed boards into rows for merging
    rows = transformed.reshape(-1, 4)

    # merge the rows and get the points scored for each row
    merged, points = merge_rows(rows)

    # reshape the merged rows back into the original board shape
    result = merged.reshape(-1, 4, 4)

    # reshape the points scored for each row into the original board shape and sum the points for each board
    points = points.reshape(-1, 4).sum(axis=1)

    # flip and transpose the result back to the original orientation based on the direction of the move
    if direction in ('right', 'down'):
        result = result[:, :, ::-1]

    if direction in ('up', 'down'):
        result = result.transpose(0, 2, 1)

    # determine which boards have changed after the move by comparing the result with the original boards
    moved = np.any(result != boards, axis=(1, 2))

    # return the result boards, the points scored for each board, and a boolean array indicating which boards have changed
    return result, points, moved

# board class representing the 2048 game board and its operations
class board:
    allowed_values = [2, 4]
    weights = [0.9, 0.1]

    def __init__(self):
        self.board = np.zeros((4, 4), dtype=np.int64)
        self.score = 0
        self.insert_random()
        self.insert_random()

    # create a copy of the current board state and score
    def copy(self):
        new_board = board.__new__(board)
        new_board.board = self.board.copy()
        new_board.score = self.score
        return new_board

    # put a random tile (2 or 4) in a random empty cell on the board
    def insert_random(self):
        blank_cell = self.get_random_blank()

        if blank_cell is None:
            return False

        i, j = blank_cell

        self.board[i, j] = random.choices(
            self.allowed_values, weights=self.weights
        )[0]

        return True

    # get a random empty cell on the board, or return None if there are no empty cells
    def get_random_blank(self):
        blank_cells = np.argwhere(self.board == 0)

        if len(blank_cells) == 0:
            return None

        return random.choice(blank_cells)

    # print the current board state to the console
    def print_board(self):
        for row in self.get_board():
            print('|'.join(row))
            print('-' * 7)

    # get the current board state as a list of lists, with empty cells represented as spaces
    def get_board(self):
        return np.where(
            self.board == 0, ' ', self.board.astype(str)
        ).tolist()

    # move the tiles on the board in the specified direction, and optionally spawn a new tile
    def move(self, direction, spawn=True):

        if direction not in ('left', 'right', 'up', 'down'):
            return False

        result, points, moved = move_boards(
            self.board[None, :, :], direction
        )

        if not moved[0]:
            return False

        self.board = result[0]

        self.score += int(points[0])

        if spawn:
            self.insert_random()

        return True

    # check if the game is over by checking for empty cells and adjacent cells with the same value
    def is_game_over(self):

        # Check if there are any empty cells
        if np.any(self.board == 0):
            return False

        # Check if there are any adjacent cells with the same value
        horizontal = np.any(
            self.board[:, :-1] == self.board[:, 1:]
        )

        vertical = np.any(
            self.board[:-1, :] == self.board[1:, :]
        )

        return not (horizontal or vertical)

    # check if the player has won by reaching a tile with a value of 2048 or higher
    def win(self):
        return bool(np.any(self.board >= 2048))

    # play the game interactively using keyboard input
    def play(self):
        import keyboard

        i = 1

        self.print_board()

        while not self.is_game_over():
            event = keyboard.read_event()

            # Only respond when a key is pressed down
            if event.event_type != keyboard.KEY_DOWN:
                continue

            key = event.name

            if key in ['left', 'right', 'up', 'down']:
                if self.move(key):
                    print(f"Move {i}:")
                    i += 1
                    self.print_board()
                else:
                    print("Invalid move. Try again.")
            else:
                print("Invalid input. Please press an arrow key.")

        if self.win():
            print("Congratulations! You've reached 2048!")
        else:
            print("Game Over! No more valid moves.")
