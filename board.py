import random
import time
from game_ui import *


class board:
    allowed_values = [2, 4]
    weights = [0.9, 0.1]
    def __init__(self):
        self.board = [[' ' for _ in range(4)] for _ in range(4)]
        self.score = 0
        self.insert_random()
        self.insert_random()

    def insert_random(self):
        blank_cell = self.get_random_blank()
        if blank_cell is None:
            return False
        i, j = blank_cell
        self.board[i][j] = str(random.choices(self.allowed_values, weights=self.weights)[0])
        return True

    def get_random_blank(self):
        blank_cells = [(i, j) for i in range(4) for j in range(4) if self.board[i][j] == ' ']
        if not blank_cells:
            return None
        return random.choice(blank_cells)

    def print_board(self):
        for row in self.board:
            print('|'.join(row))
            print('-' * 7)

    def get_board(self):
        return self.board

    def merge_line(self, line):
        return self._merge_line(line)[0]

    def _merge_line(self, line):
        line = [num for num in line if num != ' ']

        result = []
        points = 0
        i = 0
        while i < len(line):
            if i + 1 < len(line) and line[i] == line[i + 1]:
                value = int(line[i]) * 2
                result.append(str(value))
                points += value
                i += 2
            else:
                result.append(line[i])
                i += 1

        result += [' '] * (4 - len(result))
        return result, points

    def move(self, direction, spawn=True):
        if direction not in ('left', 'right', 'up', 'down'):
            return False

        horizontal = direction in ('left', 'right')
        indices = range(3, -1, -1) if direction in ('right', 'down') else range(4)
        moved = False

        for line in range(4):
            cells = [(line, i) if horizontal else (i, line) for i in indices]
            original = [self.board[row][column] for row, column in cells]
            merged, points = self._merge_line(original)
            if merged != original:
                moved = True
                self.score += points
                for (row, column), value in zip(cells, merged):
                    self.board[row][column] = value

        if moved and spawn:
            self.insert_random()

        return moved


    def is_game_over(self):
        # Check if there are any empty cells
        for i in range(4):
            for j in range(4):
                if self.board[i][j] == ' ':
                    return False

        # Check if there are any adjacent cells with the same value
        for i in range(4):
            for j in range(4):
                if i < 3 and self.board[i][j] == self.board[i + 1][j]:
                    return False
                if j < 3 and self.board[i][j] == self.board[i][j + 1]:
                    return False

        return True

    def win(self):
        for i in range(4):
            for j in range(4):
                if self.board[i][j] == '2048':
                    return True
        return False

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


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Play 2048.")
    parser.add_argument("--terminal", action="store_true", help="Use the terminal interface.")
    if parser.parse_args().terminal:
        board().play()
    else:
        from game_ui import launch

        launch(board)
