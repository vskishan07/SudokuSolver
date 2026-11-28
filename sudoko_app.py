
from flask import Flask, render_template, request
import copy

app = Flask(__name__)

# 0 means empty cell
PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

# Correct completed solution
SOLUTION = [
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


def create_entries():
    """Create an empty input board while keeping puzzle clues."""
    return [
        [str(PUZZLE[r][c]) if PUZZLE[r][c] != 0 else ""
         for c in range(9)]
        for r in range(9)
    ]



@app.route("/", methods=["GET", "POST"])
def home():

    entries = create_entries()
    results = [["" for _ in range(9)] for _ in range(9)]

    message = "Fill the empty cells and check your answers!"
    correct = 0
    wrong = 0

    total_empty = sum(
        1 for row in PUZZLE for value in row if value == 0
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

                    entries[r][c] = str(SOLUTION[r][c])

                    if PUZZLE[r][c] == 0:
                        results[r][c] = "correct"

            correct = total_empty
            empty = 0

            message = "Here is the complete solution!"

        # OPTION 2: Check user's answers
        else:

            invalid = False

            # Read user entries
            for r in range(9):
                for c in range(9):

                    if PUZZLE[r][c] != 0:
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

            # Check answers
            for r in range(9):
                for c in range(9):

                    if PUZZLE[r][c] != 0:
                        continue

                    value = entries[r][c]

                    if value == "":
                        continue

                    elif int(value) == SOLUTION[r][c]:
                        correct += 1
                        results[r][c] = "correct"

                    else:
                        wrong += 1
                        results[r][c] = "wrong"

            empty = sum(
                1 for r in range(9)
                for c in range(9)
                if PUZZLE[r][c] == 0 and entries[r][c] == ""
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
        puzzle=PUZZLE,
        entries=entries,
        results=results,
        message=message,
        correct=correct,
        wrong=wrong,
        empty=empty,
        completed=completed,
        solution_shown=solution_shown
    )
