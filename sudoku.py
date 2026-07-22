"""
Sudoku engine: solve, generate, and grade puzzles.

Board representation: list of 9 lists of 9 ints, 0 = empty.
"""

import random


def _box_index(r, c):
    return (r // 3) * 3 + (c // 3)


def candidates(board, r, c):
    """Legal digits for cell (r, c) given current board state."""
    if board[r][c] != 0:
        return set()
    used = set(board[r]) | {board[i][c] for i in range(9)}
    br, bc = 3 * (r // 3), 3 * (c // 3)
    used |= {board[br + i][bc + j] for i in range(3) for j in range(3)}
    return set(range(1, 10)) - used


def find_best_cell(board):
    """Pick the empty cell with the fewest candidates (MRV heuristic).

    Returns (r, c, candidate_set) or None if the board is full.
    Reduces backtracking blowup versus scanning left-to-right.
    """
    best = None
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                cands = candidates(board, r, c)
                if best is None or len(cands) < len(best[2]):
                    best = (r, c, cands)
                if len(cands) == 0:
                    return best  # dead end, bail early
    return best


def is_consistent(board):
    """Check that the *given* clues have no duplicate in any row/col/box.
    Does not check completeness, only that what's filled in isn't already
    contradictory (e.g. two 5s in the same row).
    """
    for i in range(9):
        row = [v for v in board[i] if v != 0]
        col = [board[r][i] for r in range(9) if board[r][i] != 0]
        if len(row) != len(set(row)) or len(col) != len(set(col)):
            return False
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = [board[br + i][bc + j] for i in range(3) for j in range(3)
                   if board[br + i][bc + j] != 0]
            if len(box) != len(set(box)):
                return False
    return True


def solve(board, count_limit=1):
    """Backtracking solver with MRV heuristic.

    Returns a list of up to `count_limit` distinct solved boards (deep copies).
    An empty list means no solution (including when the input clues already
    contain a contradiction).
    """
    if not is_consistent(board):
        return []

    solutions = []

    def backtrack():
        if len(solutions) >= count_limit:
            return
        cell = find_best_cell(board)
        if cell is None:
            solutions.append([row[:] for row in board])
            return
        r, c, cands = cell
        for val in cands:
            board[r][c] = val
            backtrack()
            board[r][c] = 0
            if len(solutions) >= count_limit:
                return

    backtrack()
    return solutions


def count_solutions(board, limit=2):
    """How many solutions exist, capped at `limit` (for uniqueness checks)."""
    return len(solve([row[:] for row in board], count_limit=limit))


def _full_solved_board():
    """Build a randomized, fully solved board by solving an empty grid
    with shuffled candidate order."""
    board = [[0] * 9 for _ in range(9)]

    def backtrack():
        cell = find_best_cell(board)
        if cell is None:
            return True
        r, c, cands = cell
        for val in random.sample(list(cands), len(cands)):
            board[r][c] = val
            if backtrack():
                return True
            board[r][c] = 0
        return False

    backtrack()
    return board


DIFFICULTY_GIVENS = {"easy": 36, "medium": 30, "hard": 24}


def generate(difficulty="medium"):
    """Generate a puzzle with a unique solution at the given difficulty."""
    if difficulty not in DIFFICULTY_GIVENS:
        raise ValueError(f"difficulty must be one of {list(DIFFICULTY_GIVENS)}")

    solved = _full_solved_board()
    puzzle = [row[:] for row in solved]
    target_givens = DIFFICULTY_GIVENS[difficulty]

    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    givens = 81
    for r, c in cells:
        if givens <= target_givens:
            break
        backup = puzzle[r][c]
        puzzle[r][c] = 0
        if count_solutions(puzzle, limit=2) != 1:
            puzzle[r][c] = backup  # removing this cell broke uniqueness
        else:
            givens -= 1

    return puzzle


def pretty(board):
    lines = []
    for i, row in enumerate(board):
        if i % 3 == 0 and i != 0:
            lines.append("------+-------+------")
        cells = []
        for j, v in enumerate(row):
            if j % 3 == 0 and j != 0:
                cells.append("|")
            cells.append(str(v) if v != 0 else ".")
        lines.append(" ".join(cells))
    return "\n".join(lines)


if __name__ == "__main__":
    for level in ("easy", "medium", "hard"):
        puzzle = generate(level)
        print(f"\n=== {level.upper()} PUZZLE ===")
        print(pretty(puzzle))
        solutions = solve([row[:] for row in puzzle], count_limit=2)
        print(f"\nSolutions found: {len(solutions)}")
        print(pretty(solutions[0]))
