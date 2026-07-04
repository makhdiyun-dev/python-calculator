print("Starting Turtle Animator...")

import math
import random
import time
import turtle
import tkinter as tk


class TurtleAgent:
    def __init__(self, index, color, pen_width=2):
        print(f"Creating Turtle Agent {index} with color {color}")
        self.t = turtle.Turtle(visible=False)
        self.t.hideturtle()
        self.t.penup()
        self.t.speed(0)
        self.t.width(pen_width)
        self.t.color(color)
        self.index = index
        self.phase = random.random() * math.pi * 2
        self.t.setheading(random.uniform(0, 360))
        self.t.showturtle()


class Animator:
    def __init__(self, width=900, height=700):
        self.screen = turtle.Screen()
        self.screen.title("Advanced Turtle Animator")
        self.screen.setup(width=width, height=height)
        self.screen.bgcolor("black")
        self.screen.tracer(0, 0)

        # attach to underlying Tk root so we can add controls
        self.root = self.screen.getcanvas().winfo_toplevel()

        self.agents = []
        self.running = False
        self.speed_delay = 30  # milliseconds between frames
        self.pattern = "Spiral"
        self.presets = [
            "Spiral",
            "Star Burst",
            "Circle Pattern",
            "Random Walk",
            "Square Tunnel",
            "Lissajous",
            "Fountain",
        ]
        self.colors = [
            "#ff4d4d",
            "#ffa64d",
            "#fff34d",
            "#7dff4d",
            "#4dd2ff",
            "#b84dff",
            "#ffffff",
        ]

        self.frame = 0
        self._build_controls()

    def _build_controls(self):
        frame = tk.Frame(self.root)
        frame.pack(side=tk.RIGHT, anchor=tk.N, padx=8, pady=8)

        tk.Label(frame, text="Preset:", fg="white", bg="#222222").pack(anchor=tk.W)
        self.preset_var = tk.StringVar(value=self.pattern)
        opt = tk.OptionMenu(frame, self.preset_var, *self.presets)
        opt.config(width=15)
        opt.pack(anchor=tk.W)

        tk.Label(frame, text="Agents:", fg="white", bg="#222222").pack(anchor=tk.W, pady=(6, 0))
        self.agents_var = tk.IntVar(value=6)
        spin = tk.Spinbox(frame, from_=1, to=30, textvariable=self.agents_var, width=5)
        spin.pack(anchor=tk.W)

        tk.Label(frame, text="Speed (ms):", fg="white", bg="#222222").pack(anchor=tk.W, pady=(6, 0))
        self.speed_var = tk.IntVar(value=self.speed_delay)
        scale = tk.Scale(frame, from_=5, to=200, orient=tk.HORIZONTAL, variable=self.speed_var)
        scale.pack(anchor=tk.W)

        btn_frame = tk.Frame(frame)
        btn_frame.pack(anchor=tk.W, pady=(8, 0))

        self.start_btn = tk.Button(btn_frame, text="Start", command=self.start)
        self.start_btn.grid(row=0, column=0)
        self.stop_btn = tk.Button(btn_frame, text="Stop", command=self.stop, state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=1, padx=(6, 0))

        tk.Button(frame, text="Reset", command=self.reset).pack(anchor=tk.W, pady=(6, 0))
        tk.Button(frame, text="Save PNG", command=self._save_snapshot).pack(anchor=tk.W, pady=(6, 0))

        # tiny styling
        for w in frame.winfo_children():
            try:
                w.config(bg="#222222", fg="white")
            except Exception:
                pass

    def _save_snapshot(self):
        try:
            # use the canvas postscript to save a snapshot
            ps = self.screen.getcanvas().postscript(colormode='color')
            fname = f"turtle_snapshot_{int(time.time())}.ps"
            with open(fname, "w", encoding="utf-8") as f:
                f.write(ps)
            print("Saved snapshot:", fname)
        except Exception as e:
            print("Snapshot failed:", e)

    def create_agents(self, n):
        # clear existing agents
        for a in self.agents:
            try:
                a.t.clear()
                a.t.hideturtle()
            except Exception:
                pass
        self.agents = []
        for i in range(n):
            color = random.choice(self.colors)
            agent = TurtleAgent(i, color, pen_width=random.randint(1, 3))
            agent.t.penup()
            agent.t.goto(random.randint(-200, 200), random.randint(-150, 150))
            agent.t.pendown()
            self.agents.append(agent)

    def start(self):
        if self.running:
            return
        self.pattern = self.preset_var.get()
        n = max(1, int(self.agents_var.get()))
        self.create_agents(n)
        self.speed_delay = int(self.speed_var.get())
        self.running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.frame = 0
        self._animate_loop()

    def stop(self):
        self.running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def reset(self):
        for a in self.agents:
            a.t.clear()
            a.t.penup()
            a.t.home()
            a.t.pendown()

    # Pattern implementations
    def _spiral(self, agent, t):
        step = 1 + (self.frame % 200) / 10.0
        t.forward(step)
        t.right(59 + (agent.index * 3))

    def _star_burst(self, agent, t):
        if self.frame % 10 == 0:
            t.forward(220)
            t.backward(220)
            t.right((self.frame // 10) % 360)

    def _circle_pattern(self, agent, t):
        t.circle(60 + (agent.index * 8))
        t.right(6)

    def _random_walk(self, agent, t):
        t.forward(20 + (agent.index % 4) * 3)
        t.right(random.choice([0, 90, 180, 270]))

    def _square_tunnel(self, agent, t):
        for _ in range(2):
            t.forward(20 + self.frame % 200)
            t.right(90)

    def _lissajous(self, agent, t):
        # move by parametric Lissajous curve around center
        a = 3 + agent.index % 5
        b = 2 + ((agent.index + 1) % 4)
        delta = agent.phase
        scale = 80 + (agent.index * 10)
        x = scale * math.sin(a * self.frame * 0.05 + delta)
        y = scale * math.sin(b * self.frame * 0.04)
        t.goto(x, y)

    def _fountain(self, agent, t):
        angle = (self.frame * 8 + agent.index * 20) % 360
        dist = 50 + ((self.frame + agent.index * 7) % 200)
        t.setheading(angle)
        t.forward(dist % 120)

    def _apply_pattern(self, agent):
        t = agent.t
        # change color slowly
        if self.frame % 6 == 0:
            t.color(random.choice(self.colors))

        pat = self.pattern
        if pat == "Spiral":
            self._spiral(agent, t)
        elif pat == "Star Burst":
            self._star_burst(agent, t)
        elif pat == "Circle Pattern":
            self._circle_pattern(agent, t)
        elif pat == "Random Walk":
            self._random_walk(agent, t)
        elif pat == "Square Tunnel":
            self._square_tunnel(agent, t)
        elif pat == "Lissajous":
            self._lissajous(agent, t)
        elif pat == "Fountain":
            self._fountain(agent, t)
        else:
            self._spiral(agent, t)

    def _animate_loop(self):
        if not self.running:
            return
        # update parameters from UI in case changed
        try:
            self.speed_delay = int(self.speed_var.get())
        except Exception:
            pass

        for agent in self.agents:
            self._apply_pattern(agent)

        self.frame += 1
        self.screen.update()
        # schedule next frame
        self.root.after(self.speed_delay, self._animate_loop)


def main():
    animator = Animator()
    # ensure a dark-themed canvas background for controls
    try:
        animator.root.configure(bg="#222222")
    except Exception:
        pass

    # start paused; the user can choose preset and start
    turtle.mainloop()


if __name__ == "__main__":
    main()