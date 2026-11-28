import random

from flask import Flask, render_template, request, session

app = Flask(__name__)
app.secret_key = "sudoku-secret-key-change-me"

# A valid completed grid used as the base for generating new puzzles
BASE_SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9]
]


def generate_puzzle(clues=32):
    """Return a new (puzzle, solution) pair with the given number of clues."""
    grid = [row[:] for row in BASE_SOLUTION]

    # Shuffle the digits 1-9
    digits = list(range(1, 10))
    random.shuffle(digits)
    mapping = {i + 1: digits[i] for i in range(9)}
    grid = [[mapping[v] for v in row] for row in grid]

    # Shuffle the three row bands
    bands = [0, 3, 6]
    random.shuffle(bands)
    grid = [grid[b + i] for b in bands for i in range(3)]

    # Shuffle rows inside each band
    new_grid = []
    for b in range(0, 9, 3):
        rows = [b, b + 1, b + 2]
        random.shuffle(rows)
        new_grid.extend(grid[r] for r in rows)
    grid = new_grid

    # Shuffle the three column stacks
    stacks = [0, 3, 6]
    random.shuffle(stacks)
    col_order = [s + i for s in stacks for i in range(3)]

    # Shuffle columns inside each stack
    final_cols = []
    for s in range(0, 9, 3):
        cols = col_order[s:s + 3]
        random.shuffle(cols)
        final_cols.extend(cols)

    grid = [[row[c] for c in final_cols] for row in grid]

    solution = [row[:] for row in grid]

    # Remove cells to create the puzzle
    puzzle = [row[:] for row in solution]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    for r, c in cells[:81 - clues]:
        puzzle[r][c] = 0

    return puzzle, solution


def create_entries(puzzle):
    """Create an input board that keeps the puzzle clues."""
    return [
        [str(puzzle[r][c]) if puzzle[r][c] != 0 else ""
         for c in range(9)]
        for r in range(9)
    ]


@app.route("/", methods=["GET", "POST"])
def home():

    # Every GET (including Reset Game) starts a fresh puzzle
    if request.method == "GET":
        puzzle, solution = generate_puzzle()
        session["puzzle"] = puzzle
        session["solution"] = solution
    else:
        puzzle = session.get("puzzle")
        solution = session.get("solution")
        if puzzle is None or solution is None:
            puzzle, solution = generate_puzzle()
            session["puzzle"] = puzzle
            session["solution"] = solution

    entries = create_entries(puzzle)
    results = [["" for _ in range(9)] for _ in range(9)]

    message = "Fill the empty cells and check your answers!"
    correct = 0
    wrong = 0

    total_empty = sum(
        1 for row in puzzle for value in row if value == 0
    )

    empty = total_empty
    completed = False
    solution_shown = False

    if request.method == "POST":

        action = request.form.get("action", "check")

        # OPTION 1: Show complete solution
        if action == "solution":

            solution_shown = True

            for r in range(9):
                for c in range(9):

                    entries[r][c] = str(solution[r][c])

                    if puzzle[r][c] == 0:
                        results[r][c] = "correct"

            correct = total_empty
            empty = 0

            message = "Here is the complete solution!"

        # OPTION 2: Check user's answers
        else:

            invalid = False

            for r in range(9):
                for c in range(9):

                    if puzzle[r][c] != 0:
                        continue

                    value = request.form.get(
                        f"cell_{r}_{c}", ""
                    ).strip()

                    if value == "":
                        entries[r][c] = ""

                    elif len(value) == 1 and value in "123456789":
                        entries[r][c] = value

                    else:
                        entries[r][c] = ""
                        invalid = True

            for r in range(9):
                for c in range(9):

                    if puzzle[r][c] != 0:
                        continue

                    value = entries[r][c]

                    if value == "":
                        continue

                    elif int(value) == solution[r][c]:
                        correct += 1
                        results[r][c] = "correct"

                    else:
                        wrong += 1
                        results[r][c] = "wrong"

            empty = sum(
                1 for r in range(9)
                for c in range(9)
                if puzzle[r][c] == 0 and entries[r][c] == ""
            )

            if invalid:
                message = "Please enter only numbers from 1 to 9."

            elif empty == 0 and wrong == 0:
                completed = True
                message = "Congratulations! You solved the Sudoku!"

            elif wrong > 0:
                message = (
                    f"{correct} correct, {wrong} incorrect. "
                    "Check the red cells and try again!"
                )

            else:
                message = (
                    f"Good progress! {correct} correct. "
                    f"{empty} cells remaining."
                )

    return render_template(
        "index.html",
        puzzle=puzzle,
        entries=entries,
        results=results,
        message=message,
        correct=correct,
        wrong=wrong,
        empty=empty,
        completed=completed,
        solution_shown=solution_shown
    )


if __name__ == "__main__":
    app.run(debug=True)