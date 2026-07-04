import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
import random
import io
try:
    from PIL import Image, ImageDraw, ImageGrab
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


class AnimalDrawerApp:
    def __init__(self, root):
        self.root = root
        root.title("Animal Drawer")

        self.control_frame = ttk.Frame(root, padding=8)
        self.control_frame.grid(row=0, column=0, sticky="ns")

        self.canvas = tk.Canvas(root, width=900, height=600, bg="white")
        self.canvas.grid(row=0, column=1, sticky="nsew")

        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        # Controls
        ttk.Label(self.control_frame, text="Animal:").grid(row=0, column=0, sticky="w")
        self.animal_var = tk.StringVar(value="Cat")
        self.animal_combo = ttk.Combobox(self.control_frame, textvariable=self.animal_var, state="readonly")
        self.animal_combo['values'] = (
            "Cat", "Dog", "Bird", "Fish", "Rabbit", "Fox", "Elephant", "Horse", "Lion", "Turtle",
            "Owl", "Penguin", "Dolphin", "Shark", "Whale", "Bear", "Giraffe", "Zebra", "Koala", "Panda",
            "Snake", "Crocodile", "Kangaroo", "Squirrel", "Frog", "Parrot", "Peacock", "Rhino", "Gorilla", "Butterfly",
            "Octopus", "Flamingo", "Hedgehog", "Moose", "Deer", "Eagle"
        )
        self.animal_combo.grid(row=1, column=0, pady=4)
        self.draw_functions = {
            "Cat": self.draw_cat,
            "Dog": self.draw_dog,
            "Bird": self.draw_bird,
            "Fish": self.draw_fish,
            "Rabbit": self.draw_rabbit,
            "Fox": self.draw_fox,
            "Elephant": self.draw_elephant,
            "Horse": self.draw_horse,
            "Lion": self.draw_lion,
            "Turtle": self.draw_turtle,
            "Owl": self.draw_owl,
            "Penguin": self.draw_penguin,
            "Dolphin": self.draw_dolphin,
            "Shark": self.draw_shark,
            "Whale": self.draw_whale,
            "Bear": self.draw_bear,
            "Giraffe": self.draw_giraffe,
            "Zebra": self.draw_zebra,
            "Koala": self.draw_koala,
            "Panda": self.draw_panda,
            "Snake": self.draw_snake,
            "Crocodile": self.draw_crocodile,
            "Kangaroo": self.draw_kangaroo,
            "Squirrel": self.draw_squirrel,
            "Frog": self.draw_frog,
            "Parrot": self.draw_parrot,
            "Peacock": self.draw_peacock,
            "Rhino": self.draw_rhino,
            "Gorilla": self.draw_gorilla,
            "Butterfly": self.draw_butterfly,
            "Octopus": self.draw_octopus,
            "Flamingo": self.draw_flamingo,
            "Hedgehog": self.draw_hedgehog,
            "Moose": self.draw_moose,
            "Deer": self.draw_deer,
            "Eagle": self.draw_eagle
        }

        ttk.Label(self.control_frame, text="Scale:").grid(row=2, column=0, sticky="w")
        self.scale_var = tk.DoubleVar(value=1.0)
        self.scale_slider = ttk.Scale(self.control_frame, from_=0.4, to=2.0, variable=self.scale_var, orient='horizontal')
        self.scale_slider.grid(row=3, column=0, pady=4, sticky="we")

        ttk.Label(self.control_frame, text="Color: ").grid(row=4, column=0, sticky="w")
        self.color = '#6aa84f'
        self.color_button = ttk.Button(self.control_frame, text="Choose Color", command=self.choose_color)
        self.color_button.grid(row=5, column=0, pady=4)

        self.random_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.control_frame, text="Randomize", variable=self.random_var).grid(row=6, column=0, pady=4, sticky='w')

        ttk.Button(self.control_frame, text="Draw", command=self.draw).grid(row=7, column=0, pady=8, sticky='we')
        ttk.Button(self.control_frame, text="Clear", command=self.clear).grid(row=8, column=0, pady=4, sticky='we')
        ttk.Button(self.control_frame, text="Save", command=self.save_image).grid(row=9, column=0, pady=4, sticky='we')

        self.status = ttk.Label(self.control_frame, text="Ready")
        self.status.grid(row=10, column=0, pady=(12,0))

    def choose_color(self):
        c = colorchooser.askcolor(color=self.color, title="Choose main color")
        if c and c[1]:
            self.color = c[1]

    def shade_color(self, hex_color, factor=0.8):
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = max(0, min(255, int(r * factor)))
        g = max(0, min(255, int(g * factor)))
        b = max(0, min(255, int(b * factor)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def rgb_from_hex(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def hex_from_rgb(self, rgb):
        return '#{:02x}{:02x}{:02x}'.format(*rgb)

    def blend_color(self, c1, c2, alpha):
        r1, g1, b1 = self.rgb_from_hex(c1)
        r2, g2, b2 = self.rgb_from_hex(c2)
        return self.hex_from_rgb((
            int(r1 + (r2 - r1) * alpha),
            int(g1 + (g2 - g1) * alpha),
            int(b1 + (b2 - b1) * alpha)
        ))

    def highlight_color(self, color, factor=1.2):
        h = self.shade_color(color, factor)
        return self.blend_color(color, h, 0.5)

    def draw_texture_fur(self, x1, y1, x2, y2, color, density=12):
        for i in range(density):
            a = x1 + (x2 - x1) * (i / density)
            y = y1 + ((-1)**i) * (y2 - y1) * 0.06
            self.canvas.create_line(a, y, a, y + (y2 - y1) * 0.18, fill=self.shade_color(color, 0.85), width=1)

    def draw_spots(self, coords, base_color, spot_color, count=6):
        for i in range(count):
            x = coords[0] + (coords[2] - coords[0]) * (0.2 + 0.6 * (i / count))
            y = coords[1] + (coords[3] - coords[1]) * ((i % 2) * 0.2 + 0.3)
            r = (coords[2] - coords[0]) * 0.08
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=spot_color, outline='')

    def draw_stripes(self, x, y, w, h, stripe_color, count=6, vertical=True):
        for i in range(count):
            if vertical:
                xi = x - w/2 + (i + 0.4) * w / count
                self.canvas.create_line(xi, y - h/2, xi, y + h/2, fill=stripe_color, width=3)
            else:
                yi = y - h/2 + (i + 0.4) * h / count
                self.canvas.create_line(x - w/2, yi, x + w/2, yi, fill=stripe_color, width=3)

    def draw_scale_pattern(self, x, y, w, h, base, accent):
        rows = 4
        cols = 8
        for row in range(rows):
            for col in range(cols):
                rx = x - w/2 + col * (w / cols) + (row % 2) * (w / cols / 2)
                ry = y - h/2 + row * (h / rows)
                self.canvas.create_oval(rx, ry, rx + w / cols * 0.8, ry + h / rows * 0.8, fill=accent, outline='')

    def draw_texture_scales(self, x1, y1, x2, y2, color, rows=4, cols=10):
        accent = self.shade_color(color, 1.15)
        width = x2 - x1
        height = y2 - y1
        for row in range(rows):
            for col in range(cols):
                cx = x1 + (col + 0.5) * width / cols
                cy = y1 + (row + 0.5) * height / rows
                r = min(width / cols, height / rows) * 0.22
                self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=accent, outline='')

    def draw_eye(self, x, y, size=12, pupil_color='black'):
        self.canvas.create_oval(x-size, y-size, x+size, y+size, fill='white', outline='black')
        self.canvas.create_oval(x-size*0.4, y-size*0.2, x+size*0.4, y+size*0.6, fill=pupil_color, outline='')

    def draw_water_ripple(self, x, y, w, h):
        for i in range(3):
            self.canvas.create_arc(x-w/2, y+i*10, x+w/2, y+h+i*10, start=0, extent=180, style='arc', outline='#6fa8dc')

    def clear(self):
        self.canvas.delete("all")
        self.status.config(text="Cleared")

    def draw(self):
        animal = self.animal_var.get()
        scale = float(self.scale_var.get())
        color = self.color
        seed = None
        if self.random_var.get():
            seed = random.randint(0, 999999)
        if seed is not None:
            rnd = random.Random(seed)
        else:
            rnd = random

        cx, cy = 450, 300
        try:
            draw_func = self.draw_functions.get(animal)
            if draw_func is None:
                raise ValueError(f"Unknown animal: {animal}")
            draw_func(cx, cy, scale, color, rnd)
            self.status.config(text=f"Drew {animal}")
        except Exception as e:
            messagebox.showerror("Draw error", str(e))

    # Basic procedural animal drawings using canvas primitives
    def draw_cat(self, x, y, s, color, rnd):
        body = color if color else '#a86f55'
        light = self.highlight_color(body)
        self.canvas.create_oval(x-70*s, y-20*s, x+70*s, y+60*s, fill=body, outline='black', width=2)
        self.canvas.create_polygon(x-70*s, y+10*s, x-100*s, y-70*s, x-20*s, y+10*s, fill=body, outline='black')
        self.canvas.create_polygon(x+70*s, y+10*s, x+100*s, y-70*s, x+20*s, y+10*s, fill=body, outline='black')
        self.draw_eye(x-25*s, y+5*s, 10*s)
        self.draw_eye(x+25*s, y+5*s, 10*s)
        self.canvas.create_polygon(x-18*s, y+30*s, x+18*s, y+30*s, x, y+45*s, fill='#e8b4b4', outline='black')
        for i in range(4):
            self.canvas.create_line(x+10*s + i*12*s, y+35*s, x+55*s + i*5*s, y+40*s, fill='black')
            self.canvas.create_line(x-10*s - i*12*s, y+35*s, x-55*s - i*5*s, y+40*s, fill='black')
        self.draw_texture_fur(x-65*s, y-20*s, x+65*s, y+30*s, body, density=18)
        self.canvas.create_oval(x-50*s, y-50*s, x-20*s, y-30*s, fill=light, outline='')
        self.canvas.create_oval(x+20*s, y-50*s, x+50*s, y-30*s, fill=light, outline='')

    def draw_dog(self, x, y, s, color, rnd):
        coat = color if color else '#9c6a47'
        dark = self.shade_color(coat, 0.8)
        self.canvas.create_oval(x-80*s, y-30*s, x+80*s, y+70*s, fill=coat, outline='black')
        self.canvas.create_oval(x-95*s, y-30*s, x-35*s, y+40*s, fill=coat, outline='black')
        self.canvas.create_oval(x+35*s, y-30*s, x+95*s, y+40*s, fill=coat, outline='black')
        self.canvas.create_oval(x-25*s, y+10*s, x+25*s, y+45*s, fill=self.shade_color(coat, 0.92), outline='black')
        self.draw_eye(x-25*s, y, 10*s)
        self.draw_eye(x+25*s, y, 10*s)
        self.canvas.create_polygon(x-20*s, y+30*s, x, y+55*s, x+20*s, y+30*s, fill='#4f2f1f', outline='black')
        self.canvas.create_line(x+70*s, y+10*s, x+100*s, y+40*s, width=10*s, fill=dark, smooth=True)
        self.draw_texture_fur(x-90*s, y-10*s, x+90*s, y+40*s, coat, density=20)

    def draw_bird(self, x, y, s, color, rnd):
        plumage = color if color else '#73a0c5'
        self.canvas.create_oval(x-50*s, y-30*s, x+50*s, y+30*s, fill=plumage, outline='black')
        self.canvas.create_polygon(x-50*s, y, x-90*s, y-20*s, x-90*s, y+20*s, fill=plumage, outline='black')
        self.canvas.create_polygon(x+30*s, y-10*s, x+90*s, y-35*s, x+60*s, y+20*s, fill=self.shade_color(plumage, 0.85), outline='black')
        self.canvas.create_polygon(x+40*s, y-20*s, x+65*s, y-40*s, x+90*s, y-25*s, fill=self.shade_color(plumage, 0.7), outline='black')
        self.canvas.create_polygon(x+10*s, y-10*s, x+35*s, y+10*s, x+5*s, y+20*s, fill='#f4c542', outline='black')
        self.draw_eye(x-15*s, y-10*s, 8*s)
        for i in range(3):
            self.canvas.create_line(x-15*s + i*10*s, y+30*s, x-15*s + i*10*s, y+50*s, fill='#866644', width=2)
        self.draw_texture_fur(x-40*s, y-20*s, x+40*s, y+20*s, plumage, density=12)

    def draw_fish(self, x, y, s, color, rnd):
        body = color if color else '#4b8baf'
        self.canvas.create_oval(x-80*s, y-30*s, x+20*s, y+30*s, fill=body, outline='black')
        self.canvas.create_polygon(x+20*s, y, x+60*s, y-30*s, x+80*s, y, x+60*s, y+30*s, fill=self.shade_color(body, 0.9), outline='black')
        self.canvas.create_polygon(x-80*s, y, x-120*s, y-20*s, x-140*s, y, x-120*s, y+20*s, fill=self.shade_color(body, 1.1), outline='black')
        self.canvas.create_oval(x-40*s, y-15*s, x-30*s, y-5*s, fill='white', outline='black')
        self.canvas.create_oval(x-38*s, y-13*s, x-32*s, y-7*s, fill='black')
        for i in range(4):
            self.canvas.create_line(x-70*s + i*20*s, y-10*s, x-70*s + i*20*s, y+10*s, fill=self.shade_color(body, 0.7), width=2)
        self.draw_texture_scales(x-70*s, y-20*s, x+10*s, y+20*s, body, rows=4)

    def draw_rabbit(self, x, y, s, color, rnd):
        coat = color if color else '#f2e0d5'
        self.canvas.create_oval(x-60*s, y-20*s, x+60*s, y+60*s, fill=coat, outline='black')
        self.canvas.create_oval(x-20*s, y-25*s, x+20*s, y+25*s, fill=coat, outline='black')
        self.canvas.create_oval(x-35*s, y-90*s, x-15*s, y-25*s, fill=coat, outline='black')
        self.canvas.create_oval(x+15*s, y-90*s, x+35*s, y-25*s, fill=coat, outline='black')
        self.draw_eye(x-18*s, y-15*s, 7*s)
        self.draw_eye(x+18*s, y-15*s, 7*s)
        self.canvas.create_rectangle(x-12*s, y+20*s, x-2*s, y+42*s, fill='white', outline='black')
        self.canvas.create_rectangle(x+2*s, y+20*s, x+12*s, y+42*s, fill='white', outline='black')
        self.canvas.create_oval(x-62*s, y+25*s, x-42*s, y+45*s, fill=self.shade_color(coat, 1.1), outline='black')
        self.draw_texture_fur(x-55*s, y-40*s, x+55*s, y+20*s, coat, density=15)

    def draw_fox(self, x, y, s, color, rnd):
        body_w = 140*s
        body_h = 80*s
        warm = color if color else '#d35400'
        ear_color = '#ffffff'
        # body
        self.canvas.create_oval(x-body_w/2, y-body_h/2, x+body_w/2, y+body_h/2, fill=warm, outline='black')
        # head
        self.canvas.create_oval(x+30*s, y-body_h/2-20*s, x+90*s, y+10*s, fill=warm, outline='black')
        # ears
        self.canvas.create_polygon(x+70*s, y-body_h/2-20*s, x+62*s, y-body_h/2-60*s, x+82*s, y-body_h/2-40*s, fill=warm, outline='black')
        self.canvas.create_polygon(x+50*s, y-body_h/2-20*s, x+42*s, y-body_h/2-60*s, x+62*s, y-body_h/2-40*s, fill=ear_color, outline='black')
        # tail
        self.canvas.create_polygon(x-body_w/2+10*s, y+10*s, x-body_w/2-40*s, y-10*s, x-body_w/2-10*s, y+40*s, fill=self.shade_color(warm, 0.85), outline='black')
        # face
        self.canvas.create_polygon(x+50*s, y-5*s, x+60*s, y+12*s, x+40*s, y+12*s, fill='#ffffff', outline='black')
        self.canvas.create_oval(x+58*s, y, x+66*s, y+8*s, fill='black')

    def draw_elephant(self, x, y, s, color, rnd):
        gray = color if color else '#9b9b9b'
        body_w = 220*s
        body_h = 120*s
        # large body
        self.canvas.create_oval(x-body_w/2, y-body_h/2, x+body_w/2-40*s, y+body_h/2, fill=gray, outline='black')
        # head
        self.canvas.create_oval(x+body_w/4, y-body_h/2+10*s, x+body_w/4+120*s, y+10*s, fill=gray, outline='black')
        # ear
        self.canvas.create_oval(x-body_w/2, y-body_h/2-20*s, x+20*s, y+40*s, fill=self.shade_color(gray, 1.05), outline='black')
        # trunk
        self.canvas.create_line(x+body_w/4+100*s, y-10*s, x+body_w/4+160*s, y+40*s, width=18*s, fill=self.shade_color(gray, 0.9), smooth=True)
        # tusks
        self.canvas.create_polygon(x+body_w/4+30*s, y+10*s, x+body_w/4+70*s, y+5*s, x+body_w/4+70*s, y+12*s, fill='#ffffff', outline='black')

    def draw_horse(self, x, y, s, color, rnd):
        coat = color if color else '#7f6000'
        # body
        self.canvas.create_oval(x-120*s, y-40*s, x+20*s, y+60*s, fill=coat, outline='black')
        # neck/head
        self.canvas.create_polygon(x+10*s, y-40*s, x+70*s, y-70*s, x+90*s, y-40*s, x+30*s, y-10*s, fill=coat, outline='black')
        # legs
        for lx in (-80, -40, 0, 40):
            self.canvas.create_line(x+lx*s, y+60*s, x+lx*s, y+120*s, width=6*s, fill=self.shade_color(coat, 0.8))
        # mane
        for i in range(6):
            self.canvas.create_arc(x+20*s-i*6*s, y-70*s, x+60*s-i*6*s, y-30*s, start=200, extent=120, fill=self.shade_color(coat, 0.7), outline='')

    def draw_lion(self, x, y, s, color, rnd):
        mane = '#c97a00'
        body = color if color else '#d9b38c'
        # body
        self.canvas.create_oval(x-90*s, y-30*s, x+40*s, y+50*s, fill=body, outline='black')
        # head
        self.canvas.create_oval(x+10*s, y-60*s, x+70*s, y+10*s, fill=body, outline='black')
        # mane
        for a in range(12):
            ang = a * 30
            rx = 30*s
            ry = 30*s
            self.canvas.create_oval(x+20*s+rx*0.6*(a%2), y-50*s, x+80*s, y+10*s, fill=mane, outline='')
        # face
        self.canvas.create_oval(x+40*s, y-40*s, x+48*s, y-32*s, fill='black')

    def draw_turtle(self, x, y, s, color, rnd):
        shell = color if color else '#6aa84f'
        # shell
        self.canvas.create_oval(x-100*s, y-60*s, x+100*s, y+60*s, fill=self.shade_color(shell, 0.9), outline='black')
        # shell pattern
        for i in range(5):
            self.canvas.create_oval(x-60*s+i*24*s, y-30*s, x-20*s+i*24*s, y+10*s, fill=self.shade_color(shell, 1.05), outline='')
        # head
        self.canvas.create_oval(x+100*s, y-10*s, x+130*s, y+20*s, fill=self.shade_color(shell, 0.8), outline='black')
        # legs
        for dx in (-80, -40, 40, 80):
            self.canvas.create_oval(x+dx*s-12*s, y+50*s, x+dx*s+12*s, y+70*s, fill=self.shade_color(shell, 0.8), outline='black')

    def draw_owl(self, x, y, s, color, rnd):
        tone = color if color else '#7f6b55'
        body = self.canvas.create_oval(x-50*s, y-40*s, x+50*s, y+60*s, fill=tone, outline='black')
        self.canvas.create_polygon(x-50*s, y+10*s, x-80*s, y-80*s, x-20*s, y+10*s, fill=tone, outline='black')
        self.canvas.create_polygon(x+50*s, y+10*s, x+80*s, y-80*s, x+20*s, y+10*s, fill=tone, outline='black')
        self.draw_eye(x-20*s, y, 12*s)
        self.draw_eye(x+20*s, y, 12*s)
        self.canvas.create_polygon(x-10*s, y+35*s, x+10*s, y+35*s, x+5*s, y+55*s, fill='#e8d8b0', outline='black')
        for i in range(5):
            self.canvas.create_line(x-30*s + i*12*s, y+25*s, x-30*s + i*12*s, y+45*s, fill=self.shade_color(tone, 0.8))

    def draw_penguin(self, x, y, s, color, rnd):
        black = color if color else '#38434a'
        self.canvas.create_oval(x-45*s, y-40*s, x+45*s, y+70*s, fill=black, outline='black')
        self.canvas.create_oval(x-30*s, y-10*s, x+30*s, y+60*s, fill='white', outline='')
        self.canvas.create_polygon(x-20*s, y+20*s, x-50*s, y+40*s, x-20*s, y+50*s, fill=black, outline='black')
        self.canvas.create_polygon(x+20*s, y+20*s, x+50*s, y+40*s, x+20*s, y+50*s, fill=black, outline='black')
        self.canvas.create_polygon(x-10*s, y, x+10*s, y, x, y+20*s, fill='#f4a261', outline='black')
        self.draw_eye(x-15*s, y-20*s, 8*s)
        self.draw_eye(x+15*s, y-20*s, 8*s)

    def draw_dolphin(self, x, y, s, color, rnd):
        blue = color if color else '#6ea4bf'
        self.canvas.create_arc(x-90*s, y-20*s, x+90*s, y+80*s, start=20, extent=140, fill=blue, outline='black', width=2)
        self.canvas.create_polygon(x-30*s, y+20*s, x-70*s, y+55*s, x-20*s, y+50*s, fill=self.shade_color(blue, 0.75), outline='black')
        self.canvas.create_polygon(x+10*s, y, x+50*s, y-40*s, x+80*s, y, fill=self.shade_color(blue, 0.7), outline='black')
        self.draw_eye(x-30*s, y+10*s, 8*s)
        self.draw_water_ripple(x, y+70*s, 100*s, 20*s)

    def draw_shark(self, x, y, s, color, rnd):
        gray = color if color else '#6d7e87'
        self.canvas.create_polygon(x-100*s, y, x+20*s, y-25*s, x+100*s, y, x+20*s, y+25*s, fill=gray, outline='black')
        self.canvas.create_polygon(x-20*s, y-20*s, x-40*s, y-50*s, x-10*s, y-35*s, fill=self.shade_color(gray, 0.8), outline='black')
        self.canvas.create_polygon(x+20*s, y-20*s, x+60*s, y-70*s, x+100*s, y-20*s, fill=self.shade_color(gray, 0.7), outline='black')
        for i in range(5):
            self.canvas.create_line(x-60*s + i*20*s, y-5*s, x-60*s + i*20*s, y+5*s, fill='white', width=2)
        for i in range(3):
            self.canvas.create_polygon(x+70*s - i*20*s, y-8*s + i*6*s, x+80*s - i*20*s, y-2*s + i*6*s, x+70*s - i*20*s, y+8*s + i*6*s, fill='white', outline='black')

    def draw_whale(self, x, y, s, color, rnd):
        blue = color if color else '#396f99'
        self.canvas.create_oval(x-120*s, y-30*s, x+120*s, y+70*s, fill=blue, outline='black')
        self.canvas.create_polygon(x-50*s, y-20*s, x-90*s, y-60*s, x-80*s, y-10*s, fill=self.shade_color(blue, 0.75), outline='black')
        self.canvas.create_polygon(x+80*s, y-10*s, x+140*s, y-40*s, x+120*s, y+20*s, fill=self.shade_color(blue, 0.8), outline='black')
        self.draw_eye(x-40*s, y+10*s, 8*s)
        self.canvas.create_polygon(x-20*s, y-40*s, x, y-80*s, x+20*s, y-40*s, fill='white', outline='black')

    def draw_bear(self, x, y, s, color, rnd):
        brown = color if color else '#8b5a2b'
        self.canvas.create_oval(x-70*s, y-20*s, x+70*s, y+70*s, fill=brown, outline='black')
        self.canvas.create_oval(x-60*s, y-60*s, x-20*s, y-20*s, fill=brown, outline='black')
        self.canvas.create_oval(x+20*s, y-60*s, x+60*s, y-20*s, fill=brown, outline='black')
        self.canvas.create_oval(x-20*s, y+20*s, x+20*s, y+50*s, fill='#d8b38c', outline='black')
        self.draw_eye(x-18*s, y-40*s, 8*s)
        self.draw_eye(x+18*s, y-40*s, 8*s)
        self.canvas.create_oval(x-10*s, y-10*s, x+10*s, y+10*s, fill='#472b1a', outline='black')

    def draw_giraffe(self, x, y, s, color, rnd):
        yellow = color if color else '#e0b95a'
        self.canvas.create_rectangle(x-35*s, y-20*s, x+35*s, y+80*s, fill=yellow, outline='black')
        self.canvas.create_rectangle(x-15*s, y-90*s, x+15*s, y-20*s, fill=yellow, outline='black')
        self.canvas.create_oval(x-20*s, y-110*s, x-10*s, y-90*s, fill=yellow, outline='black')
        self.canvas.create_oval(x+10*s, y-110*s, x+20*s, y-90*s, fill=yellow, outline='black')
        self.draw_stripes(x, y+20*s, 70*s, 100*s, '#9b5d14', count=8, vertical=False)
        self.draw_eye(x+5*s, y-80*s, 7*s)
        for i in range(5):
            self.canvas.create_oval(x-25*s + i*12*s, y+10*s + (i%2)*8*s, x-15*s + i*12*s, y+20*s + (i%2)*8*s, fill='#9b5d14', outline='')

    def draw_zebra(self, x, y, s, color, rnd):
        white = '#ffffff'
        self.canvas.create_oval(x-70*s, y-30*s, x+70*s, y+60*s, fill=white, outline='black')
        self.draw_stripes(x, y+15*s, 120*s, 120*s, '#000000', count=10, vertical=True)
        self.canvas.create_polygon(x-70*s, y-20*s, x-100*s, y-70*s, x-40*s, y-20*s, fill=white, outline='black')
        self.create_muzzle_and_ears(x, y, s, fill='#ffffff')

    def create_muzzle_and_ears(self, x, y, s, fill):
        self.canvas.create_polygon(x+20*s, y-10*s, x+60*s, y-55*s, x+40*s, y-5*s, fill=fill, outline='black')
        self.canvas.create_oval(x-40*s, y+20*s, x-10*s, y+50*s, fill=fill, outline='black')

    def draw_koala(self, x, y, s, color, rnd):
        gray = color if color else '#9aa6a8'
        self.canvas.create_oval(x-45*s, y-40*s, x+45*s, y+60*s, fill=gray, outline='black')
        self.canvas.create_oval(x-55*s, y-85*s, x-15*s, y-45*s, fill=gray, outline='black')
        self.canvas.create_oval(x+15*s, y-85*s, x+55*s, y-45*s, fill=gray, outline='black')
        self.canvas.create_oval(x-15*s, y-10*s, x+15*s, y+20*s, fill='#2b2b2b', outline='black')
        self.draw_eye(x-20*s, y-30*s, 6*s)
        self.draw_eye(x+20*s, y-30*s, 6*s)

    def draw_panda(self, x, y, s, color, rnd):
        self.canvas.create_oval(x-50*s, y-40*s, x+50*s, y+60*s, fill='#ffffff', outline='black')
        self.canvas.create_oval(x-40*s, y-30*s, x-10*s, y+5*s, fill='black', outline='')
        self.canvas.create_oval(x+10*s, y-30*s, x+40*s, y+5*s, fill='black', outline='')
        self.canvas.create_oval(x-10*s, y+15*s, x+10*s, y+35*s, fill='black', outline='')
        self.draw_eye(x-20*s, y-20*s, 7*s)
        self.draw_eye(x+20*s, y-20*s, 7*s)
        self.canvas.create_oval(x-15*s, y+30*s, x+15*s, y+50*s, fill='#ffffff', outline='black')

    def draw_snake(self, x, y, s, color, rnd):
        green = color if color else '#739472'
        points = [x-100*s, y+20*s, x-80*s, y-40*s, x-40*s, y-10*s, x-10*s, y-35*s, x+20*s, y-10*s, x+40*s, y-20*s]
        self.canvas.create_line(*points, fill=green, width=16*s, smooth=True)
        self.canvas.create_oval(x+40*s, y-25*s, x+60*s, y-5*s, fill=green, outline='black')
        self.canvas.create_line(x+55*s, y-15*s, x+70*s, y-25*s, fill='red', width=2)
        for i in range(5):
            self.canvas.create_oval(x-90*s + i*30*s, y+5*s, x-82*s + i*30*s, y+13*s, fill=self.shade_color(green, 0.7), outline='')

    def draw_crocodile(self, x, y, s, color, rnd):
        olive = color if color else '#5a6b2d'
        self.canvas.create_rectangle(x-110*s, y-20*s, x+90*s, y+30*s, fill=olive, outline='black')
        self.canvas.create_polygon(x-50*s, y-20*s, x-30*s, y-50*s, x-10*s, y-20*s, fill=olive, outline='black')
        for i in range(8):
            self.canvas.create_oval(x-90*s + i*25*s, y-20*s, x-80*s + i*25*s, y-10*s, fill=self.shade_color(olive, 0.75), outline='')
        self.canvas.create_polygon(x+90*s, y-10*s, x+110*s, y-25*s, x+110*s, y+5*s, fill='#d9d9d9', outline='black')

    def draw_kangaroo(self, x, y, s, color, rnd):
        russet = color if color else '#b67b46'
        self.canvas.create_polygon(x-50*s, y+20*s, x-10*s, y-80*s, x+60*s, y-10*s, x+20*s, y+90*s, fill=russet, outline='black')
        self.canvas.create_oval(x-35*s, y+50*s, x+5*s, y+100*s, fill=russet, outline='black')
        self.canvas.create_oval(x+15*s, y+40*s, x+60*s, y+95*s, fill=russet, outline='black')
        self.canvas.create_line(x+60*s, y+90*s, x+110*s, y+50*s, width=15*s, fill=russet)

    def draw_squirrel(self, x, y, s, color, rnd):
        brown = color if color else '#a26630'
        self.canvas.create_oval(x-35*s, y-20*s, x+35*s, y+50*s, fill=brown, outline='black')
        self.canvas.create_oval(x-45*s, y-60*s, x-15*s, y-20*s, fill=brown, outline='black')
        self.canvas.create_oval(x+20*s, y-50*s, x+65*s, y+35*s, fill=self.shade_color(brown, 0.8), outline='black')
        self.draw_eye(x-15*s, y-10*s, 6*s)
        self.draw_eye(x+10*s, y-10*s, 6*s)
        self.canvas.create_oval(x-10*s, y+30*s, x+10*s, y+42*s, fill='#5d3a16', outline='black')

    def draw_frog(self, x, y, s, color, rnd):
        green = color if color else '#6da544'
        self.canvas.create_oval(x-50*s, y-20*s, x+50*s, y+40*s, fill=green, outline='black')
        self.canvas.create_oval(x-40*s, y-40*s, x-10*s, y-10*s, fill=green, outline='black')
        self.canvas.create_oval(x+10*s, y-40*s, x+40*s, y-10*s, fill=green, outline='black')
        self.draw_eye(x-20*s, y-35*s, 8*s)
        self.draw_eye(x+20*s, y-35*s, 8*s)
        for i in (-1, 1):
            self.canvas.create_line(x+30*i*s, y+40*s, x+40*i*s, y+70*s, fill=green, width=8*s)

    def draw_parrot(self, x, y, s, color, rnd):
        body = color if color else '#2c7c76'
        self.canvas.create_oval(x-35*s, y-20*s, x+35*s, y+60*s, fill=body, outline='black')
        self.canvas.create_polygon(x-20*s, y+10*s, x-50*s, y+40*s, x-15*s, y+45*s, fill=self.shade_color(body, 0.8), outline='black')
        self.canvas.create_polygon(x+20*s, y-20*s, x+70*s, y-60*s, x+40*s, y+15*s, fill='#b02e0c', outline='black')
        self.canvas.create_polygon(x+10*s, y+20*s, x+30*s, y+5*s, x+45*s, y+25*s, fill='#ffd966', outline='black')
        self.draw_eye(x, y-10*s, 7*s)

    def draw_peacock(self, x, y, s, color, rnd):
        teal = color if color else '#2a6f97'
        self.canvas.create_oval(x-35*s, y-10*s, x+35*s, y+50*s, fill=teal, outline='black')
        for i in range(8):
            angle = i * 20
            dx = 80*s * rnd.uniform(0.8, 1.0)
            dy = 80*s
            self.canvas.create_oval(x + dx*0.9 - 25*s, y - dy + i*8*s, x + dx*0.9 + 25*s, y - dy + i*8*s + 30*s, fill=self.shade_color(teal, 1.1), outline='')
            self.canvas.create_oval(x + dx*0.9 - 8*s, y - dy + i*8*s + 8*s, x + dx*0.9 + 8*s, y - dy + i*8*s + 22*s, fill='#ffd966', outline='')
        self.draw_eye(x, y+5*s, 8*s)

    def draw_rhino(self, x, y, s, color, rnd):
        gray = color if color else '#7c7f7e'
        self.canvas.create_oval(x-70*s, y-30*s, x+70*s, y+50*s, fill=gray, outline='black')
        self.canvas.create_polygon(x+40*s, y-40*s, x+80*s, y-70*s, x+60*s, y-20*s, fill=self.shade_color(gray, 0.8), outline='black')
        self.canvas.create_oval(x-50*s, y-50*s, x-10*s, y-10*s, fill=gray, outline='black')
        self.draw_eye(x-20*s, y-20*s, 8*s)

    def draw_gorilla(self, x, y, s, color, rnd):
        dark = color if color else '#3c2f2a'
        self.canvas.create_oval(x-55*s, y-20*s, x+55*s, y+70*s, fill=dark, outline='black')
        self.canvas.create_oval(x-65*s, y-10*s, x-35*s, y+50*s, fill=dark, outline='black')
        self.canvas.create_oval(x+35*s, y-10*s, x+65*s, y+50*s, fill=dark, outline='black')
        self.canvas.create_oval(x-35*s, y-20*s, x+35*s, y+20*s, fill=self.shade_color(dark, 1.05), outline='black')
        self.draw_eye(x-15*s, y-20*s, 8*s)
        self.draw_eye(x+15*s, y-20*s, 8*s)

    def draw_butterfly(self, x, y, s, color, rnd):
        body = color if color else '#5c4d7d'
        self.canvas.create_oval(x-10*s, y-20*s, x+10*s, y+40*s, fill=body, outline='black')
        for dx in (-1, 1):
            self.canvas.create_oval(x+dx*40*s, y-30*s, x+dx*10*s, y+30*s, fill=self.shade_color(body, 1.2), outline='black')
            for i in range(3):
                self.canvas.create_oval(x+dx*(25*s - i*8*s), y-20*s + i*15*s, x+dx*(35*s - i*8*s), y-10*s + i*15*s, fill='#f4a7b9', outline='')

    def draw_octopus(self, x, y, s, color, rnd):
        purple = color if color else '#7c4a96'
        self.canvas.create_oval(x-45*s, y-30*s, x+45*s, y+40*s, fill=purple, outline='black')
        for i in range(6):
            self.canvas.create_line(x-40*s + i*16*s, y+35*s, x-60*s + i*22*s, y+75*s, fill=purple, width=10*s, smooth=True)
        self.draw_eye(x-15*s, y-10*s, 6*s)
        self.draw_eye(x+15*s, y-10*s, 6*s)

    def draw_flamingo(self, x, y, s, color, rnd):
        pink = color if color else '#f298c0'
        self.canvas.create_oval(x-30*s, y-20*s, x+30*s, y+50*s, fill=pink, outline='black')
        self.canvas.create_polygon(x-10*s, y+20*s, x-60*s, y+120*s, x-20*s, y+120*s, fill=pink, outline='black')
        self.canvas.create_line(x+20*s, y+50*s, x+20*s, y+140*s, fill='#a34267', width=6*s)
        self.canvas.create_polygon(x+30*s, y, x+40*s, y-20*s, x+65*s, y+5*s, fill='#e7669b', outline='black')
        self.draw_eye(x+10*s, y-10*s, 6*s)

    def draw_hedgehog(self, x, y, s, color, rnd):
        brown = color if color else '#8a6234'
        self.canvas.create_oval(x-60*s, y-20*s, x+40*s, y+40*s, fill=brown, outline='black')
        for i in range(12):
            angle = i * 30
            self.canvas.create_line(x-20*s + i*6*s, y-10*s - i*2*s, x-40*s + i*6*s, y-30*s - i*2*s, fill=self.shade_color(brown, 0.7), width=2)
        self.draw_eye(x+10*s, y-10*s, 6*s)

    def draw_moose(self, x, y, s, color, rnd):
        brown = color if color else '#5d3a20'
        self.canvas.create_oval(x-70*s, y-20*s, x+70*s, y+60*s, fill=brown, outline='black')
        self.canvas.create_oval(x-30*s, y-70*s, x+30*s, y-20*s, fill=brown, outline='black')
        self.canvas.create_polygon(x-40*s, y-70*s, x-80*s, y-130*s, x-30*s, y-100*s, fill=brown, outline='black')
        self.canvas.create_polygon(x+40*s, y-70*s, x+80*s, y-130*s, x+30*s, y-100*s, fill=brown, outline='black')
        self.draw_eye(x-15*s, y-40*s, 6*s)
        self.draw_eye(x+15*s, y-40*s, 6*s)

    def draw_deer(self, x, y, s, color, rnd):
        tan = color if color else '#c1875e'
        self.canvas.create_oval(x-60*s, y-20*s, x+60*s, y+40*s, fill=tan, outline='black')
        self.canvas.create_oval(x-35*s, y-70*s, x+35*s, y-20*s, fill=tan, outline='black')
        self.canvas.create_polygon(x-35*s, y-70*s, x-60*s, y-110*s, x-25*s, y-90*s, fill=tan, outline='black')
        self.canvas.create_polygon(x+35*s, y-70*s, x+60*s, y-110*s, x+25*s, y-90*s, fill=tan, outline='black')
        self.draw_eye(x-15*s, y-40*s, 6*s)
        self.draw_eye(x+15*s, y-40*s, 6*s)
        self.draw_spots([x-25*s, y-10*s, x+25*s, y+40*s], tan, self.shade_color(tan, 0.6), count=4)

    def draw_eagle(self, x, y, s, color, rnd):
        brown = color if color else '#7f5f3d'
        self.canvas.create_polygon(x-70*s, y+20*s, x-35*s, y-60*s, x-5*s, y-30*s, x+10*s, y-80*s, x+45*s, y-20*s, x+70*s, y+20*s, fill=brown, outline='black')
        self.canvas.create_oval(x-20*s, y-40*s, x+20*s, y+10*s, fill=brown, outline='black')
        self.canvas.create_polygon(x-10*s, y-10*s, x+10*s, y-10*s, x, y+15*s, fill='#e7d28a', outline='black')
        self.draw_eye(x-10*s, y-25*s, 6*s)
        self.draw_eye(x+10*s, y-25*s, 6*s)

    def save_image(self):
        fname = filedialog.asksaveasfilename(defaultextension='.png', filetypes=[('PNG', '*.png'), ('PostScript', '*.ps')])
        if not fname:
            return
        # Try to use PIL for a crisp export
        try:
            if PIL_AVAILABLE:
                # make a postscript snapshot then convert
                ps = self.canvas.postscript(colormode='color')
                img = Image.open(io.BytesIO(ps.encode('utf-8')))
                img.save(fname, 'PNG')
            else:
                # fallback: save postscript
                if fname.lower().endswith('.ps'):
                    with open(fname, 'w', encoding='utf-8') as f:
                        f.write(self.canvas.postscript(colormode='color'))
                else:
                    messagebox.showinfo('Save', 'Pillow not available; saving PostScript instead (.ps)')
                    psname = fname + '.ps'
                    with open(psname, 'w', encoding='utf-8') as f:
                        f.write(self.canvas.postscript(colormode='color'))
            self.status.config(text=f"Saved to {fname}")
        except Exception as e:
            messagebox.showerror('Save error', str(e))


def main():
    root = tk.Tk()
    app = AnimalDrawerApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
