"""Run an automated 2048 game using the expectimax solver. Used AI"""

from argparse import ArgumentParser
from time import perf_counter

from board import board
from mdp import ExpectimaxMDPSolver


def simulate(depth: int , max_moves: int , show_each_move: bool):
    """Run a game and return the final board and number of moves made."""
    if max_moves < 0:
        raise ValueError("max_moves must be non-negative")

    game = board() # initialize board
    solver = ExpectimaxMDPSolver(depth) # initialize solver
    moves_made = 0
    solver_time = 0.0

    if show_each_move:
        print("Starting board:")
        game.print_board()

    while (
        moves_made < max_moves
        and not game.win()
        and not game.is_game_over()
    ):
        start_time = perf_counter()
        direction = solver.best_move(game)
        solver_time += perf_counter() - start_time
        if direction is None:
            break
        if not game.move(direction):
            raise RuntimeError(
                f"Solver selected {direction!r}, but the board rejected the move"
            )

        moves_made += 1
        if show_each_move:
            print(f"Move {moves_made}: {direction} (score: {game.score})")
            game.print_board()

    if game.win():
        result = "Reached 2048"
    elif game.is_game_over():
        result = "Game over"
    else:
        result = f"Stopped at the {max_moves}-move limit"

    if not show_each_move:
        game.print_board()
    print(f"{result} after {moves_made} moves. Final score: {game.score}")
    print(f"Solver time: {solver_time:.3f} seconds")
    return game, moves_made


def main():
    parser = ArgumentParser(description="Simulate a 2048 game with expectimax.")
    parser.add_argument(
        "--depth",
        type=int,
        default=3,
        help="number of player moves searched (default: 3)",
    )
    parser.add_argument(
        "--max-moves",
        type=int,
        default=1000,
        help="stop after this many moves (default: 1000)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="print only the final board and result",
    )
    args = parser.parse_args()

    print(f"depth: {args.depth} max_moves: {args.max_moves} show_moves: {not args.quiet}")
    simulate(
        depth=args.depth,
        max_moves=args.max_moves,
        show_each_move=not args.quiet,
    )


if __name__ == "__main__":
    main()