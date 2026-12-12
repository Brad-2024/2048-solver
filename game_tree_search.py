from board import *
import numpy as np


class GameTree:
    directions = ['up', 'down', 'left', 'right']

    def __init__(self, game, depth=2, batch_size=4096):

        if depth < 1:
            raise ValueError("Depth must be at least 1")

        if batch_size < 1:
            raise ValueError("Batch size must be at least 1")

        self.root = game.board.copy()[None, :, :]
        self.score = np.array([game.score], dtype=np.int64)

        self.allowed_values = np.array(game.allowed_values)
        self.weights = np.array(game.weights)

        self.depth = depth
        self.batch_size = batch_size

        self.move_values = {}
        self.nodes_searched = 0

    def generate_children(self, boards):

        flat = boards.reshape(-1, 16)

        empty_counts = np.sum(flat == 0, axis=1)

        parents, positions = np.where(flat == 0)

        num_values = len(self.allowed_values)

        parents = np.repeat(parents, num_values)

        positions = np.repeat(positions, num_values)

        children = flat[parents]

        children[np.arange(len(children)), positions] = np.tile(
            self.allowed_values, len(children) // num_values
        )

        probabilities = np.tile(
            self.weights, len(children) // num_values
        ) / empty_counts[parents]

        return children.reshape(-1, 4, 4), probabilities, parents


    def evaluate(self, boards, scores):

        empty_cells = np.sum(boards == 0, axis=(1, 2))

        max_tiles = np.max(boards, axis=(1, 2))

        # Snake pattern
        snake_weights = np.array([
            [15, 14, 13, 12],
            [ 8,  9, 10, 11],
            [ 7,  6,  5,  4],
            [ 0,  1,  2,  3]
        ])

        snake_bonus = np.sum(
            boards * snake_weights, axis=(1, 2)
        )

        # Reward the largest tile being in the top left
        corner_bonus = np.where(
            boards[:, 0, 0] == max_tiles,
            max_tiles,
            0
        )

        # Convert tiles to logarithmic values
        log_boards = np.log2(np.maximum(boards, 1))

        # Smoothness
        horizontal_diff = np.abs(
            np.diff(log_boards, axis=2)
        )

        vertical_diff = np.abs(
            np.diff(log_boards, axis=1)
        )

        horizontal_valid = (
            (boards[:, :, :-1] != 0) &
            (boards[:, :, 1:] != 0)
        )

        vertical_valid = (
            (boards[:, :-1, :] != 0) &
            (boards[:, 1:, :] != 0)
        )

        smoothness = (
            np.sum(horizontal_diff * horizontal_valid, axis=(1, 2)) +
            np.sum(vertical_diff * vertical_valid, axis=(1, 2))
        )

        # Possible merges
        horizontal = (
            (boards[:, :, :-1] == boards[:, :, 1:]) &
            (boards[:, :, :-1] != 0)
        )

        vertical = (
            (boards[:, :-1, :] == boards[:, 1:, :]) &
            (boards[:, :-1, :] != 0)
        )

        merge_bonus = (
            np.sum(horizontal, axis=(1, 2)) +
            np.sum(vertical, axis=(1, 2))
        )

        game_over = (empty_cells == 0) & (merge_bonus == 0)

        values = (
            scores * 0.1 +
            empty_cells * 300 +
            snake_bonus * 0.5 +
            corner_bonus * 3 +
            merge_bonus * 100 -
            smoothness * 50 -
            game_over * 1000000
        )

        return values

    def expectimax(self, boards, scores, depth, node_type):

        if len(boards) == 0:
            return np.array([], dtype=float)

        # Process large groups of boards in smaller batches
        if len(boards) > self.batch_size:

            return np.concatenate([
                self.expectimax(
                    boards[i:i + self.batch_size],
                    scores[i:i + self.batch_size],
                    depth,
                    node_type
                )
                for i in range(0, len(boards), self.batch_size)
            ])

        self.nodes_searched += len(boards)

        if depth == 0:
            return self.evaluate(boards, scores)

        if node_type == "max":

            values = np.full(len(boards), -np.inf)

            has_move = np.zeros(len(boards), dtype=bool)

            for direction in self.directions:

                children, points, valid = move_boards(
                    boards, direction
                )

                if not np.any(valid):
                    continue

                child_values = self.expectimax(
                    children[valid],
                    scores[valid] + points[valid],
                    depth,
                    "chance"
                )

                values[valid] = np.maximum(
                    values[valid], child_values
                )

                has_move |= valid

            # Evaluate boards with no valid moves
            if np.any(~has_move):

                values[~has_move] = self.evaluate(
                    boards[~has_move],
                    scores[~has_move]
                )

            return values

        elif node_type == "chance":

            children, probabilities, parents = (
                self.generate_children(boards)
            )

            child_values = self.expectimax(
                children,
                scores[parents],
                depth - 1,
                "max"
            )

            values = np.bincount(
                parents,
                weights=probabilities * child_values,
                minlength=len(boards)
            )

            # Handle boards without any empty cells
            full = np.all(boards != 0, axis=(1, 2))

            if np.any(full):

                values[full] = self.expectimax(
                    boards[full],
                    scores[full],
                    depth - 1,
                    "max"
                )

            return values

    def get_best_move(self):

        best_move = None
        best_value = -np.inf

        self.move_values = {}
        self.nodes_searched = 0

        for direction in self.directions:

            children, points, valid = move_boards(
                self.root, direction
            )

            if not valid[0]:
                continue

            value = self.expectimax(
                children,
                self.score + points,
                self.depth,
                "chance"
            )[0]

            self.move_values[direction] = value

            if value > best_value:

                best_value = value

                best_move = direction

        return best_move

    def print_move_values(self):

        for move, value in self.move_values.items():
            print(f"{move}: {value:.2f}")
