from board import *
from game_tree_search import *
import time

game = board()

move_number = 1

game.print_board()

while not game.is_game_over():

    tree = GameTree(game, depth=3)

    best_move = tree.get_best_move()

    if best_move is None:
        break

    tree.print_move_values()

    print(f"Move {move_number}: {best_move}")

    game.move(best_move)

    game.print_board()

    print(f"Score: {game.score}\n")

    move_number += 1

    del tree

    time.sleep(0.2)

if game.win():
    print("Game Tree Search won! Reached 2048!")
else:
    print("Game Tree Search lost. No moves left.")

print(f"Final Score: {game.score}")