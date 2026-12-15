"""Exact MDP solver using the board movement and spawn rules."""

from functools import lru_cache
from typing import Tuple
import numpy as np
from board_mini import board, move_boards


TARGET_TILE = board.target_tile
MOVES = ("left", "right", "up", "down")
state = Tuple[int, ...]


def board_to_state(board: board):
    """Convert a game board into a state."""
    # Flaten the board to an array [[], []]
    values = np.asarray(board.board)
    # return as a single line tupple ()
    return tuple(int(value) for value in values.reshape(-1))


def solve_mdp(board: board):
    """Return (win_probability, best_direction) for a board instance."""
    return solve_mdp_helper(board_to_state(board))


@lru_cache(maxsize=None)
def solve_mdp_helper(state: state):
    """Recursively evaluates a board state and returns best win probability
        and direction"""
    # if the current state is the target, return a full reward
    if TARGET_TILE in state:
        return 1.0, None

    best_prob = 0.0
    best_action = None

    # For a in A
    for action in MOVES:
        # Get the random states from after s'
        transitions = get_transitions(state, action)
        if not transitions:
            continue

        # Bellman sum: sum(P(s'|s,a) * V(s'))
        expected_prob = sum(
            prob * solve_mdp_helper(next_state)[0]
            for prob, next_state in transitions
        )

        # Pick the best policy: pi(s) = argmax{sum(...)}
        if best_action is None or expected_prob > best_prob:
            best_prob = expected_prob
            best_action = action

    return best_prob, best_action


def get_transitions(state: state, direction: str):
    """Computes the possible next random states for a board and a direction"""
    # Return array type back into ints
    board_array = np.asarray(state)
    # Reshape to be a double array
    board_array = board_array.reshape(1, board.size, board.size)

    result, points, moved = move_boards(board_array, direction)
    if not moved[0]: # if the move did not change the board
        return []

    result = result[0].reshape(-1)
    # find the empty cells after the move
    empty_indices = np.flatnonzero(result == 0)
    transitions = [] # Transitions to states and their probabilities

    # For every empty cell
    for empty_index in empty_indices:
        # Create the next state for each possible random spawn
        for index in range(len(board.allowed_values)):
            tile = board.allowed_values[index]
            probability = board.weights[index]
            
            next_board = result.copy()
            next_board[empty_index] = tile  # Place the emtpy tile
            probability = probability / len(empty_indices) # Calculate the probability of the spawn
            next_state = tuple(int(value) for value in next_board) # Copy to tuple
            transitions.append((probability, next_state)) # Add the probability of the transition

    return transitions
