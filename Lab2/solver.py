from collections import deque
from minesweeper_engine import Cell

class Solver:
    """решатель игры сапер"""


    def solve_step(self, board: list[list[Cell]]) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
        """Находит безопасные клетки и мины с помощью базовых правил и CSP."""
        safe_cells = set()
        mine_cells = set()

        changed = True

        while changed:
            changed = False

            constraints = self._generate_constraints(
                board, safe_cells, mine_cells
            )

            # Базовые правила
            for hidden, remaining_mines in constraints:

                if remaining_mines == 0:
                    for position in hidden:
                        if position not in safe_cells:
                            safe_cells.add(position)
                            changed = True

                elif remaining_mines == len(hidden):
                    for position in hidden:
                        if position not in mine_cells:
                            mine_cells.add(position)
                            changed = True

            # Правило подмножеств
            constraints = self._generate_constraints(
                board, safe_cells, mine_cells
            )

            new_safe, new_mines = self._apply_subset_rule(constraints)

            for position in new_safe:
                if position not in safe_cells:
                    safe_cells.add(position)
                    changed = True

            for position in new_mines:
                if position not in mine_cells:
                    mine_cells.add(position)
                    changed = True

        return safe_cells, mine_cells


    def _get_frontier(self, constraints):
        """Находит все неизвестные клетки из ограничений."""
        frontier = set()

        for cells, mines in constraints:
            for position in cells:
                frontier.add(position)

        return frontier


    def _get_components(self, constraints):
        """Разделяет пограничные клетки на независимые области."""
        frontier = self._get_frontier(constraints)

        components = []
        visited = set()

        for start in frontier:
            if start in visited:
                continue

            component = set()
            queue = deque([start])
            visited.add(start)

            while queue:
                current = queue.popleft()
                component.add(current)

                for cells, mines in constraints:
                    if current in cells:
                        for neighbor in cells:
                            if neighbor not in visited:
                                visited.add(neighbor)
                                queue.append(neighbor)

            components.append(component)

        return components


    def _count_configurations(self, component, constraints):
        """Перебирает допустимые расстановки мин."""
        cells = sorted(component)

        valid_count = 0
        mine_counts = {}

        for cell in cells:
            mine_counts[cell] = 0

        assignment = {}

        def backtrack(index):
            nonlocal valid_count

            if index == len(cells):
                for positions, mines in constraints:
                    if not positions.issubset(component):
                        continue

                    count = 0

                    for position in positions:
                        count += assignment[position]

                    if count != mines:
                        return

                valid_count += 1

                for position in cells:
                    if assignment[position] == 1:
                        mine_counts[position] += 1

                return

            position = cells[index]

            for value in [0, 1]:
                assignment[position] = value
                backtrack(index + 1)

            del assignment[position]

        backtrack(0)

        return valid_count, mine_counts



    def make_probabilistic_move(self, board: list[list[Cell]]) -> tuple[int, int]:
        """Выбирает клетку с наименьшей вероятностью мины."""
        constraints = self._generate_constraints(board)
        components = self._get_components(constraints)

        best_cell = None
        best_probability = 1.1

        for component in components:
            valid_count, mine_counts = self._count_configurations(
                component, constraints
            )

            if valid_count == 0:
                continue

            for position in component:
                probability = mine_counts[position] / valid_count

                if probability < best_probability:
                    best_probability = probability
                    best_cell = position

        if best_cell is not None:
            return best_cell

        for row in range(len(board)):
            for col in range(len(board[0])):
                cell = board[row][col]

                if not cell.is_revealed and not cell.is_flagged:
                    return row, col

        raise ValueError("Нет доступных клеток")


    def _generate_constraints(self, board: list[list[Cell]]):
        """Создаёт ограничения на основе открытых клеток."""
        constraints = []

        rows = len(board)
        cols = len(board[0])

        for row in range(rows):
            for col in range(cols):
                cell = board[row][col]

                if not cell.is_revealed:
                    continue

                hidden = set()
                flags = 0

                for dr in range(-1, 2):
                    for dc in range(-1, 2):
                        if dr == 0 and dc == 0:
                            continue

                        new_row = row + dr
                        new_col = col + dc

                        if 0 <= new_row < rows and 0 <= new_col < cols:
                            neighbor = board[new_row][new_col]

                            if neighbor.is_flagged:
                                flags += 1
                            elif not neighbor.is_revealed:
                                hidden.add((new_row, new_col))

                remaining_mines = cell.adjacent_mines - flags

                if hidden:
                    constraints.append(
                        (frozenset(hidden), remaining_mines)
                    )

        return constraints


    def _apply_subset_rule(self, constraints):
        """Находит мины и безопасные клетки по правилу подмножеств."""
        safe_cells = set()
        mine_cells = set()

        for cells1, mines1 in constraints:
            for cells2, mines2 in constraints:

                if cells1 == cells2:
                    continue

                if cells1.issubset(cells2):
                    difference = cells2 - cells1
                    remaining_mines = mines2 - mines1

                    if remaining_mines == 0:
                        for position in difference:
                            safe_cells.add(position)

                    elif remaining_mines == len(difference):
                        for position in difference:
                            mine_cells.add(position)

        return safe_cells, mine_cells



    def _generate_constraints(self, board, safe_cells=None, mine_cells=None):
        """Создаёт ограничения с учётом найденных клеток."""
        if safe_cells is None:
            safe_cells = set()

        if mine_cells is None:
            mine_cells = set()

        constraints = []

        rows = len(board)
        cols = len(board[0])

        for row in range(rows):
            for col in range(cols):
                cell = board[row][col]

                if not cell.is_revealed:
                    continue

                hidden = set()
                known_mines = 0

                for dr in range(-1, 2):
                    for dc in range(-1, 2):
                        if dr == 0 and dc == 0:
                            continue

                        new_row = row + dr
                        new_col = col + dc

                        if 0 <= new_row < rows and 0 <= new_col < cols:
                            neighbor = board[new_row][new_col]
                            position = (new_row, new_col)

                            if neighbor.is_flagged or position in mine_cells:
                                known_mines += 1

                            elif not neighbor.is_revealed and position not in safe_cells:
                                hidden.add(position)

                remaining_mines = cell.adjacent_mines - known_mines

                if hidden:
                    constraints.append(
                        (frozenset(hidden), remaining_mines)
                    )

        return constraints





if __name__ == "__main__":
    from minesweeper_engine import (
        create_board, generate_board, count_adjacent_mines,
        reveal_cell, toggle_flag, check_win
    )

    solver = Solver()
    passed = 0
    failed = 0

    def test(name, condition):
        global passed, failed

        if condition:
            print("OK:", name)
            passed += 1
        else:
            print("FAIL:", name)
            failed += 1

    # 1. Начальные значения Cell
    cell = Cell()
    test("Cell", not cell.is_mine and not cell.is_revealed
         and not cell.is_flagged and cell.adjacent_mines == 0)

    # 2. Размеры поля
    board = create_board(3, 4)
    test("Размеры поля", len(board) == 3 and len(board[0]) == 4)

    # 3. Независимость объектов
    board[0][0].is_mine = True
    test("Независимость клеток", not board[0][1].is_mine)

    # 4. Количество мин
    board = generate_board(5, 5, 5, (2, 2))
    count = 0
    for row in board:
        for cell in row:
            if cell.is_mine:
                count += 1
    test("Количество мин", count == 5)

    # 5. Безопасный первый ход
    test("Первый ход", not board[2][2].is_mine)

    # 6. Неправильные размеры
    try:
        generate_board(0, 5, 2, (0, 0))
        test("Неверные размеры", False)
    except ValueError:
        test("Неверные размеры", True)

    # 7. Слишком много мин
    try:
        generate_board(2, 2, 4, (0, 0))
        test("Слишком много мин", False)
    except ValueError:
        test("Слишком много мин", True)

    # 8. Подсчёт соседних мин
    board = create_board(3, 3)
    board[0][0].is_mine = True
    count_adjacent_mines(board)
    test("Соседние мины",
         board[1][1].adjacent_mines == 1
         and board[2][2].adjacent_mines == 0)

    # 9. Открытие безопасной клетки
    board = create_board(3, 3)
    count_adjacent_mines(board)
    hit = reveal_cell(board, 1, 1)
    test("Открытие клетки", not hit and board[1][1].is_revealed)

    # 10. BFS раскрывает пустое поле
    opened = True
    for row in board:
        for cell in row:
            if not cell.is_revealed:
                opened = False
    test("BFS", opened)

    # 11. Попадание на мину
    board = create_board(2, 2)
    board[0][0].is_mine = True
    count_adjacent_mines(board)
    hit = reveal_cell(board, 0, 0)
    test("Попадание на мину", hit and board[0][0].is_revealed)

    # 12. Установка и снятие флага
    board = create_board(2, 2)
    toggle_flag(board, 0, 0)
    first = board[0][0].is_flagged
    toggle_flag(board, 0, 0)
    second = board[0][0].is_flagged
    test("Флаги", first and not second)

    # 13. Победа
    board = create_board(2, 2)
    board[0][0].is_mine = True
    count_adjacent_mines(board)
    before = check_win(board)

    reveal_cell(board, 0, 1)
    reveal_cell(board, 1, 0)
    reveal_cell(board, 1, 1)

    test("Победа", not before and check_win(board))

    # 14. Базовое правило: мина
    board = create_board(2, 2)
    for row in board:
        for cell in row:
            cell.is_revealed = True

    board[0][0].is_revealed = False
    board[1][1].adjacent_mines = 1

    safe, mines = solver.solve_step(board)
    test("Поиск мины", (0, 0) in mines)

    # 15. Базовое правило: безопасная клетка
    board = create_board(2, 3)
    for row in board:
        for cell in row:
            cell.is_revealed = True

    board[0][0].is_revealed = False
    board[0][0].is_flagged = True
    board[0][2].is_revealed = False
    board[1][1].adjacent_mines = 1

    safe, mines = solver.solve_step(board)
    test("Поиск безопасной клетки", (0, 2) in safe)

    # 16. CSP: правило подмножеств
    constraints = [
        (frozenset({(0, 0), (0, 1)}), 1),
        (frozenset({(0, 0), (0, 1), (0, 2)}), 2)
    ]

    safe, mines = solver._apply_subset_rule(constraints)
    test("CSP", (0, 2) in mines)

    # 17. CSP: совместная работа правил
    board = create_board(2, 3)
    for col in range(3):
        board[1][col].is_revealed = True

    board[1][0].adjacent_mines = 1
    board[1][1].adjacent_mines = 2
    board[1][2].adjacent_mines = 2

    safe, mines = solver.solve_step(board)
    test("Полный CSP",
         safe == {(0, 0)} and mines == {(0, 1), (0, 2)})

    # 18. Независимые области
    constraints = [
        (frozenset({(0, 0), (0, 1)}), 1),
        (frozenset({(0, 1), (0, 2)}), 1),
        (frozenset({(2, 0), (2, 1)}), 1)
    ]

    components = solver._get_components(constraints)
    test("Независимые области", len(components) == 2)

    # 19. Backtracking
    constraints = [
        (frozenset({(0, 0), (0, 1)}), 1),
        (frozenset({(0, 1), (0, 2)}), 1)
    ]

    component = {(0, 0), (0, 1), (0, 2)}
    total, counts = solver._count_configurations(component, constraints)

    test("Backtracking",
         total == 2 and all(counts[pos] == 1 for pos in component))

    # 20. Вероятностный выбор
    board = create_board(2, 3)
    for col in range(3):
        board[1][col].is_revealed = True
        board[1][col].adjacent_mines = 1

    move = solver.make_probabilistic_move(board)
    test("Вероятностный выбор", move in {(0, 0), (0, 2)})

    print()
    print("ПРОЙДЕНО:", passed)
    print("НЕ ПРОЙДЕНО:", failed)
    print("ВСЕГО:", passed + failed)

