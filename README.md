# 2048 Solver

## Introduction

This project investigates how different machine reasoning algorithms perform at playing the tile game 2048.

Two approaches were implemented:

- Markov Decision Process (MDP)
- Expectimax game tree search

The goal is to evaluate how effectively each approach handles the randomness and complexity of 2048 while measuring its win rate, execution time, number of moves, and final game score.

### Dependencies

*Developed and tested using the following versions as of December 15, 2026.*

- Python 3.13
- pandas 3.1.2
- matplotlib 3.11.2
- numpy 2.5.5

### Game Rules

At each turn, the agent selects one of four directions: up, down, left, or right. All tiles move in the selected direction, and adjacent tiles of the same value merge according to the rules of the game.

After a successful move, a random tile is inserted into an empty cell:

- 90% probability of spawning a 2.
- 10% probability of spawning a 4.

The value of each merged tile is added to the game score. The game ends when the agent reaches the target tile or no valid moves remain.

## Algorithm Implementation

### Markov Decision Process

The Markov Decision Process models the game using board states, actions, transition probabilities, and rewards.

The agent determines a policy that maximizes the expected future reward at each state. The discount factor is set to 1, and a reward of 1 is assigned when the board contains the target tile, with a reward of 0 otherwise.

The number of possible states increases rapidly with board size and target tile value. Because of these computational limitations, the MDP experiments were conducted on a 2×2 board with target tiles of 16 and 32.

### Expectimax Game Tree Search

Expectimax searches possible future game states to determine the move with the highest expected heuristic value within a specified search depth.

The algorithm alternates between two types of nodes:

- **MAX nodes:** Select the player move with the highest expected value.
- **CHANCE nodes:** Calculate the weighted expected value of all possible random tile placements.

When the search reaches its depth limit, a heuristic function evaluates the resulting board states. The implementation uses a search depth of 3, representing three complete turns consisting of a player move followed by a random tile insertion.

### Heuristic Function

The evaluation function combines seven weighted features to encourage board flexibility, organized tile placement, and future merging opportunities.

$$
H(B) = 0.1G + 300E + 0.5S + 3C + 100M - 50D - 10^6T
$$

| Component | Description | Weight |
|---|---|---:|
| G | Current game score | 0.1 |
| E | Number of empty cells | 300 |
| S | Snake weight matrix evaluation | 0.5 |
| C | Largest tile value if located in the top-left corner, otherwise 0 | 3 |
| M | Number of adjacent matching nonempty tile pairs | 100 |
| D | Logarithmic smoothness penalty | -50 |
| T | Game-over indicator | -1,000,000 |

The snake weight matrix encourages the agent to arrange tiles in descending order, beginning in the top-left corner.

$$
W = \begin{bmatrix}
15 & 14 & 13 & 12 \\
8 & 9 & 10 & 11 \\
7 & 6 & 5 & 4 \\
0 & 1 & 2 & 3
\end{bmatrix}
$$

Each tile is multiplied by its corresponding positional weight, and the results are summed.

$$
S = \sum_{i=0}^{3}\sum_{j=0}^{3} B_{ij}W_{ij}
$$

The smoothness penalty discourages large differences between neighboring tiles. It is calculated using the absolute difference between the base-2 logarithms of each horizontally or vertically adjacent nonempty tile pair.

$$
D = \sum_{(a,b)\in A(B)} |\log_2(a)-\log_2(b)|
$$

Here, $A(B)$ represents all horizontally and vertically adjacent nonempty tile pairs.

### Performance Optimization

The original Expectimax implementation represented each board as a nested list of strings, created deep copies of individual board states, and stored the entire explored game tree in memory.

The optimized implementation uses NumPy vectorization to reduce computational overhead.

| Original Implementation | Optimized Implementation |
|---|---|
| Nested lists of strings | Numerical NumPy arrays |
| Individual board objects and deep copies | Batched array operations |
| Individual tile movement and merging | Vectorized movement and merging |
| Individual heuristic evaluations | Batched heuristic evaluations |
| Explicitly stored game tree | Game states generated and evaluated as needed |

The optimized implementation represents batches of board states as arrays with dimensions `(N, 4, 4)`, where `N` is the number of boards.

Boards are flattened into rows for vectorized tile merging, and array transformations allow the same merging algorithm to handle all four movement directions.

Previously evaluated branches are not permanently retained in memory. The algorithm still evaluates every legal outcome within its search depth and combines their values using the Expectimax algorithm.

These optimizations reduce the computational cost per game state without changing the exponential growth of the search tree.

### Experiment

Each algorithm configuration was tested over 100 simulations.

| Parameter | MDP | Expectimax |
|---|---|---|
| Board Size | 2×2 | 4×4 |
| Target Tile | 16 and 32 | 2048 |
| Simulations per Configuration | 100 | 100 |

A total of 300 simulations were conducted across the three configurations.

## Results

### Markov Decision Process Results

| Metric | Target Tile: 16 | Target Tile: 32 |
|---|---:|---:|
| Simulations | 100 | 100 |
| Win Rate | 95% | 12% |
| Average Runtime | 0.002870 seconds | 0.003395 seconds |
| Average Moves | 8.07 | 11.63 |
| Average Final Score | 46.52 | 66.60 |

The MDP achieved a 95% win rate when the target tile was 16. Increasing the target tile to 32 reduced the win rate to 12%, while increasing the average number of moves and final game score.

### Expectimax Game Tree Search Results

The Expectimax agent successfully reached the 2048 tile in 78 out of 100 simulations on the standard 4×4 board.

| Metric | All Games | Winning Games |
|---|---:|---:|
| Games | 100 | 78 |
| Average Runtime | 105.58 seconds | 110.18 seconds |
| Average Moves | 1,008.50 | 1,013.29 |
| Average Final Score | 20,046.28 | 20,973.90 |

| Highest Tile Reached | Number of Games |
|---|---:|
| 512 | 3 |
| 1024 | 19 |
| 2048 | 78 |

Overall, the agent reached at least 1024 in 97% of the simulations and successfully reached the target tile in 78% of the simulations.

## Conclusion

The MDP approach was effective for smaller board configurations, particularly when the state space was small enough to compute a policy. However, its computational requirements limited its applicability to the standard 4×4 version of 2048.

Expectimax provides a more practical approach to the larger board by searching to a fixed depth and using a heuristic to evaluate future states rather than computing a policy for the entire state space. NumPy vectorization improves the computational efficiency of this approach by allowing multiple boards to be processed in batches.

## References

- “Solving 2048 with a Markov Decision Process.” jdlm.info, March 18, 2018. [Article](https://jdlm.info/articles/2018/03/18/markov-decision-process-2048.html).
- Nie, Yun, Wenqi Hou, and Yicheng An. “AI Plays 2048.” CS229 Machine Learning Project Report, Stanford University, 2016. [Report](https://cs229.stanford.edu/proj2016/report/NieHouAn-AIPlays2048-report.pdf).
- Rodgers, Philip, and John Levine. “An Investigation into 2048 AI Strategies.” 2014 IEEE Conference on Computational Intelligence and Games. [DOI](https://doi.org/10.1109/CIG.2014.6932920).
- Xiao, Robert. “Writing a 2048 AI.” [Article](https://www.robertxiao.ca/hacking/2048-ai/).
