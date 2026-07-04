import random
import tkinter as tk


class DinoGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Dino Runner Replica")
        self.root.resizable(False, False)

        self.width = 800
        self.height = 300
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg="#f7f7f7", highlightthickness=0)
        self.canvas.pack()

        self.ground_y = 235
        self.dino_x = 70
        self.dino_y = self.ground_y - 52
        self.dino_width = 44
        self.dino_height = 52
        self.velocity_y = 0
        self.is_jumping = False
        self.gravity = 0.55
        self.jump_power = 11
        self.crouching = False
        self.run_cycle = 0

        self.obstacles = []
        self.clouds = []
        self.score = 0
        self.frame = 0
        self.spawn_timer = 0
        self.game_over = False
        self.running = True

        self._build_scene()
        self.root.bind("<KeyPress>", self.handle_key_down)
        self.root.bind("<KeyRelease>", self.handle_key_up)
        self.loop()
        self.root.mainloop()

    def _build_scene(self):
        self.canvas.create_rectangle(0, self.ground_y, self.width, self.height, fill="#d8d8d8", outline="")
        self.canvas.create_line(0, self.ground_y, self.width, self.ground_y, fill="#8c8c8c", width=2)

        self.canvas.create_oval(680, 35, 740, 95, fill="#ffd54f", outline="")
        self.clouds = [
            self.canvas.create_oval(120, 55, 185, 90, fill="#ffffff", outline=""),
            self.canvas.create_oval(150, 40, 220, 75, fill="#ffffff", outline=""),
            self.canvas.create_oval(520, 70, 585, 105, fill="#ffffff", outline=""),
            self.canvas.create_oval(545, 55, 620, 90, fill="#ffffff", outline=""),
        ]

        self.dino_parts = {}
        self.dino_parts["body"] = self.canvas.create_polygon(
            self.dino_x + 8, self.dino_y + 18,
            self.dino_x + 18, self.dino_y + 8,
            self.dino_x + 32, self.dino_y + 8,
            self.dino_x + 40, self.dino_y + 16,
            self.dino_x + 34, self.dino_y + 30,
            self.dino_x + 14, self.dino_y + 30,
            fill="#4caf50", outline="#2e7d32", smooth=True
        )
        self.dino_parts["head"] = self.canvas.create_oval(
            self.dino_x + 28, self.dino_y + 6, self.dino_x + 42, self.dino_y + 20,
            fill="#4caf50", outline="#2e7d32"
        )
        self.dino_parts["eye"] = self.canvas.create_oval(self.dino_x + 37, self.dino_y + 11, self.dino_x + 39, self.dino_y + 13, fill="#111")
        self.dino_parts["tail"] = self.canvas.create_line(self.dino_x + 6, self.dino_y + 20, self.dino_x + 14, self.dino_y + 14, fill="#2e7d32", width=4)
        self.dino_parts["leg_left"] = self.canvas.create_line(self.dino_x + 14, self.dino_y + 30, self.dino_x + 14, self.dino_y + 46, fill="#2e7d32", width=4)
        self.dino_parts["leg_right"] = self.canvas.create_line(self.dino_x + 28, self.dino_y + 30, self.dino_x + 28, self.dino_y + 46, fill="#2e7d32", width=4)
        self.dino_parts["arm"] = self.canvas.create_line(self.dino_x + 24, self.dino_y + 18, self.dino_x + 32, self.dino_y + 24, fill="#2e7d32", width=4)

        self.score_text = self.canvas.create_text(20, 20, text="Score: 0", anchor="nw", font=("Arial", 14, "bold"))
        self.message_text = self.canvas.create_text(self.width // 2, 80, text="", font=("Arial", 24, "bold"), fill="#333")

    def handle_key_down(self, event):
        if self.game_over:
            if event.keysym in {"Return", "r", "R"}:
                self.reset_game()
            return

        if event.keysym in {"space", "Up", "w", "W"}:
            self.jump()
        elif event.keysym in {"Down", "s", "S", "Control_L", "Control_R"}:
            self.crouching = True

    def handle_key_up(self, event):
        if event.keysym in {"Down", "s", "S", "Control_L", "Control_R"}:
            self.crouching = False

    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.velocity_y = -self.jump_power

    def reset_game(self):
        self.canvas.delete("all")
        self.obstacles.clear()
        self.clouds = []
        self.score = 0
        self.frame = 0
        self.spawn_timer = 0
        self.game_over = False
        self.is_jumping = False
        self.crouching = False
        self.velocity_y = 0
        self.dino_x = 70
        self.dino_y = self.ground_y - 52
        self._build_scene()

    def loop(self):
        if not self.running:
            return

        self.frame += 1
        self.update_dino()
        self.update_obstacles()
        self.update_clouds()
        self.update_score()
        self.check_collisions()
        self.root.after(16, self.loop)

    def update_dino(self):
        if self.is_jumping:
            self.velocity_y += self.gravity
            self.dino_y += self.velocity_y
            if self.dino_y >= self.ground_y - self.dino_height:
                self.dino_y = self.ground_y - self.dino_height
                self.velocity_y = 0
                self.is_jumping = False

        self.run_cycle = 1 - self.run_cycle if self.frame % 8 == 0 and not self.is_jumping and not self.crouching else self.run_cycle

        body_y = self.dino_y
        if self.crouching and not self.is_jumping:
            body_h = 34
            body_y = self.ground_y - body_h
            leg_top_y = body_y + body_h - 4
            leg_bottom_y = self.ground_y + 8
            self.canvas.coords(self.dino_parts["body"], self.dino_x + 8, body_y + 10, self.dino_x + 18, body_y + 4, self.dino_x + 30, body_y + 4, self.dino_x + 38, body_y + 10, self.dino_x + 34, body_y + 24, self.dino_x + 14, body_y + 24)
            self.canvas.coords(self.dino_parts["head"], self.dino_x + 26, body_y + 2, self.dino_x + 40, body_y + 16)
            self.canvas.coords(self.dino_parts["eye"], self.dino_x + 35, body_y + 8, self.dino_x + 37, body_y + 10)
            self.canvas.coords(self.dino_parts["tail"], self.dino_x + 6, body_y + 12, self.dino_x + 14, body_y + 8)
            self.canvas.coords(self.dino_parts["leg_left"], self.dino_x + 16, leg_top_y, self.dino_x + 14, leg_bottom_y)
            self.canvas.coords(self.dino_parts["leg_right"], self.dino_x + 28, leg_top_y, self.dino_x + 30, leg_bottom_y)
            self.canvas.coords(self.dino_parts["arm"], self.dino_x + 22, body_y + 12, self.dino_x + 30, body_y + 16)
        else:
            body_h = self.dino_height
            body_y = self.dino_y
            leg_offset = 6 if self.run_cycle == 0 else -6
            leg_top_y = body_y + body_h - 4
            leg_bottom_y = self.ground_y + 14
            self.canvas.coords(self.dino_parts["body"], self.dino_x + 8, body_y + 18, self.dino_x + 18, body_y + 8, self.dino_x + 32, body_y + 8, self.dino_x + 40, body_y + 16, self.dino_x + 34, body_y + 30, self.dino_x + 14, body_y + 30)
            self.canvas.coords(self.dino_parts["head"], self.dino_x + 28, body_y + 6, self.dino_x + 42, body_y + 20)
            self.canvas.coords(self.dino_parts["eye"], self.dino_x + 37, body_y + 11, self.dino_x + 39, body_y + 13)
            self.canvas.coords(self.dino_parts["tail"], self.dino_x + 6, body_y + 20, self.dino_x + 14, body_y + 14)
            self.canvas.coords(self.dino_parts["leg_left"], self.dino_x + 14, leg_top_y, self.dino_x + 14 + leg_offset, leg_bottom_y)
            self.canvas.coords(self.dino_parts["leg_right"], self.dino_x + 28, leg_top_y, self.dino_x + 28 - leg_offset, leg_bottom_y)
            self.canvas.coords(self.dino_parts["arm"], self.dino_x + 24, body_y + 18, self.dino_x + 32, body_y + 24)

    def update_obstacles(self):
        if self.game_over:
            return

        self.spawn_timer += 1
        speed = 7 + min(self.score // 60, 10)
        spawn_gap = max(24, 95 - self.score // 18 - (self.score // 250) * 10)
        if self.spawn_timer > spawn_gap:
            self.spawn_timer = 0
            if self.score > 220 and random.random() < 0.25:
                self._spawn_hard_cactus()
            elif self.score > 300 and random.random() < 0.2:
                self._spawn_bird_group()
            elif random.random() < 0.65 + min(self.score // 600, 0.15):
                self._spawn_cactus()
            else:
                self._spawn_bird()

        for obstacle in list(self.obstacles):
            obstacle["x"] -= speed
            if obstacle["kind"] == "cactus" or obstacle["kind"] == "hard_cactus":
                self._update_cactus(obstacle)
            else:
                self._update_bird(obstacle)
            if obstacle["x"] + obstacle["w"] < -10:
                for item in obstacle["items"]:
                    self.canvas.delete(item)
                self.obstacles.remove(obstacle)

    def _spawn_cactus(self):
        size = random.randint(24, 40)
        if self.score > 180 and random.random() < 0.25:
            self._spawn_hard_cactus(size)
            return

        items = []
        items.append(self.canvas.create_rectangle(self.width + 20, self.ground_y - size, self.width + 20 + size // 2, self.ground_y, fill="#2e7d32", outline="#1b5e20"))
        items.append(self.canvas.create_rectangle(self.width + 20 + size // 4, self.ground_y - size - size // 3, self.width + 20 + size // 2 + size // 6, self.ground_y - size // 2, fill="#2e7d32", outline="#1b5e20"))
        items.append(self.canvas.create_rectangle(self.width + 20 + size // 2, self.ground_y - size, self.width + 20 + size, self.ground_y - size // 4, fill="#2e7d32", outline="#1b5e20"))
        self.obstacles.append({"kind": "cactus", "x": self.width + 20, "y": self.ground_y - size, "w": size, "h": size, "items": items})

    def _spawn_hard_cactus(self, size=None):
        size = size or random.randint(28, 44)
        items = []
        items.append(self.canvas.create_rectangle(self.width + 20, self.ground_y - size, self.width + 20 + size // 2, self.ground_y, fill="#2e7d32", outline="#1b5e20"))
        items.append(self.canvas.create_rectangle(self.width + 20 + size // 4, self.ground_y - size - size // 3, self.width + 20 + size // 2 + size // 6, self.ground_y - size // 2, fill="#2e7d32", outline="#1b5e20"))
        items.append(self.canvas.create_rectangle(self.width + 20 + size // 2, self.ground_y - size, self.width + 20 + size, self.ground_y - size // 4, fill="#2e7d32", outline="#1b5e20"))
        items.append(self.canvas.create_rectangle(self.width + 20 + size // 3, self.ground_y - size - size // 2, self.width + 20 + size // 2 + size // 8, self.ground_y - size // 4, fill="#2e7d32", outline="#1b5e20"))
        self.obstacles.append({"kind": "hard_cactus", "x": self.width + 20, "y": self.ground_y - size, "w": size + 16, "h": size, "items": items})

    def _update_cactus(self, obstacle):
        offset = 6 if obstacle["kind"] == "hard_cactus" else 0
        self.canvas.coords(obstacle["items"][0], obstacle["x"], self.ground_y - 20 - offset, obstacle["x"] + 12, self.ground_y)
        self.canvas.coords(obstacle["items"][1], obstacle["x"] + 4, self.ground_y - 35 - offset, obstacle["x"] + 14, self.ground_y - 12 - offset)
        self.canvas.coords(obstacle["items"][2], obstacle["x"] + 12, self.ground_y - 22 - offset, obstacle["x"] + 22, self.ground_y - 6 - offset)
        if obstacle["kind"] == "hard_cactus":
            self.canvas.coords(obstacle["items"][3], obstacle["x"] + 10, self.ground_y - 46 - offset, obstacle["x"] + 18, self.ground_y - 10 - offset)

    def _spawn_bird(self):
        y = random.randint(140, 190)
        items = []
        items.append(self.canvas.create_oval(self.width + 20, y, self.width + 40, y + 16, fill="#444", outline="#222"))
        items.append(self.canvas.create_oval(self.width + 34, y - 4, self.width + 46, y + 8, fill="#444", outline="#222"))
        items.append(self.canvas.create_line(self.width + 26, y + 8, self.width + 34, y + 2, fill="#222", width=2))
        self.obstacles.append({"kind": "bird", "x": self.width + 20, "y": y, "w": 28, "h": 16, "items": items, "phase": 0})

    def _spawn_bird_group(self):
        count = 2 if self.score > 400 else 1
        for i in range(count):
            self._spawn_bird()
            if i == 0:
                self.obstacles[-1]["x"] += 40
                self.obstacles[-1]["y"] += 20

    def _update_bird(self, obstacle):
        obstacle["phase"] = (obstacle["phase"] + 1) % 6
        wing_offset = 4 if obstacle["phase"] < 3 else -2
        self.canvas.coords(obstacle["items"][0], obstacle["x"], obstacle["y"], obstacle["x"] + 20, obstacle["y"] + 16)
        self.canvas.coords(obstacle["items"][1], obstacle["x"] + 14, obstacle["y"] - 4, obstacle["x"] + 26, obstacle["y"] + 8)
        self.canvas.coords(obstacle["items"][2], obstacle["x"] + 12, obstacle["y"] + 8, obstacle["x"] + 20 + wing_offset, obstacle["y"] + 2)

    def update_clouds(self):
        for cloud in self.clouds:
            self.canvas.move(cloud, -1, 0)
            x1, y1, x2, y2 = self.canvas.coords(cloud)
            if x2 < -20:
                self.canvas.move(cloud, self.width + 100, 0)

    def update_score(self):
        if self.game_over:
            return
        self.score += 1
        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score // 5}")

    def check_collisions(self):
        if self.game_over:
            return

        if self.crouching and not self.is_jumping:
            dino_box = (self.dino_x + 8, self.ground_y - 34, self.dino_x + 42, self.ground_y)
        else:
            dino_box = (self.dino_x + 8, self.dino_y + 6, self.dino_x + 40, self.dino_y + self.dino_height)

        for obstacle in self.obstacles:
            if obstacle["kind"] == "bird":
                obs_box = (obstacle["x"], obstacle["y"], obstacle["x"] + obstacle["w"], obstacle["y"] + obstacle["h"])
            else:
                obs_box = (obstacle["x"], self.ground_y - obstacle["h"], obstacle["x"] + obstacle["w"], self.ground_y)

            if self._boxes_overlap(dino_box, obs_box):
                self.game_over = True
                self.canvas.itemconfig(self.message_text, text="Game Over\nPress Enter to restart")
                return

    def _boxes_overlap(self, a, b):
        return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


if __name__ == "__main__":
    DinoGame()
