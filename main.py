from board import *
from game_tree_search import *
import time

def sim_game(depth=3):
    game_start = time.perf_counter()

    game = board()

    move_number = 1

    # game.print_board()

    while not game.is_game_over() and not game.win():

        start = time.perf_counter()

        tree = GameTree(game, depth=depth)

        best_move = tree.get_best_move()

        elapsed = time.perf_counter() - start

        if best_move is None:
            break

        # tree.print_move_values()

        # print(f"Move {move_number}: {best_move}")

        game.move(best_move)

        # game.print_board()

        # print(f"Score: {game.score}")
        # print(f"Search Depth: {depth}")
        # print(f"Nodes Searched: {tree.nodes_searched:,}")
        # print(f"Search Time: {elapsed:.4f}s")

        # print()

        move_number += 1

        del tree

    total_time = time.perf_counter() - game_start

    if game.win():
        print("Game Tree Search won! Reached 2048!")
    else:
        print("Game Tree Search lost. No moves left.")

    print(f"Final Score: {game.score}")
    print(f"Total Moves: {move_number - 1}")
    print(f"Total Time: {total_time:.2f}s")
    print(f"Total Time in Minutes: {total_time / 60:.2f}")
    print(f"Highest Tile: {np.max(game.board)}")

for i in range(100):
    print(f"Simulation {i + 1}:")
    sim_game(depth=3)
    print("=" * 40)
