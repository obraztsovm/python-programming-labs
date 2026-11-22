from collections import deque
from dataclasses import dataclass
import random


@dataclass
class Cell:
    is_mine: bool = False
    is_revealed: bool = False
    is_flagged: bool = False
    adjacent_mines: int = 0

def create_board(rows: int, cols: int) -> list[list[Cell]]:
    """создает пустое игровое поле"""
    board = []

    for row in range(rows):
        cells = []

        for col in range(cols):
            cells.append(Cell())

        board.append(cells)

    return board

def generate_board(rows: int, cols: int, num_mines: int, first_click_coords: tuple[int, int]) -> list[list[Cell]]:
    """создает поле и расставляет мины после первого хода"""
    board = create_board(rows, cols)

    first_row, first_col = first_click_coords

    if rows <= 0 or cols <= 0:
        raise ValueError("размеры поля должны быть положительными")

    if not (0 <= first_row < rows and 0 <= first_col < cols):
        raise ValueError("неверные координаты первого хода")

    if num_mines <0 or num_mines >= rows * cols:
        raise ValueError("некорректное колличество мин")

    available = []

    for row in range(rows):
        for col in range(cols):
            if (row, col) != first_click_coords:
                available.append((row, col))

    mine_positions = random.sample(available, num_mines)

    for row, col in mine_positions:
        board[row][col].is_mine = True

    count_adjacent_mines(board)

    return board

def count_adjacent_mines(board: list[list[Cell]]) -> None:
    """подсчитывает колличество соседних мин для каждой клетки"""
    rows = len(board)
    cols = len(board[0])

    for row in range(rows):
        for col in range(cols):
            count = 0

            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    new_row = row + dr
                    new_col = col + dc

                    if dr == 0 and dc == 0:
                        continue

                    if 0 <= new_row < rows and 0 <= new_col < cols:
                        if board[new_row][new_col].is_mine:
                            count += 1

                board[row][col].adjacent_mines = count

def reveal_cell(board: list[list[Cell]], row: int, col: int) -> bool:
    """открывает клетку и соседние пустые обалсти через BFS"""
    rows = len(board)
    cols = len(board[0])

    if not (0 <= row <= rows and 0 <= col < cols):
        return False

    if board[row][col].is_flagged:
        return False

    if board[row][col].is_revealed:
        return False

    if board[row][col].is_mine:
        board[row][col].is_revealed = True
        return True

    queue = deque()
    queue.append((row, col))

    while queue:
        current_row, current_col = queue.popleft()
        cell = board[current_row][current_col]

        if cell.is_flagged or cell.is_flagged:
            continue

        if cell.is_mine:
            continue

        cell.is_revealed = True

        if cell.adjacent_mines == 0:
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    new_row = current_row + dr
                    new_col = current_col + dc

                    if 0 <= new_row < rows and 0 <= new_col < cols:
                        neighbour = board[new_row][new_col]

                        if not neighbour.is_revealed and not neighbour.is_flagged:
                            queue.append((new_row, new_col))

    return False


def toggle_flag(board: list[list[Cell]], row: int, col: int) -> None:
    """Устанавливает или снимает флаг с клетки."""
    rows = len(board)
    cols = len(board[0])

    if not (0 <= row < rows and 0 <= col < cols):
        return

    cell = board[row][col]

    if cell.is_revealed:
        return

    cell.is_flagged = not cell.is_flagged


def check_win(board: list[list[Cell]]) -> bool:
    """Проверяет, открыты ли все безопасные клетки."""
    for row in board:
        for cell in row:
            if not cell.is_mine and not cell.is_revealed:
                return False

    return True


if __name__ == "__main__":
    board = generate_board(3, 3, 2, (1, 1))

    toggle_flag(board, 0, 0)
    print("Флаг установлен:", board[0][0].is_flagged)

    toggle_flag(board, 0, 0)
    print("Флаг снят:", board[0][0].is_flagged)

    print("Победа:", check_win(board))

    for row in range(3):
        for col in range(3):
            if not board[row][col].is_mine:
                reveal_cell(board, row, col)

    print("Победа после открытия:", check_win(board))


