import random
import turtle

WIDTH = 700
HEIGHT = 500
MOVE_DISTANCE = 20
BORDER = 30
OBSTACLE_COUNT = 5

screen = turtle.Screen()
screen.title("Turtle Adventure: Collect Stars and Avoid Obstacles")
screen.bgcolor("lightblue")
screen.setup(width=WIDTH, height=HEIGHT)
screen.tracer(0)

player = turtle.Turtle()
player.shape("turtle")
player.color("darkgreen")
player.penup()
player.speed(0)
player.goto(0, -150)

food = turtle.Turtle()
food.shape("circle")
food.color("gold")
food.penup()
food.speed(0)

score_writer = turtle.Turtle()
score_writer.hideturtle()
score_writer.penup()
score_writer.goto(-WIDTH // 2 + 20, HEIGHT // 2 - 40)

message_writer = turtle.Turtle()
message_writer.hideturtle()
message_writer.penup()
message_writer.goto(-WIDTH // 2 + 20, HEIGHT // 2 - 80)

obstacles = []
score = 0
high_score = 0
pen_down = False


def draw_border() -> None:
    border = turtle.Turtle()
    border.hideturtle()
    border.penup()
    border.goto(-WIDTH // 2 + BORDER, -HEIGHT // 2 + BORDER)
    border.pendown()
    border.pensize(3)
    for _ in range(2):
        border.forward(WIDTH - BORDER * 2)
        border.left(90)
        border.forward(HEIGHT - BORDER * 2)
        border.left(90)


def random_position() -> tuple[int, int]:
    max_x = WIDTH // 2 - BORDER - 20
    max_y = HEIGHT // 2 - BORDER - 20
    return random.randint(-max_x, max_x), random.randint(-max_y, max_y)


def place_food() -> None:
    x, y = random_position()
    food.goto(x, y)


def create_obstacles(count: int = OBSTACLE_COUNT) -> None:
    global obstacles
    for obstacle in obstacles:
        obstacle.hideturtle()
    obstacles = []
    for _ in range(count):
        obstacle = turtle.Turtle()
        obstacle.shape("square")
        obstacle.color("red")
        obstacle.penup()
        obstacle.speed(0)
        obstacle.shapesize(stretch_wid=1.2, stretch_len=1.2)
        obstacle.goto(random_position())
        obstacles.append(obstacle)


def update_score() -> None:
    score_writer.clear()
    score_writer.write(
        f"Score: {score}    High Score: {high_score}    Pen: {'On' if pen_down else 'Off'}",
        font=("Arial", 14, "normal"),
    )


def update_message(text: str) -> None:
    message_writer.clear()
    message_writer.write(text, font=("Arial", 12, "normal"))


def is_inside_bounds(x: float, y: float) -> bool:
    half_width = WIDTH / 2 - BORDER
    half_height = HEIGHT / 2 - BORDER
    return -half_width < x < half_width and -half_height < y < half_height


def check_collisions() -> None:
    global score, high_score
    if player.distance(food) < 20:
        score += 10
        high_score = max(high_score, score)
        update_score()
        update_message("Star collected! New star placed.")
        place_food()
        create_obstacles(max(3, OBSTACLE_COUNT + score // 50))
    for obstacle in obstacles:
        if player.distance(obstacle) < 25:
            update_message("You hit an obstacle. Press R to restart.")
            player.hideturtle()
            return


def move_player(direction: int) -> None:
    if not pen_down:
        player.penup()
    player.setheading(direction)
    player.forward(MOVE_DISTANCE)
    if not is_inside_bounds(player.xcor(), player.ycor()):
        player.backward(MOVE_DISTANCE)
        update_message("You hit the boundary. Try another direction.")
        return
    check_collisions()


def move_up() -> None:
    move_player(90)


def move_down() -> None:
    move_player(270)


def move_left() -> None:
    move_player(180)


def move_right() -> None:
    move_player(0)


def toggle_pen() -> None:
    global pen_down
    pen_down = not pen_down
    if pen_down:
        player.pendown()
    else:
        player.penup()
    update_score()
    update_message(f"Trail {'enabled' if pen_down else 'disabled'}.")


def reset_game() -> None:
    global score
    player.showturtle()
    player.penup()
    player.goto(0, -150)
    player.setheading(90)
    player.clear()
    score = 0
    update_score()
    update_message("Game reset. Collect the stars while avoiding obstacles.")
    place_food()
    create_obstacles()


def clear_trail() -> None:
    player.clear()
    update_message("Trail cleared.")


def setup_game() -> None:
    draw_border()
    place_food()
    create_obstacles()
    update_score()
    update_message("Use arrows to move, P to toggle trail, R to reset, C to clear trail.")


def main() -> None:
    setup_game()
    screen.listen()
    screen.onkey(move_up, "Up")
    screen.onkey(move_down, "Down")
    screen.onkey(move_left, "Left")
    screen.onkey(move_right, "Right")
    screen.onkey(toggle_pen, "p")
    screen.onkey(reset_game, "r")
    screen.onkey(clear_trail, "c")

    while True:
        screen.update()


if __name__ == "__main__":
    main()