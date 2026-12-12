"""Expectimax move selection for the 2048 board."""

from functools import lru_cache
from math import log2
from typing import Tuple

from board import board


state = Tuple[Tuple[int, ...], ...]
MOVES = ("left", "right", "up", "down")

# Tuneable weight values
EMPTY_COUNT_WEIGHT = 100
MERGE_PAIRS_WEIGHT = 15
SMOOTHNESS_WEIGHT = 2
LARGEST_TILE_WEIGHT = 5
CORNER_BONUS_WEIGHT = 20


class ExpectimaxMDPSolver:
    """Choose a move by searching player moves and random tile spawns."""

    def __init__(self, depth: int):
        # depth: the search depth counts the players moves considered
        # ex. depth = 3 -> evaluates the move being chosen, plus up to 2 later player moves
        # (with random spawns in between)
        # Once the max depth search is reached, the resulting state is heuristically evaluated
        if depth < 1:
            raise ValueError("depth must be at least 1")
            
        self.depth = depth

    def board_to_state(self, board: board):
        """Convert a list board to a tupple state"""
        state = tuple(tuple(board_row) for board_row in board)
        return state

    def state_to_board(self, state: state):
        """Convert a tuple state to a list board"""
        board = [list(state_row) for state_row in state]
        return board


    def best_move(self, game: board):
        """Return the best direction, or None when no move is possible."""

        # convert board state into ints
        int_board = []
        for row in game.get_board():
            int_row = []
            for cell in row:
                if cell == " ":
                    int_row.append(0)
                else:
                    int_row.append(int(cell))
            int_board.append(int_row)

        # convert board into tupple
        state = self.board_to_state(int_board)

        # Create new states after each action
        choices = []
        for direction in MOVES:
            moved_state = self.tuple_move(state, direction)
            if moved_state != state: # if the move changed the board
                # Determine the board value after a random tile
                chance_value = self.chance_value(moved_state, self.depth - 1)
                # Append the value with the associated move
                choices.append((chance_value, direction))

        if not choices: # if no moves were valid
            return None
        # Return the direction with the best value
        return max(choices)[1]

    def value(self, state: state, depth: int):
        """Estimates how good the board state is assuming we can choose the next move"""
        if depth == 0:
            return self.evaluate(state)

        values = []
        for direction in MOVES:
            # find the next state when we move in a direction
            moved_state = self.tuple_move(state, direction)
            # if the state changed from the original
            if moved_state != state:
                # get the value of the moved board after a randomized move
                values.append(self.chance_value(moved_state, depth - 1))
        
       # if no moves can be made, return the heuristic evaluation of the state
        if not values:
            return self.evaluate(state)

        # Otherwise return the best value among the moves made
        return max(values)

    def chance_value(self, state: state, depth: int):
        """Calculates the expected value of the board after a random tile spawn"""

        empty_cells = []
        for row in range(4):
            for column in range(4):
                if state[row][column] == 0:
                    empty_cells.append((row, column))

        # if there are no empty cells, return the value of the board as is
        if not empty_cells:
            return self.value(state, depth)

        expected_value = 0.0
        # for every empty cell
        for row, column in empty_cells:
            # Calcuate the value of all possible random tile spawns
            # on the resulting state after action A
            for index in range(len(board.allowed_values)):
                tile = board.allowed_values[index] # tile 2 or 4
                probability = board.weights[index] # chance 0.9 or 0.1

                spawned_board = self.state_to_board(state)
                spawned_board[row][column] = tile
                spawned_state = self.board_to_state(spawned_board)
                # Sum all values of the probability * value of the state with the spawned empty cell
                expected_value += (probability / len(empty_cells)) * self.value(spawned_state, depth)
        # Return the expected value after random tiles
        return expected_value

    def tuple_move(self, state: state, direction: str):
        """Simulating one 2048 move on a state"""
        result = self.state_to_board(state)

        for line_index in range(4):
            # determine the cells that will be afffected after the move
            cells = []
            if direction == "left":
                for column in range(4):
                    cells.append((line_index, column))
            elif direction == "right":
                # add column backwards
                for column in range(3,-1,-1):
                    cells.append((line_index, column))
            elif direction == "up":
                for row in range(4):
                    cells.append((row, line_index))
            else:
                for row in range(3,-1,-1):
                    cells.append((row, line_index))

            # add pre-merged values to be merged together in a list
            values = []
            for row, column in cells:
                value = state[row][column]
                if value != 0: # remove the empty tiles
                    values.append(state[row][column])

            merged = []

            # loop through the values list and merge them together if there
            # are two adjacent same tiles
            index = 0
            while index < len(values):
                # if the next tile exists and the next tile is equal to the current tile
                if index + 1 < len(values) and values[index] == values[index + 1]:
                    merged.append(values[index] * 2) # merge the tile values together
                    index += 2 # go to the index after the next item
                # else, the tile is alone
                else:
                    merged.append(values[index]) # add back to the merged list
                    index += 1
            # concatenate 0s to the end of the merged list for empty tiles
            merged.extend([0] * (4 - len(merged))) 

            # add all of the cells that have been merged after the move into the result board
            for index in range(len(cells)):
                row, column = cells[index]
                result[row][column] = merged[index]

        result_state = self.board_to_state(result) # return edited board as state
        return result_state

    def evaluate(self, state: state):
        """Score a state on empty space, merge opportunities, smoothness, and tile placement.""" 
        empty_count = 0 # Count the number of empty tiles
        tiles = [] # Save the values of the board state
        for row in state:
            for value in row:
                if value == 0:
                    empty_count += 1
                tiles.append(value)

        # if there are no values in the board
        if not tiles:
            return float(empty_count * EMPTY_COUNT_WEIGHT)

        # Adds a penalty based on how diffferent two neighboring tiles are
        # A larger smoothness is a worse score/larger penalty
        # Ex. tiles 2 and 4 gets a score of 1, tiles 2 and 16 get a score of 3
        smoothness = 0.0
        # Count the number of merge pairs
        merge_pairs = 0
        for row in range(4):
            for column in range(4):
                # get the value of the current tile
                value = state[row][column]
                
                if value == 0: 
                    continue # if the tile is empty the continue

                for next_row, next_column in ((row + 1, column), (row, column + 1),):
                    if next_row == 4 or next_column == 4:
                        continue # if out of bounds, continue

                    # Get the value located at a neighboring tile
                    neighbor = state[next_row][next_column]
                    if neighbor != 0:
                        smoothness += abs(log2(value) - log2(neighbor))
                        if neighbor == value:
                            merge_pairs += 1

        # Check if the largest tile is in one of the corners
        largest_tile = max(tiles) # Grab the largest tile
        corners = (state[0][0], state[0][3], state[3][0], state[3][3])
        corner_bonus = 0 
        if largest_tile in corners:
            corner_bonus = CORNER_BONUS_WEIGHT 

        # return the sum of the heuristic scores
        score = (
            empty_count * EMPTY_COUNT_WEIGHT
            + merge_pairs * MERGE_PAIRS_WEIGHT
            - smoothness * SMOOTHNESS_WEIGHT
            + log2(largest_tile) * LARGEST_TILE_WEIGHT
            + corner_bonus
        )
        return score