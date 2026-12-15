from board import *
import numpy as np

# Game tree search implementation for 2048 using expectimax algorithm
class GameTree:
    directions = ['up', 'down', 'left', 'right']

    # create a GameTree object with the current game state, search depth, and batch size for processing
    def __init__(self, game, depth=2, batch_size=4096):

        if depth < 1:
            raise ValueError("Depth must be at least 1")

        if batch_size < 1:
            raise ValueError("Batch size must be at least 1")

        # store the current game state and score
        self.root = game.board.copy()[None, :, :]
        self.score = np.array([game.score], dtype=np.int64)

        # store the allowed values and their corresponding weights for random tile generation
        self.allowed_values = np.array(game.allowed_values)
        self.weights = np.array(game.weights)

        # store the search depth and batch size for processing
        self.depth = depth
        self.batch_size = batch_size

        # initialize a dictionary to store the expected values of each move and a counter for the number of nodes searched
        self.move_values = {}
        self.nodes_searched = 0

    # generate all possible child boards from the current boards by inserting allowed values into empty cells
    def generate_children(self, boards):

        # flatten the board from 4x4 to 16 for easier processing
        flat = boards.reshape(-1, 16)

        # get the number of empty cells in each board
        empty_counts = np.sum(flat == 0, axis=1)

        # find which boards contain empty cells and the positions of those cells
        parents, positions = np.where(flat == 0)

        # get the number of allowed values that can spawn in each empty cell
        num_values = len(self.allowed_values)

        # get the parent boards for the spawned children
        parents = np.repeat(parents, num_values)

        # get the position of the empty cells for each spawned child
        positions = np.repeat(positions, num_values)

        # create a copy of the parent board for each possible random tile placement
        children = flat[parents]

        # insert the possible tile values into their corresponding empty cells
        children[np.arange(len(children)), positions] = np.tile(
            self.allowed_values, len(children) // num_values
        )

        # calculate the probability of each child based on tile value and empty cell count
        probabilities = np.tile(
            self.weights, len(children) // num_values
        ) / empty_counts[parents]

        # reshape the children back to the original 4x4 format and return them along with their probabilities and parent indices
        return children.reshape(-1, 4, 4), probabilities, parents


    # evaluate the quality of each board in the batch
    def evaluate(self, boards, scores):

        # calculate the number of empty cells
        empty_cells = np.sum(boards == 0, axis=(1, 2))

        # get the maximum tile value in each board
        max_tiles = np.max(boards, axis=(1, 2))

        # snake pattern matrix
        snake_weights = np.array([
            [15, 14, 13, 12],
            [ 8,  9, 10, 11],
            [ 7,  6,  5,  4],
            [ 0,  1,  2,  3]
        ])

        # calculate the snake matrix bonus for each board
        snake_bonus = np.sum(
            boards * snake_weights, axis=(1, 2)
        )

        # reward the largest tile being in the top left
        corner_bonus = np.where(
            boards[:, 0, 0] == max_tiles,
            max_tiles,
            0
        )

        # convert tiles to logarithmic values
        log_boards = np.log2(np.maximum(boards, 1))

        # smoothness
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

        # possible merges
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

        # loss penalty
        game_over = (empty_cells == 0) & (merge_bonus == 0)

        # heuristic score calculation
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

    # recursively search the game tree using the expectimax algorithm to find the best move
    def expectimax(self, boards, scores, depth, node_type):

        if len(boards) == 0:
            return np.array([], dtype=float)

        # process large groups of boards in smaller batches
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

        # if the search depth is 0, evaluate the boards and return their heuristic scores
        if depth == 0:
            return self.evaluate(boards, scores)

        # if the current node is a max node
        if node_type == "max":

            # initialize an array to store the expected values of each board
            values = np.full(len(boards), -np.inf)

            # array to track which boards have valid moves
            has_move = np.zeros(len(boards), dtype=bool)

            # look at each possible direction and calculate the expected value of the resulting child boards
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

            # evaluate boards with no valid moves
            if np.any(~has_move):

                values[~has_move] = self.evaluate(
                    boards[~has_move],
                    scores[~has_move]
                )

            return values

        # if the current node is a chance node
        elif node_type == "chance":

            # generate all possible child boards and their probabilities based on random tile spawns
            children, probabilities, parents = (
                self.generate_children(boards)
            )

            # recursively call expectimax on the child boards to get their expected values, and weight them by their
            # probabilities to get the expected value of the parent boards
            child_values = self.expectimax(
                children,
                scores[parents],
                depth - 1,
                "max"
            )

            # calculate the expected value of each parent board by summing the weighted values of its children
            values = np.bincount(
                parents,
                weights=probabilities * child_values,
                minlength=len(boards)
            )

            # handle boards without any empty cells
            full = np.all(boards != 0, axis=(1, 2))

            if np.any(full):

                # recursively call expectimax on the full boards to get their expected values
                values[full] = self.expectimax(
                    boards[full],
                    scores[full],
                    depth - 1,
                    "max"
                )

            # return the expected values of the parent boards
            return values

    def get_best_move(self):

        best_move = None
        best_value = -np.inf

        # initialize a dictionary to store the expected values of each move and a counter for the number of nodes searched
        self.move_values = {}
        self.nodes_searched = 0

        # search through each direction and calculate the expected value of the resulting child boards using expectimax
        for direction in self.directions:

            # generate the child boards resulting from moving in the current direction
            children, points, valid = move_boards(
                self.root, direction
            )

            # if there are no valid moves in this direction, skip to the next direction
            if not valid[0]:
                continue

            # recursively call expectimax on the child boards to get their expected values
            value = self.expectimax(
                children,
                self.score + points,
                self.depth,
                "chance"
            )[0]

            # store the expected value of the current move in the move_values dictionary
            self.move_values[direction] = value

            # if the expected value of the current move is greater than the best value found so far,
            # update the best value and best move
            if value > best_value:

                best_value = value

                best_move = direction

        return best_move

    def print_move_values(self):

        for move, value in self.move_values.items():
            print(f"{move}: {value:.2f}")
