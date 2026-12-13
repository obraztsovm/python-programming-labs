from minesweeper_engine import generate_board, reveal_cell, toggle_flag, check_win


def print_board(board, show_mines=False):
    """выводит игровое поле в терминал"""
    rows = len(board)
    cols = len(board[0])

    print(" ", end="")

    for col in range(cols):
        print(col, end=" ")

    print()

    for row in range(rows):
        print(row, end=" ")

        for col in range(cols):
            cell = board[row][col]

            if show_mines and cell.is_mine:
                print("*", end=" ")
            elif cell.is_flagged:
                print("F", end=" ")
            elif not cell.is_revealed:
                print("#", end=" ")
            else:
                print(cell.adjacent_mines, end=" ")

        print()

def play():
    """запускает консольную игру"""
    rows = 5
    cols = 5
    num_mines = 3

    board = None

    print("игра сапер!")
    print("команды: open row col, flag row col")

    while True:
        if board is not None:
            print_board(board)

        command = input("введите команду")
        parts = command.split()

        if len(parts) != 3:
            print("неверный формат команды")
            continue

        action = parts[0]

        try:
            row = int(parts[1])
            col = int(parts[2])
        except ValueError:
            print("координаты должны быть числами")
            continue

        if not (0 <= row < rows and 0 <= col < cols):
            print("координаты вне поля")
            continue

        if action == "open" or action == "o":
            if board is None:
                board = generate_board(rows, cols, num_mines, (row,col))

            hit_mine = reveal_cell(board, row, col)

            if hit_mine:
                print("вы проиграли(")
                print_board(board, True)
                break

            if check_win(board):
                print("вы победили")
                print_board(board)
                break

        elif action == "flag" or action == "f":
            if board is None:
                print("сначала откройте первую клетку")
                continue

            toggle_flag(board, row, col)

        else:
            print("неизвестная команда")

if __name__ == "__main__":
    play()

