import random
import string
from typing import List, Tuple, Optional


class WordSearchGenerator:
    def __init__(self, rows: int, cols: int, words: List[str]):
        self.rows = rows
        self.cols = cols
        self.words = [w.upper().replace(" ", "") for w in words if w.strip()]
        self.grid = [["." for _ in range(cols)] for _ in range(rows)]

        # Directions: horizontal, vertical, diagonal
        self.directions = [
            (0, 1),    # right
            (0, -1),   # left
            (1, 0),    # down
            (-1, 0),   # up
            (1, 1),    # down-right
            (-1, -1),  # up-left
            (1, -1),   # down-left
            (-1, 1),   # up-right
        ]

    def can_place_word(self, word: str, row: int, col: int, dr: int, dc: int) -> bool:
        for i, char in enumerate(word):
            r = row + i * dr
            c = col + i * dc

            if not (0 <= r < self.rows and 0 <= c < self.cols):
                return False

            cell = self.grid[r][c]
            if cell != "." and cell != char:
                return False

        return True

    def place_word(self, word: str, row: int, col: int, dr: int, dc: int) -> None:
        for i, char in enumerate(word):
            r = row + i * dr
            c = col + i * dc
            self.grid[r][c] = char

    def try_place_word(self, word: str, max_attempts: int = 200) -> bool:
        for _ in range(max_attempts):
            dr, dc = random.choice(self.directions)
            row = random.randint(0, self.rows - 1)
            col = random.randint(0, self.cols - 1)

            if self.can_place_word(word, row, col, dr, dc):
                self.place_word(word, row, col, dr, dc)
                return True

        return False

    def fill_empty_cells(self) -> None:
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == ".":
                    self.grid[r][c] = random.choice(string.ascii_uppercase)

    def generate(self) -> Tuple[List[List[str]], List[str]]:
        # Place longer words first
        words_sorted = sorted(self.words, key=len, reverse=True)
        placed_words = []
        not_placed_words = []

        for word in words_sorted:
            if len(word) > max(self.rows, self.cols) and len(word) > min(self.rows, self.cols):
                not_placed_words.append(word)
                continue

            if self.try_place_word(word):
                placed_words.append(word)
            else:
                not_placed_words.append(word)

        self.fill_empty_cells()
        return self.grid, not_placed_words

    def print_grid(self) -> None:
        for row in self.grid:
            print(" ".join(row))


def create_word_search(rows: int, cols: int, words: List[str]) -> None:
    generator = WordSearchGenerator(rows, cols, words)
    grid, not_placed = generator.generate()

    print("\nWORD SEARCH\n")
    generator.print_grid()

    print("\nWORDS TO FIND:")
    for word in words:
        print(f"- {word.upper()}")

    if not_placed:
        print("\nWARNING: These words could not be placed:")
        for word in not_placed:
            print(f"- {word}")


if __name__ == "__main__":
    words = [
        "python",
        "ocean",
        "data",
        "graph",
        "model",
        "science",
        "cloud",
        "docker",
    ]

    create_word_search(15, 15, words)