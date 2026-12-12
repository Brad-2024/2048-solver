from board import *
from copy import deepcopy

class Node:
    def __init__(self, state, node_type="max", move=None,
                 probability=1.0):
        self.state = state
        self.node_type = node_type
        self.move = move
        self.probability = probability
        self.children = []
        self.value = None

    def add_child(self, child):
        self.children.append(child)

class GameTree:
    directions = ['up', 'down', 'left', 'right']

    def __init__(self, game, depth=2):
        self.root = Node(deepcopy(game))
        self.depth = depth

    def generate_children(self, node):

        if node.node_type == "max":

            for direction in self.directions:

                new_state = deepcopy(node.state)

                if new_state.move(direction, spawn=False):

                    child = Node(new_state, node_type="chance", move=direction)

                    node.add_child(child)

        elif node.node_type == "chance":

            blanks = [(i, j) for i in range(4) for j in range (4) if node.state.board[i][j] == ' ']

            if not blanks:
                child = Node(deepcopy(node.state), node_type="max")
                node.add_child(child)
                return

            for i, j in blanks:

                for value, weight in zip(node.state.allowed_values, node.state.weights):

                    new_state = deepcopy(node.state)
                    new_state.board[i][j] = str(value)

                    probability = weight / len(blanks)

                    child = Node(new_state, node_type="max", probability=probability)

                    node.add_child(child)

    def evaluate(self, state):

        grid = state.board

        empty_cells = sum(cell == " " for row in grid for cell in row)

        max_tile = max((int(cell) for row in grid for cell in row if cell != " "), default=0)

        corners = [grid[0][0], grid[0][3], grid[3][0], grid[3][3]]

        corner_bonus = 0

        if str(max_tile) in corners:
            corner_bonus = max_tile * 2

        merge_bonus = 0

        for i in range(4):
            for j in range(4):

                if grid[i][j] == " ":
                    continue

                if i < 3 and grid[i][j] == grid[i+1][j]:
                    merge_bonus += 1

                if j < 3 and grid[i][j] == grid[i][j+1]:
                    merge_bonus += 1

        value = (state.score + empty_cells * 100 + corner_bonus + merge_bonus * 25)

        if state.is_game_over():
            value -= 10000

        return value

    def expectimax(self, node, depth):

        if depth == 0 or node.state.is_game_over():
            node.value = self.evaluate(node.state)
            return node.value

        if not node.children:
            self.generate_children(node)

        if not node.children:
            node.value = self.evaluate(node.state)
            return node.value

        if node.node_type == "max":

            node.value = max(
                self.expectimax(child, depth)
                for child in node.children
            )

        elif node.node_type == "chance":

            node.value = sum(
                child.probability *
                self.expectimax(child, depth - 1)
                for child in node.children
            )

        return node.value

    def get_best_move(self):

        self.expectimax(self.root, self.depth)

        if not self.root.children:
            return None

        best_child = max(self.root.children, key=lambda child: child.value)

        return best_child.move

    def print_move_values(self):

        for child in self.root.children:
            print(f"{child.move}: {child.value:.2f}")

