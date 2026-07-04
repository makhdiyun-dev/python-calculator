import os
import random
import sys

sys.setrecursionlimit(10000)

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def generate_maze(size):
    width = size * 2 + 1
    height = size * 2 + 1
    maze = [["#"] * width for _ in range(height)]
    start = (1, 1)
    maze[start[1]][start[0]] = "."

    visited = {start}
    stack = [start]

    while stack:
        x, y = stack[-1]
        neighbors = []
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nx, ny = x + dx, y + dy
            if 0 < nx < width - 1 and 0 < ny < height - 1 and (nx, ny) not in visited and maze[ny][nx] == "#":
                neighbors.append((nx, ny, dx, dy))

        if neighbors:
            nx, ny, dx, dy = random.choice(neighbors)
            maze[y + dy // 2][x + dx // 2] = "."
            maze[ny][nx] = "."
            visited.add((nx, ny))
            stack.append((nx, ny))
        else:
            stack.pop()

    exit_pos = (width - 2, height - 2)
    maze[exit_pos[1]][exit_pos[0]] = "."
    return maze, exit_pos


def is_walkable(maze, pos):
    x, y = pos
    return 0 <= x < len(maze[0]) and 0 <= y < len(maze) and maze[y][x] == "."


def render_maze(maze, player, foxes, carrots, exit_pos, level, score, carrots_left):
    print(f"= Rabbit Maze Adventure =")
    print(f"Level {level} | Score {score} | Carrots left {carrots_left}")
    print("Legend: R = rabbit, F = fox, C = carrot, E = exit, . = path, # = wall")
    print()
    for y, row in enumerate(maze):
        line = []
        for x, cell in enumerate(row):
            pos = (x, y)
            if pos == player:
                line.append("R")
            elif pos in foxes:
                line.append("F")
            elif pos in carrots:
                line.append("C")
            elif pos == exit_pos:
                line.append("E")
            else:
                line.append(cell)
        print("".join(line))
    print()


def choose_foxes(maze, player, exit_pos, carrots, count):
    open_cells = []
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            if cell == ".":
                open_cells.append((x, y))

    forbidden = {player, exit_pos} | carrots
    foxes = set()
    while len(foxes) < count and len(forbidden) < len(open_cells):
        candidate = random.choice(open_cells)
        if candidate not in forbidden:
            foxes.add(candidate)
            forbidden.add(candidate)
    return foxes


def move_foxes(maze, foxes, player):
    moved = set()
    for fox in foxes:
        fx, fy = fox
        best_options = []
        best_distance = None
        for dx, dy in DIRS:
            nx, ny = fx + dx, fy + dy
            if is_walkable(maze, (nx, ny)):
                dist = abs(nx - player[0]) + abs(ny - player[1])
                if best_distance is None or dist < best_distance:
                    best_distance = dist
                    best_options = [(nx, ny)]
                elif dist == best_distance:
                    best_options.append((nx, ny))

        if best_options:
            target = random.choice(best_options)
        else:
            target = fox

        moved.add(target)
    return moved


def play_game():
    clear_screen()
    print("You are a brave little rabbit trapped in a maze of twisty paths.")
    print("Collect all carrots, reach the exit, and survive the foxes.")
    input("Press Enter to begin...")

    level = 1
    score = 0

    while True:
        size = 5 + (level // 2)
        maze, exit_pos = generate_maze(size)
        player = (1, 1)
        open_cells = []
        for y, row in enumerate(maze):
            for x, cell in enumerate(row):
                if cell == ".":
                    open_cells.append((x, y))

        open_cells = [cell for cell in open_cells if cell not in {player, exit_pos}]
        carrot_count = min(4 + level, len(open_cells))
        carrots = set(random.sample(open_cells, carrot_count))
        fox_count = min(3, 1 + level // 2)
        foxes = choose_foxes(maze, player, exit_pos, carrots, fox_count)

        while True:
            clear_screen()
            render_maze(maze, player, foxes, carrots, exit_pos, level, score, len(carrots))
            move = input("Move (W/A/S/D), or Q to quit: ").strip().lower()

            if move == "q":
                clear_screen()
                print(f"You escaped with {score} points. Thanks for playing!")
                sys.exit(0)

            if move not in {"w", "a", "s", "d"}:
                print("Please use W, A, S, or D.")
                input("Press Enter to continue...")
                continue

            dx, dy = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}[move]
            new_pos = (player[0] + dx, player[1] + dy)

            if not is_walkable(maze, new_pos):
                print("You bounced off a wall.")
                input("Press Enter to continue...")
                continue

            player = new_pos

            if player in carrots:
                carrots.remove(player)
                score += 10
                print("Yum! You collected a carrot.")

            if player in foxes:
                clear_screen()
                print("A fox pounced on you! The maze wins this round.")
                print(f"Final score: {score}")
                sys.exit(0)

            if player == exit_pos and not carrots:
                score += 50
                print("You reached the exit with all carrots! Level complete!")
                level += 1
                input("Press Enter for the next level...")
                break

            foxes = move_foxes(maze, foxes, player)
            if player in foxes:
                clear_screen()
                print("A fox sneaked into your path and caught you.")
                print(f"Final score: {score}")
                sys.exit(0)


if __name__ == "__main__":
    play_game()
