"""Play a 2048 game using the exact MDP solver"""

from argparse import ArgumentParser
from time import perf_counter

import numpy as np

from board_mini import board
from mdp import TARGET_TILE, solve_mdp

NUM_TEST = 100
MAX_MOVES = 20
SHOW_BOARD = False

def simulate(max_moves: int = 20, show_boards: bool = True):
    """Run the MDP-selected moves, optionally printing each board. Used AI"""
    if max_moves < 0:
        raise ValueError("max_moves must be non-negative")

    start_time = perf_counter()
    game = board()
    moves_made = 0
    if show_boards:
        print("Starting board:")
        game.print_board()

    while (
        moves_made < max_moves
        and np.max(game.board) < TARGET_TILE
        and not game.is_game_over()
    ):
        win_probability, direction = solve_mdp(game)
        if direction is None:
            break
        if not game.move(direction):
            raise RuntimeError(
                f"Solver selected {direction!r}, but the board rejected the move"
            )

        moves_made += 1
        if show_boards:
            print(
                f"Board after move {moves_made}: {direction} "
                f"(win probability: {win_probability:.3f})"
            )
            game.print_board()

    if np.max(game.board) >= TARGET_TILE:
        result = f"Reached tile {TARGET_TILE}"
    elif game.is_game_over():
        result = "Game over"
    else:
        result = f"Stopped at the {max_moves}-move limit"

    elapsed_time = perf_counter() - start_time
    # print(f"{result} after {moves_made} moves. Final score: {game.score}")
    # print(f"Elapsed time: {elapsed_time:.3f} seconds")
    return game, moves_made, elapsed_time


def evaluate(max_moves: int, show_boards: bool):
    """Evaluate the MDP using a number of simulations"""
    games = []
    moves = []
    times = []
    scores = []
    win_count = 0

    print(f"Evaluating {NUM_TEST} simulations...")
    for i in range(NUM_TEST):
        game, moves_made, elapsed_time = simulate(max_moves, show_boards)
        games.append(game)
        moves.append(moves_made)
        scores.append(game.score)
        times.append(elapsed_time)

    for game in games:
        if game.win():
            win_count = win_count + 1

    avg_time = sum(times) / NUM_TEST
    avg_score = sum(scores) / NUM_TEST
    avg_moves = sum(moves) / NUM_TEST
    win_rate = win_count / NUM_TEST
    print(f"Average Time: {avg_time} Average Score: {avg_score} Average Moves: {avg_moves}")
    print(f"win Rate: {win_rate}")

    print("--------Data--------")
    print(f"Times: {times}\n")
    print(f"Scores: {scores}\n")
    print(f"Moves: {moves}\n")
    
    return moves, times, scores

def main():
    evaluate(MAX_MOVES, SHOW_BOARD)


if __name__ == "__main__":
    main()