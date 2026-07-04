import random
import time
import turtle

# ---------- Screen setup ----------
screen = turtle.Screen()
screen.title("Turtle Racing Grand Prix")
screen.setup(width=1000, height=700)
screen.bgcolor("darkgreen")
screen.tracer(0)

finish_line = 360
start_line = -420
lanes = [180, 90, 0, -90, -180]

# ---------- Drawing helpers ----------
track_pen = turtle.Turtle()
track_pen.hideturtle()
track_pen.speed(0)
track_pen.penup()
track_pen.color("white")
track_pen.pensize(3)

score_board = turtle.Turtle()
score_board.hideturtle()
score_board.speed(0)
score_board.penup()
score_board.color("white")
score_board.goto(-470, 260)

message = turtle.Turtle()
message.hideturtle()
message.speed(0)
message.penup()
message.color("yellow")
message.goto(0, 260)

instructions = turtle.Turtle()
instructions.hideturtle()
instructions.speed(0)
instructions.penup()
instructions.color("lightgray")
instructions.goto(0, 220)
instructions.write("SPACE to start / LEFT/RIGHT to change lane / UP for boost / DOWN to recover / R to restart", align="center", font=("Arial", 12, "normal"))

# ---------- Game state ----------
players = []
obstacles = []
powerups = []
spawn_timer = 0
race_start_time = None
race_elapsed = 0.0

countdown_active = False
game_started = False
game_over = False
winner = None

# ---------- Classes ----------
class TrackObject:
    def __init__(self, x, lane_index, color, shape="square", size=1.5):
        self.x = x
        self.lane_index = lane_index
        self.visible = True
        self.turtle = turtle.Turtle()
        self.turtle.hideturtle()
        self.turtle.penup()
        self.turtle.shape(shape)
        self.turtle.color(color)
        self.turtle.shapesize(size, size)
        self.turtle.goto(self.x, lanes[self.lane_index])
        self.turtle.showturtle()

    def hide(self):
        if self.visible:
            self.visible = False
            self.turtle.hideturtle()


class PowerUp(TrackObject):
    kinds = ["Boost", "Shield", "Speed"]
    colors = {"Boost": "gold", "Shield": "skyblue", "Speed": "lime"}

    def __init__(self, x, lane_index, kind=None):
        kind = kind or random.choice(PowerUp.kinds)
        super().__init__(x, lane_index, PowerUp.colors[kind], shape="circle", size=1.2)
        self.kind = kind


class Obstacle(TrackObject):
    def __init__(self, x, lane_index):
        super().__init__(x, lane_index, color="black", shape="square", size=1.8)
        self.turtle.color("black")


class Player:
    def __init__(self, name, color, lane_index, is_user=False):
        self.name = name
        self.color = color
        self.lane_index = lane_index
        self.is_user = is_user
        self.turtle = turtle.Turtle()
        self.turtle.shape("turtle")
        self.turtle.color(color)
        self.turtle.penup()
        self.turtle.speed(0)
        self.turtle.goto(start_line, lanes[lane_index])
        self.turtle.setheading(0)
        self.x = start_line
        self.base_speed = 6.0 if is_user else random.uniform(5.4, 7.2)
        self.speed = self.base_speed
        self.max_speed = 13.0
        self.stamina = 100
        self.max_stamina = 120
        self.boost_count = 2 if is_user else 1
        self.shield = False
        self.stun = 0
        self.boost_timer = 0
        self.speed_power_timer = 0
        self.recovering = False
        self.style = "Balanced"
        self.aggression = random.uniform(0.7, 1.2)
        self.lane_changes = 0

    def reset(self):
        self.x = start_line
        self.speed = self.base_speed
        self.stamina = 100
        self.boost_count = 2 if self.is_user else 1
        self.shield = False
        self.stun = 0
        self.boost_timer = 0
        self.speed_power_timer = 0
        self.recovering = False
        self.lane_changes = 0
        self.turtle.goto(self.x, lanes[self.lane_index])

    def current_speed(self):
        modifier = 1.0
        if self.boost_timer > 0:
            modifier += 0.95
        if self.speed_power_timer > 0:
            modifier += 0.4
        if self.stun > 0:
            modifier *= 0.22
        if self.recovering:
            modifier *= 0.65
        return max(1.2, min(self.max_speed, self.speed * modifier))

    def move(self):
        if self.stun > 0:
            self.stun -= 1
            if self.stun == 0:
                self.speed = max(self.base_speed, self.speed * 0.9)
        else:
            self.recovering = False

        if self.boost_timer > 0:
            self.boost_timer -= 1
        if self.speed_power_timer > 0:
            self.speed_power_timer -= 1

        if self.is_user:
            self.user_recovery()
        else:
            self.ai_strategy()

        forward = self.current_speed() + random.uniform(-0.4, 0.4)
        self.x += forward
        self.turtle.setx(self.x)

    def user_recovery(self):
        if self.recovering:
            self.stamina = min(self.max_stamina, self.stamina + 4)
            self.speed = max(3.5, self.speed - 0.08)
        else:
            if self.stamina > 0:
                self.stamina = max(0, self.stamina - 0.6)
            else:
                self.speed = max(3.0, self.speed - 0.06)

    def apply_boost(self):
        if self.boost_count > 0 and self.boost_timer == 0 and self.stamina >= 18:
            self.boost_count -= 1
            self.boost_timer = 16
            self.stamina = max(0, self.stamina - 18)
            message.clear()
            message.color("yellow")
            message.write("BOOST ENGAGED!", align="center", font=("Arial", 18, "bold"))
            screen.ontimer(message.clear, 1200)

    def activate_recovery(self):
        if not self.recovering and self.stamina < self.max_stamina:
            self.recovering = True
            message.clear()
            message.color("cyan")
            message.write("RECOVERING ENERGY", align="center", font=("Arial", 18, "bold"))
            screen.ontimer(message.clear, 1200)

    def pick_powerup(self, item):
        if item.kind == "Boost":
            self.boost_count += 1
        elif item.kind == "Shield":
            self.shield = True
        elif item.kind == "Speed":
            self.speed_power_timer = 18
        item.hide()

    def collide_obstacle(self):
        if self.shield:
            self.shield = False
            self.speed = max(self.base_speed, self.speed * 0.9)
            message.clear()
            message.color("skyblue")
            message.write(f"{self.name} BLOCKED HAZARD!", align="center", font=("Arial", 16, "bold"))
            screen.ontimer(message.clear, 1200)
        else:
            self.stun = 12
            self.speed = max(3.2, self.speed * 0.55)
            message.clear()
            message.color("red")
            message.write(f"{self.name} HIT AN OBSTACLE!", align="center", font=("Arial", 16, "bold"))
            screen.ontimer(message.clear, 1200)

    def change_lane(self, direction):
        new_index = self.lane_index + direction
        if 0 <= new_index < len(lanes):
            self.lane_index = new_index
            self.lane_changes += 1
            self.turtle.sety(lanes[self.lane_index])

    def ai_strategy(self):
        leader_x = max(p.x for p in players)
        distance_behind = leader_x - self.x

        if self.boost_count > 0 and distance_behind > 80 and random.random() < 0.36:
            self.apply_boost()

        nearest_obstacle = None
        for obstacle in obstacles:
            if obstacle.visible and obstacle.lane_index == self.lane_index and 0 < obstacle.x - self.x < 80:
                nearest_obstacle = obstacle
                break

        if nearest_obstacle and random.random() < 0.8:
            candidate = self.find_safer_lane(nearest_obstacle)
            if candidate is not None:
                self.change_lane(candidate)

        if self.stamina < 20 and random.random() < 0.25:
            self.recovering = True
        elif self.stamina > 12:
            self.recovering = False

    def find_safer_lane(self, obstacle):
        for direction in (-1, 1):
            test = self.lane_index + direction
            if 0 <= test < len(lanes):
                if all(not (obs.visible and obs.lane_index == test and 0 < obs.x - self.x < 80) for obs in obstacles):
                    return direction
        return None


# ---------- Setup track ----------

def draw_track():
    track_pen.clear()
    track_pen.penup()
    track_pen.goto(start_line, lanes[-1] - 60)
    track_pen.pendown()
    track_pen.color("white")
    track_pen.fillcolor("gray")
    track_pen.begin_fill()
    track_pen.goto(finish_line + 40, lanes[-1] - 60)
    track_pen.goto(finish_line + 40, lanes[0] + 60)
    track_pen.goto(start_line, lanes[0] + 60)
    track_pen.goto(start_line, lanes[-1] - 60)
    track_pen.end_fill()

    for lane_y in lanes:
        track_pen.penup()
        track_pen.goto(start_line, lane_y - 40)
        track_pen.pendown()
        track_pen.goto(finish_line, lane_y - 40)

    track_pen.penup()
    track_pen.goto(finish_line, lanes[0] + 70)
    track_pen.pendown()
    track_pen.color("red")
    track_pen.setheading(270)
    track_pen.pensize(4)
    track_pen.forward(320)
    track_pen.penup()
    track_pen.goto(start_line, lanes[0] + 70)
    track_pen.color("white")
    track_pen.pendown()
    track_pen.forward(320)
    track_pen.pensize(1)

    track_pen.penup()
    track_pen.goto(start_line, lanes[0] + 90)
    track_pen.color("white")
    track_pen.write("START", align="left", font=("Arial", 14, "bold"))
    track_pen.goto(finish_line, lanes[0] + 90)
    track_pen.write("FINISH", align="right", font=("Arial", 14, "bold"))

    for i, lane_y in enumerate(lanes, start=1):
        track_pen.penup()
        track_pen.goto(start_line - 20, lane_y)
        track_pen.write(f"Lane {i}", align="right", font=("Arial", 10, "normal"))


def initialize_players():
    players.clear()
    colors = ["cyan", "orange", "magenta", "blue", "white"]
    names = ["You", "Zippy", "Rocket", "Flash", "Storm"]
    for index, (name, color) in enumerate(zip(names, colors)):
        players.append(Player(name, color, index, is_user=(index == 0)))


def create_obstacles():
    obstacles.clear()
    positions = list(range(-150, finish_line - 80, 90))
    random.shuffle(positions)
    for x in positions[:10]:
        lane_index = random.randrange(len(lanes))
        obstacles.append(Obstacle(x, lane_index))


def create_powerups():
    powerups.clear()
    for x in random.sample(range(-240, finish_line - 100, 80), 5):
        lane_index = random.randrange(len(lanes))
        powerups.append(PowerUp(x, lane_index))


def reset_game():
    global countdown_active, game_started, game_over, winner, race_start_time, race_elapsed, spawn_timer
    countdown_active = False
    game_started = False
    game_over = False
    winner = None
    race_start_time = None
    race_elapsed = 0.0
    spawn_timer = 0
    message.clear()

    for player in players:
        player.turtle.hideturtle()
    for obstacle in obstacles:
        obstacle.hide()
    for powerup in powerups:
        powerup.hide()

    players.clear()
    obstacles.clear()
    powerups.clear()

    initialize_players()
    create_obstacles()
    create_powerups()
    draw_track()
    update_scoreboard()
    display_start_prompt()
    screen.update()


def display_start_prompt():
    instructions.clear()
    instructions.goto(0, 220)
    instructions.write("Press SPACE to begin the Grand Prix", align="center", font=("Arial", 16, "bold"))


def start_race():
    global countdown_active
    if not game_started and not game_over and not countdown_active:
        countdown_active = True
        instructions.clear()
        message.clear()
        countdown(3)


def countdown(value):
    global countdown_active, game_started, race_start_time
    if value > 0:
        message.clear()
        message.color("yellow")
        message.write(f"Race starts in {value}", align="center", font=("Arial", 32, "bold"))
        screen.ontimer(lambda: countdown(value - 1), 800)
    else:
        message.clear()
        message.color("lime")
        message.write("GO!", align="center", font=("Arial", 32, "bold"))
        screen.ontimer(message.clear, 800)
        countdown_active = False
        game_started = True
        race_start_time = time.time()


def update_scoreboard():
    score_board.clear()
    elapsed = race_elapsed if race_start_time is None else time.time() - race_start_time
    readout = [
        f"Time: {elapsed:0.1f}s",
        f"Position: {rank_of_user()} / {len(players)}",
        f"Stamina: {players[0].stamina:0.0f}",
        f"Boosts: {players[0].boost_count}",
        f"Shield: { 'ON' if players[0].shield else 'OFF' }",
        f"Obstacles: {len([o for o in obstacles if o.visible])}",
        f"Power-ups: {len([p for p in powerups if p.visible])}"
    ]
    score_board.goto(-470, 260)
    for line in readout:
        score_board.write(line, align="left", font=("Arial", 12, "normal"))
        score_board.goto(score_board.xcor(), score_board.ycor() - 22)


def rank_of_user():
    sorted_by_x = sorted(players, key=lambda p: p.x, reverse=True)
    for index, player in enumerate(sorted_by_x, start=1):
        if player.is_user:
            return index
    return len(players)


def display_winner():
    message.clear()
    message.color("gold" if winner.is_user else "red")
    message.goto(0, 30)
    message.write(f"{winner.name} WINS!", align="center", font=("Arial", 36, "bold"))
    message.goto(0, -20)
    message.color("white")
    message.write("Press R to restart", align="center", font=("Arial", 18, "normal"))


def check_collisions(player):
    for obstacle in obstacles:
        if obstacle.visible and obstacle.lane_index == player.lane_index and abs(obstacle.x - player.x) < 20:
            player.collide_obstacle()
            obstacle.hide()

    for powerup in powerups:
        if powerup.visible and powerup.lane_index == player.lane_index and abs(powerup.x - player.x) < 20:
            player.pick_powerup(powerup)


def check_winner():
    global game_over, winner
    if not game_over:
        for player in players:
            if player.x >= finish_line:
                game_over = True
                winner = player
                display_winner()
                break


def spawn_new_powerup():
    global spawn_timer
    spawn_timer += 1
    if spawn_timer >= 20:
        spawn_timer = 0
        if len([p for p in powerups if p.visible]) < 6:
            x = random.randint(int(min(p.x for p in players) + 80), finish_line - 80)
            lane_index = random.randrange(len(lanes))
            powerups.append(PowerUp(x, lane_index))


def game_loop():
    global race_elapsed
    if game_started and not game_over:
        if race_start_time is not None:
            race_elapsed = time.time() - race_start_time
        spawn_new_powerup()

        for player in players:
            player.move()
            check_collisions(player)
            check_winner()

        update_scoreboard()
        screen.update()

    if not game_over:
        screen.ontimer(game_loop, 120)


def move_left():
    if game_started and not game_over:
        players[0].change_lane(-1)


def move_right():
    if game_started and not game_over:
        players[0].change_lane(1)


def user_boost():
    if game_started and not game_over:
        players[0].apply_boost()


def user_recover():
    if game_started and not game_over:
        players[0].activate_recovery()


def restart_game():
    reset_game()

# ---------- Input setup ----------
screen.listen()
screen.onkey(start_race, "space")
screen.onkey(move_left, "Left")
screen.onkey(move_right, "Right")
screen.onkey(user_boost, "Up")
screen.onkey(user_recover, "Down")
screen.onkey(restart_game, "r")

# ---------- Start everything ----------
reset_game()
game_loop()
screen.mainloop()
