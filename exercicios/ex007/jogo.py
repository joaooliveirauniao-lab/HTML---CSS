"""Snake — jogo da cobrinha no terminal, só com a biblioteca padrão.

Como jogar:
    python snake.py
    Setas (ou WASD) movem a cobra, Q sai.
"""

import curses
import random
import time


def main(stdscr):
    curses.curs_set(0)  # esconde o cursor
    stdscr.nodelay(True)
    stdscr.keypad(True)
    stdscr.timeout(100)  # velocidade base: 100ms por quadro

    sh, sw = stdscr.getmaxyx()
    # area de jogo com borda
    box = [[3, 3], [sh - 3, sw - 3]]

    snake = [
        [sh // 2, sw // 2 + 1],
        [sh // 2, sw // 2],
        [sh // 2, sw // 2 - 1],
    ]
    direction = curses.KEY_RIGHT

    def spawn_food():
        while True:
            food = [
                random.randint(box[0][0] + 1, box[1][0] - 1),
                random.randint(box[0][1] + 1, box[1][1] - 1),
            ]
            if food not in snake:
                return food

    food = spawn_food()
    score = 0

    while True:
        # desenha a moldura
        stdscr.border()
        stdscr.addstr(0, 2, f" PONTOS: {score} ")

        # desenha comida e cobra
        stdscr.addch(food[0], food[1], "●")
        for i, (y, x) in enumerate(snake):
            char = "@" if i == 0 else "o"
            stdscr.addch(y, x, char)

        key = stdscr.getch()

        # impede virar 180 graus
        opposite = {
            curses.KEY_UP: curses.KEY_DOWN,
            curses.KEY_DOWN: curses.KEY_UP,
            curses.KEY_LEFT: curses.KEY_RIGHT,
            curses.KEY_RIGHT: curses.KEY_LEFT,
        }
        if key in (ord("q"), 27):
            break
        if key in (ord("w"), ord("W")):
            key = curses.KEY_UP
        elif key in (ord("s"), ord("S")):
            key = curses.KEY_DOWN
        elif key in (ord("a"), ord("A")):
            key = curses.KEY_LEFT
        elif key in (ord("d"), ord("D")):
            key = curses.KEY_RIGHT

        if key in opposite and key != opposite[direction]:
            direction = key

        # movimenta
        head = snake[0].copy()
        if direction == curses.KEY_UP:
            head[0] -= 1
        elif direction == curses.KEY_DOWN:
            head[0] += 1
        elif direction == curses.KEY_LEFT:
            head[1] -= 1
        elif direction == curses.KEY_RIGHT:
            head[1] += 1

        # colisão com parede
        if (
            head[0] <= box[0][0]
            or head[0] >= box[1][0]
            or head[1] <= box[0][1]
            or head[1] >= box[1][1]
        ):
            game_over(stdscr, score)
            break

        snake.insert(0, head)

        # colisão com o próprio corpo
        if head in snake[1:]:
            game_over(stdscr, score)
            break

        # comeu?
        if head == food:
            score += 10
            # acelera um pouco a cada comida
            stdscr.timeout(max(40, 100 - score // 5))
            food = spawn_food()
        else:
            tail = snake.pop()
            stdscr.addch(tail[0], tail[1], " ")

        stdscr.refresh()

    print(f"Pontuação final: {score}")


def game_over(stdscr, score):
    sh, sw = stdscr.getmaxyx()
    msg = f" FIM DE JOGO! PONTOS: {score} — aperte Q "
    stdscr.addstr(sh // 2, max(0, sw // 2 - len(msg) // 2), msg)
    stdscr.refresh()
    stdscr.nodelay(False)
    while True:
        key = stdscr.getch()
        if key in (ord("q"), ord("Q"), 27):
            return


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except curses.error:
        print("Erro: terminal pequeno demais ou sem suporte a cores.")