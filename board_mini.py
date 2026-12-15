import random
import numpy as np
from game_ui import *


def merge_rows(rows):
    row_width = rows.shape[1]

    order = np.argsort(rows == 0, axis=1, kind="stable")

    rows = np.take_along_axis(rows, order, axis=1)

    result = np.zeros_like(rows)

    index = np.arange(len(rows))

    read = np.zeros(len(rows), dtype=int)
    write = np.zeros(len(rows), dtype=int)

    points = np.zeros(len(rows), dtype=np.int64)

    for _ in range(row_width):

        current = rows[index, np.minimum(read, row_width - 1)]

        next_tile = rows[index, np.minimum(read + 1, row_width - 1)]

        active = (read < row_width) & (current != 0)

        merge = active & (read < row_width - 1) & (current == next_tile)

        values = np.where(merge, current * 2, current)

        result[index[active], write[active]] = values[active]

        points += np.where(merge, values, 0)

        read += np.where(merge, 2, 1)

        write += active

    return result, points


def move_boards(boards, direction):

    transformed = boards

    if direction in ('up', 'down'):
        transformed = transformed.transpose(0, 2, 1)

    if direction in ('right', 'down'):
        transformed = transformed[:, :, ::-1]

    batch_size = boards.shape[0]
    row_count = transformed.shape[1]
    row_width = transformed.shape[2]
    rows = transformed.reshape(-1, row_width)

    merged, points = merge_rows(rows)

    result = merged.reshape(transformed.shape)

    points = points.reshape(batch_size, row_count).sum(axis=1)

    if direction in ('right', 'down'):
        result = result[:, :, ::-1]

    if direction in ('up', 'down'):
        result = result.transpose(0, 2, 1)

    moved = np.any(result != boards, axis=(1, 2))

    return result, points, moved


class board:
    size = 2
    target_tile = 16
    allowed_values = [2, 4]
    weights = [0.9, 0.1]

    def __init__(self):
        self.board = np.zeros((self.size, self.size), dtype=np.int64)
        self.score = 0
        self.insert_random()
        self.insert_random()

    def copy(self):
        new_board = board.__new__(board)
        new_board.board = self.board.copy()
        new_board.score = self.score
        return new_board

    def insert_random(self):
        blank_cell = self.get_random_blank()

        if blank_cell is None:
            return False

        i, j = blank_cell

        self.board[i, j] = random.choices(
            self.allowed_values, weights=self.weights
        )[0]

        return True

    def get_random_blank(self):
        blank_cells = np.argwhere(self.board == 0)

        if len(blank_cells) == 0:
            return None

        return random.choice(blank_cells)

    def print_board(self):
        for row in self.get_board():
            print('|'.join(row))
            print('-' * (7 * len(row)))

    def get_board(self):
        return np.where(
            self.board == 0, ' ', self.board.astype(str)
        ).tolist()

    def merge_line(self, line):
        return self._merge_line(line)[0]

    def _merge_line(self, line):

        row = np.array([
            0 if num == ' ' else int(num)
            for num in line
        ], dtype=np.int64)

        result, points = merge_rows(row.reshape(1, -1))

        result = [
            str(num) if num != 0 else ' '
            for num in result[0]
        ]

        return result, int(points[0])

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

    def win(self):
        return bool(np.any(self.board >= self.target_tile))

    def play(self):
        import keyboard

        i = 1

        self.print_board()

        while not self.is_game_over() and not self.win():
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
            print(f"Congratulations! You've reached {self.target_tile}!")
        else:
            print("Game Over! No more valid moves.")


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Play 2048.")
    parser.add_argument("--terminal", action="store_true", help="Use the terminal interface.")

    if parser.parse_args().terminal:
        board().play()
    else:
        from game_ui import launch

        launch(board)
