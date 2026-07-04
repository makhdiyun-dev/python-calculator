import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from . import db
from . import ai_buddy
from . import memes as memes_mod
import threading
import csv
import time
import os
from datetime import datetime, date, timedelta
import random
import textwrap

try:
    from PIL import ImageGrab
except Exception:
    ImageGrab = None

try:
    import matplotlib.pyplot as plt
except Exception:
    plt = None
try:
    import winsound
except Exception:
    winsound = None


# A short curated list of famous motivational quotes (attributed)
QUOTES = [
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("You miss 100% of the shots you don't take.", "Wayne Gretzky"),
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("The best way out is always through.", "Robert Frost"),
    ("Act as if what you do makes a difference. It does.", "William James"),
    ("Don't watch the clock; do what it does. Keep going.", "Sam Levenson"),
]

# Simple sticker set (emoji-based)
STICKERS = ["💪", "🌟", "🔥", "🧠", "✨", "🌈", "👍", "🤝"]

AFFIRMATIONS = [
    "You are doing your best, and that is enough.",
    "Progress, not perfection.",
    "Small steps every day lead to big changes.",
    "You are resilient and capable.",
    "Breathe. One moment at a time.",
]

DAILY_PROMPTS = [
    "What is one thing I'm grateful for today?",
    "What's a small win I had today?",
    "What made me feel stressed today, and why?",
    "Describe a moment today when you felt calm.",
    "What's one thing I can do tomorrow to support my wellbeing?",
]

STOPWORDS = set([
    'the','and','is','in','it','of','to','a','i','that','for','on','with','my','you','me','was','are','be'
])

# Small meme bank (text/emoji) — deterministic per day
MEMES = [
    "Why don’t scientists trust atoms? Because they make up everything! 😂",
    "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.' 😴",
    "Me: 'I'm on a seafood diet.' Also me: 'I see food and I eat it.' 🍤😅",
    "I would tell you a joke about construction, but I'm still working on it. 🛠️",
    "Parallel lines have so much in common. Too bad they'll never meet. 🤷‍♂️",
    "I asked the librarian if the library had books on paranoia. She whispered, 'They're right behind you.' 👀",
]


class MentalHealthApp:
    def __init__(self, root):
        self.root = root
        root.title("Men's Mental Health — Companion")
        root.geometry("900x600")

        db.init_db()

        self.current_user = None

        # start with login/register
        self._show_login()

    def _show_login(self):
        win = tk.Toplevel(self.root)
        win.title("Login")
        win.geometry("320x200")
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Username:").pack(pady=(12, 0))
        user_entry = tk.Entry(win)
        user_entry.pack(padx=12)

        tk.Label(win, text="Password:").pack(pady=(8, 0))
        pass_entry = tk.Entry(win, show="*")
        pass_entry.pack(padx=12)

        def do_login():
            username = user_entry.get().strip()
            password = pass_entry.get().strip()
            if not username or not password:
                messagebox.showwarning("Missing", "Enter username and password")
                return
            user = db.authenticate_user(username, password)
            if user:
                self.current_user = user
                win.destroy()
                self._build_main_ui()
            else:
                messagebox.showerror("Login Failed", "Invalid credentials")

        def do_register():
            username = user_entry.get().strip()
            password = pass_entry.get().strip()
            if not username or not password:
                messagebox.showwarning("Missing", "Enter username and password")
                return
            uid = db.create_user(username, password)
            if uid:
                messagebox.showinfo("Registered", "Account created — you can now log in")
            else:
                messagebox.showerror("Error", "Username already exists")

        btn_frame = tk.Frame(win)
        btn_frame.pack(pady=12)
        tk.Button(btn_frame, text="Login", command=do_login).grid(row=0, column=0, padx=6)
        tk.Button(btn_frame, text="Register", command=do_register).grid(row=0, column=1, padx=6)

    def _build_main_ui(self):
        # Left: controls
        left = tk.Frame(self.root, width=320, bg="#f0f0f0")
        left.pack(side=tk.LEFT, fill=tk.Y)

        header = tk.Frame(left, bg="#f0f0f0")
        header.pack(fill=tk.X)
        tk.Label(header, text=f"Logged in: {self.current_user['username']}", bg="#f0f0f0", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, pady=(8, 2), padx=(6,0))
        tk.Button(header, text="Settings", command=self._open_settings).pack(side=tk.RIGHT, padx=6, pady=(8,2))
        tk.Button(header, text="Logout", command=self._logout).pack(side=tk.RIGHT, padx=6, pady=(8,2))

        tk.Label(left, text="Quick Mood", font=("Helvetica", 14, "bold"), bg="#f0f0f0").pack(pady=(12,6))
        self.mood_var = tk.IntVar(value=5)
        tk.Scale(left, from_=1, to=10, orient=tk.HORIZONTAL, variable=self.mood_var).pack(padx=10)
        tk.Button(left, text="Log Mood", command=self.log_mood).pack(padx=10, pady=(6,12))

        tk.Label(left, text="Journal", font=("Helvetica", 14, "bold"), bg="#f0f0f0").pack(pady=(6,6))
        self.journal_text = scrolledtext.ScrolledText(left, width=36, height=12)
        self.journal_text.pack(padx=10)
        tk.Button(left, text="Save Journal", command=self.save_journal).pack(padx=10, pady=(6,12))
        tk.Button(left, text="Smart Journal", command=self._open_smart_journal).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Breathing Exercise", command=self.breathing_exercise).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Guided Breathing", command=self._open_guided_breathing).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Export CSV", command=self.export_csv).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Add Goal", command=self._add_goal_dialog).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Analytics", command=self._show_analytics).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Snapshot", command=self._save_snapshot).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Mood Chart", command=self._show_mood_chart).pack(padx=10, pady=(6,6))
        tk.Button(left, text="Sleep Center", command=self._open_sleep_center).pack(padx=10, pady=(6,6))

        # Stickers area
        tk.Label(left, text="Stickers", font=("Helvetica", 12, "bold"), bg="#f0f0f0").pack(pady=(8,2))
        sticker_frame = tk.Frame(left, bg="#f0f0f0")
        sticker_frame.pack(padx=8)
        for i, s in enumerate(STICKERS):
            b = tk.Button(sticker_frame, text=s, width=3, command=lambda s=s: self.insert_sticker(s))
            b.grid(row=i//4, column=i%4, padx=4, pady=4)

        # Quote controls
        tk.Label(left, text="Motivation", font=("Helvetica", 12, "bold"), bg="#f0f0f0").pack(pady=(8,2))
        quote_ctrl = tk.Frame(left, bg="#f0f0f0")
        quote_ctrl.pack(padx=8)
        self.insert_quote_var = tk.BooleanVar(value=False)
        tk.Checkbutton(quote_ctrl, text="Insert into journal", variable=self.insert_quote_var, bg="#f0f0f0").pack(side=tk.LEFT)
        tk.Button(quote_ctrl, text="Get Quote", command=self.get_quote).pack(side=tk.RIGHT, padx=(6,0))

        # Right: dashboard + feed
        right = tk.Frame(self.root, bg="white")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Dashboard area
        dash = tk.Frame(right, bg="white")
        dash.pack(fill=tk.X, padx=12, pady=8)

        # Greeting
        self.greet_var = tk.StringVar(value=self._daily_greeting())
        tk.Label(dash, textvariable=self.greet_var, font=("Helvetica", 18, "bold"), bg="white").pack(anchor=tk.W)

        # Summary row: current mood, streak, affirmation
        summary = tk.Frame(dash, bg="white")
        summary.pack(fill=tk.X, pady=(6,4))
        self.curr_mood_var = tk.StringVar(value=f"Mood: {self._get_latest_mood()}")
        tk.Label(summary, textvariable=self.curr_mood_var, bg="white", font=("Helvetica", 12)).pack(side=tk.LEFT)
        self.streak_var = tk.StringVar(value=f"Streak: {self._compute_streak()} days")
        tk.Label(summary, textvariable=self.streak_var, bg="white", font=("Helvetica", 12)).pack(side=tk.LEFT, padx=12)
        self.affirm_var = tk.StringVar(value=self._today_affirmation())
        tk.Label(dash, textvariable=self.affirm_var, bg="white", font=("Helvetica", 10, "italic"), fg="#2a7f62").pack(anchor=tk.W)

        # Quick actions
        actions = tk.Frame(dash, bg="white")
        actions.pack(fill=tk.X, pady=(8,4))
        tk.Button(actions, text="Quick Journal", command=self._quick_journal).pack(side=tk.LEFT, padx=(0,8))
        tk.Button(actions, text="Meditate", command=self._quick_meditate).pack(side=tk.LEFT, padx=(0,8))
        tk.Button(actions, text="Mood Check-In", command=self._open_mood_checkin).pack(side=tk.LEFT)
        tk.Button(actions, text="AI Check-In", command=self._open_ai_mood_checkin).pack(side=tk.LEFT, padx=(8,0))
        tk.Button(actions, text="Track Details", command=self._open_mood_tracker).pack(side=tk.LEFT, padx=(8,0))
        tk.Button(actions, text="Daily Meme", command=self._show_daily_meme).pack(side=tk.LEFT, padx=(8,0))
        tk.Button(actions, text="Browse Memes", command=self._open_meme_browser).pack(side=tk.LEFT, padx=(8,0))
        tk.Button(actions, text="Meme Favorites", command=self._open_meme_favorites).pack(side=tk.LEFT, padx=(8,0))
        tk.Button(actions, text="Talk to Rex", command=self._open_rex_chat).pack(side=tk.LEFT, padx=(8,0))

        # Recent activity feed below
        tk.Label(right, text="Recent Activity", font=("Helvetica", 16, "bold"), bg="white").pack(pady=6)
        self.feed = scrolledtext.ScrolledText(right, state=tk.DISABLED)
        self.feed.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        self.refresh_feed()

    def _logout(self):
        self.current_user = None
        # destroy all widgets and show login again
        for w in self.root.winfo_children():
            w.destroy()
        self._show_login()

    def log_mood(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        mood = int(self.mood_var.get())
        db.insert_entry('mood', mood=mood, text=None, user_id=self.current_user['id'])
        messagebox.showinfo("Logged", f"Mood logged: {mood}")
        self.refresh_feed()

    def save_journal(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        text = self.journal_text.get('1.0', tk.END).strip()
        if not text:
            messagebox.showwarning("Empty", "Journal entry is empty")
            return
        db.insert_entry('journal', mood=None, text=text, user_id=self.current_user['id'])
        self.journal_text.delete('1.0', tk.END)
        messagebox.showinfo("Saved", "Journal saved")
        self.refresh_feed()

    def insert_sticker(self, sticker):
        # Insert sticker into journal at cursor, or append to feed if journal not present
        try:
            self.journal_text.insert(tk.INSERT, sticker)
            self.journal_text.focus_set()
        except Exception:
            # fallback: add to feed
            if self.current_user:
                db.insert_entry('sticker', mood=None, text=sticker, user_id=self.current_user['id'])
                self.refresh_feed()

    def _open_settings(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        win = tk.Toplevel(self.root)
        win.title("Settings")
        win.geometry("360x160")
        ai_var = tk.BooleanVar(value=(db.get_user_setting(self.current_user['id'], 'ai_analysis', 'false') == 'true'))
        rex_var = tk.BooleanVar(value=(db.get_user_setting(self.current_user['id'], 'rex_opt_in', 'false') == 'true'))

        def save():
            db.set_user_setting(self.current_user['id'], 'ai_analysis', 'true' if ai_var.get() else 'false')
            db.set_user_setting(self.current_user['id'], 'rex_opt_in', 'true' if rex_var.get() else 'false')
            messagebox.showinfo("Saved", "Settings saved")
            win.destroy()

        tk.Checkbutton(win, text="Allow AI analysis of my journal entries (opt-in)", variable=ai_var, wraplength=320, justify=tk.LEFT).pack(padx=12, pady=(12,6))
        tk.Checkbutton(win, text="Enable Rex external AI (requires OPENAI_API_KEY environment variable)", variable=rex_var, wraplength=320, justify=tk.LEFT).pack(padx=12, pady=(0,6))
        tk.Button(win, text="Save", command=save).pack(pady=(6,12))

    def get_quote(self):
        q, author = random.choice(QUOTES)
        wrapped = textwrap.fill(q, width=60)
        msg = f"\"{wrapped}\"\n\n— {author}"
        # show quote
        messagebox.showinfo("Motivational Quote", msg)
        # log quote to DB
        if self.current_user:
            db.insert_entry('quote', mood=None, text=f"{q} — {author}", user_id=self.current_user['id'])
            self.refresh_feed()
        # optionally insert into journal
        if self.insert_quote_var.get():
            try:
                self.journal_text.insert(tk.END, f"\n{q} — {author}\n")
            except Exception:
                pass

    def _open_ai_mood_checkin(self):
        win = tk.Toplevel(self.root)
        win.title("AI Mood Check-In")
        win.geometry("500x320")
        tk.Label(win, text="Tell me how you are feeling in your own words:").pack(pady=(8,4))
        txt = scrolledtext.ScrolledText(win, width=60, height=8)
        txt.pack(padx=8)

        resp_box = scrolledtext.ScrolledText(win, width=60, height=6, state=tk.DISABLED)
        resp_box.pack(padx=8, pady=(6,8))

        def run_checkin():
            text = txt.get('1.0', tk.END).strip()
            if not text:
                messagebox.showwarning('Empty', 'Please enter how you are feeling')
                return
            # generate a simple rule-based response
            response = self._process_ai_mood_text(text)
            # show response
            resp_box.config(state=tk.NORMAL)
            resp_box.delete('1.0', tk.END)
            resp_box.insert(tk.END, response + '\n')
            resp_box.config(state=tk.DISABLED)
            # log checkin
            if self.current_user:
                db.insert_entry('ai_checkin', mood=None, text=f"user: {text} | ai: {response}", user_id=self.current_user['id'])
                self.refresh_feed()

        def start_breath(method='4-7-8'):
            self._start_breathing(method)

        btns = tk.Frame(win)
        btns.pack()
        tk.Button(btns, text='Submit', command=run_checkin).grid(row=0, column=0, padx=6)
        tk.Button(btns, text='Start 4-7-8', command=lambda: start_breath('4-7-8')).grid(row=0, column=1, padx=6)
        tk.Button(btns, text='Start Box', command=lambda: start_breath('box')).grid(row=0, column=2, padx=6)
        tk.Button(btns, text='Journaling Prompt', command=lambda: self._show_journaling_prompt(txt)).grid(row=0, column=3, padx=6)

    def _process_ai_mood_text(self, text: str) -> str:
        # very small rule-based 'AI' for prototype
        low = ['sad', 'down', 'depressed', 'unhappy', 'lonely']
        anxious = ['nervous', 'anxious', 'worried', 'stressed']
        happy = ['happy', 'good', 'great', 'relieved', 'excited']
        anger = ['angry', 'mad', 'frustrated']

        tokens = text.lower()
        feeling = None
        if any(w in tokens for w in low):
            feeling = 'sad or down'
        elif any(w in tokens for w in anxious):
            feeling = 'anxious or worried'
        elif any(w in tokens for w in happy):
            feeling = 'positive or uplifted'
        elif any(w in tokens for w in anger):
            feeling = 'angry or frustrated'
        else:
            feeling = 'mixed or unsure'

        # extract short reason after 'about' or 'because'
        reason = None
        if ' about ' in tokens:
            reason = text.split(' about ', 1)[1].split('.')[0]
        elif ' because ' in tokens:
            reason = text.split(' because ', 1)[1].split('.')[0]

        parts = []
        parts.append(f"I hear you — it sounds like you're feeling {feeling}.")
        if reason:
            parts.append(f"You mentioned: '{reason.strip()}' — that's understandable.")

        # suggest breathing
        parts.append("A short breathing exercise might help — try 4-7-8 or box breathing. I can start one for you.")

        # journaling prompt
        if feeling == 'anxious or worried':
            prompt = "What's one small thing you can do right now to reduce the worry?"
        elif feeling == 'sad or down':
            prompt = "Name one thing you can be kind to yourself about today."
        elif feeling == 'angry or frustrated':
            prompt = "What's another way to look at this situation that might feel less provoking?"
        else:
            prompt = "What would make this moment a little easier for you?"
        parts.append(f"Journaling prompt: {prompt}")

        # recommend activity
        activities = ['Take a 5-minute walk', 'Call or text a friend', 'Try a short breathing exercise', 'Make a glass of water']
        parts.append(f"You might try: {random.choice(activities)}")

        return '\n\n'.join(parts)

    def _show_journaling_prompt(self, txt_widget):
        # insert a short journaling prompt at the end
        prompt = "Write for 5 minutes about what you're feeling and one small action you can take."
        try:
            txt_widget.insert(tk.END, f"\nJournaling prompt: {prompt}\n")
            txt_widget.focus_set()
        except Exception:
            pass

    # Guided Breathing UI + animation
    def _open_guided_breathing(self):
        win = tk.Toplevel(self.root)
        win.title("Guided Breathing")
        win.geometry("420x520")
        win.transient(self.root)

        top = tk.Frame(win)
        top.pack(fill=tk.X, pady=8)
        tk.Label(top, text="Choose technique:").pack(side=tk.LEFT, padx=8)
        method_var = tk.StringVar(value='4-7-8')
        tk.OptionMenu(top, method_var, '4-7-8', 'box', 'calm').pack(side=tk.LEFT)

        tk.Label(top, text="Cycles:").pack(side=tk.LEFT, padx=(12,4))
        cycles_var = tk.IntVar(value=4)
        tk.Spinbox(top, from_=1, to=20, width=4, textvariable=cycles_var).pack(side=tk.LEFT)

        canvas = tk.Canvas(win, width=360, height=360, bg='white')
        canvas.pack(padx=20, pady=8)
        center = (180, 180)
        r_min = 30
        r_max = 140
        oval = canvas.create_oval(center[0]-r_min, center[1]-r_min, center[0]+r_min, center[1]+r_min, fill='#7fbfff', outline='')

        status = tk.Label(win, text='Ready', font=("Helvetica", 10))
        status.pack(pady=(6,4))

        ctrl = tk.Frame(win)
        ctrl.pack()
        start_btn = tk.Button(ctrl, text='Start')
        stop_btn = tk.Button(ctrl, text='Stop', state=tk.DISABLED)
        start_btn.grid(row=0, column=0, padx=8)
        stop_btn.grid(row=0, column=1, padx=8)

        # internal state
        anim_state = {
            'running': False,
            'after_id': None,
            'phase_index': 0,
            'frame_index': 0,
            'sequence': [],
            'cycles_left': 0,
        }

        def make_sequence(method, cycles):
            if method == '4-7-8':
                phase = [(4, 'Inhale'), (7, 'Hold'), (8, 'Exhale')]
            elif method == 'box':
                phase = [(4, 'Inhale'), (4, 'Hold'), (4, 'Exhale'), (4, 'Hold')]
            else:
                phase = [(4, 'Inhale'), (6, 'Exhale')]
            seq = []
            for _ in range(cycles):
                for p in phase:
                    seq.append(p)
            return seq

        def animate_step():
            if not anim_state['running']:
                return
            if anim_state['phase_index'] >= len(anim_state['sequence']):
                # finished
                anim_state['running'] = False
                start_btn.config(state=tk.NORMAL)
                stop_btn.config(state=tk.DISABLED)
                status.config(text='Finished')
                # log session
                if self.current_user:
                    db.insert_entry('breathing', mood=None, text=f"finished {method_var.get()} cycles", user_id=self.current_user['id'])
                return

            duration, label = anim_state['sequence'][anim_state['phase_index']]
            frames = max(1, int(duration * 30))
            fi = anim_state['frame_index']
            # determine target radius for this phase (inhale->expand, exhale->contract)
            if 'Inhale' in label:
                start_r = r_min
                end_r = r_max
            elif 'Exhale' in label:
                start_r = r_max
                end_r = r_min
            else:
                # hold - keep previous radius
                # use nearest of mid
                start_r = r_min
                end_r = r_min
            # linear interpolation
            t = fi / frames
            r = int(start_r + (end_r - start_r) * t)
            canvas.coords(oval, center[0]-r, center[1]-r, center[0]+r, center[1]+r)
            status.config(text=f"{label} ({anim_state['phase_index']+1}/{len(anim_state['sequence'])})")
            anim_state['frame_index'] += 1
            if anim_state['frame_index'] >= frames:
                anim_state['frame_index'] = 0
                anim_state['phase_index'] += 1
            anim_state['after_id'] = win.after(int(1000/30), animate_step)

        def start():
            if anim_state['running']:
                return
            anim_state['sequence'] = make_sequence(method_var.get(), int(cycles_var.get()))
            anim_state['phase_index'] = 0
            anim_state['frame_index'] = 0
            anim_state['running'] = True
            start_btn.config(state=tk.DISABLED)
            stop_btn.config(state=tk.NORMAL)
            status.config(text='Starting...')
            animate_step()

        def stop():
            anim_state['running'] = False
            if anim_state['after_id']:
                try:
                    win.after_cancel(anim_state['after_id'])
                except Exception:
                    pass
            start_btn.config(state=tk.NORMAL)
            stop_btn.config(state=tk.DISABLED)
            status.config(text='Stopped')

        start_btn.config(command=start)
        stop_btn.config(command=stop)

    def _open_sleep_center(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        win = tk.Toplevel(self.root)
        win.title("Sleep Center")
        win.geometry("560x520")

        top = tk.Frame(win)
        top.pack(fill=tk.X, pady=8)
        tk.Label(top, text="Record Sleep").pack(side=tk.LEFT, padx=8)

        form = tk.Frame(win)
        form.pack(padx=12, pady=8, anchor=tk.N)

        tk.Label(form, text="Bedtime (HH:MM)").grid(row=0, column=0, sticky=tk.W)
        bed_entry = tk.Entry(form, width=8)
        bed_entry.insert(0, (datetime.now() - timedelta(hours=7)).strftime('%H:%M'))
        bed_entry.grid(row=0, column=1, padx=6, pady=4)

        tk.Label(form, text="Wake time (HH:MM)").grid(row=1, column=0, sticky=tk.W)
        wake_entry = tk.Entry(form, width=8)
        wake_entry.insert(0, datetime.now().strftime('%H:%M'))
        wake_entry.grid(row=1, column=1, padx=6, pady=4)

        tk.Label(form, text="Sleep quality (1-10)").grid(row=2, column=0, sticky=tk.W)
        sleep_quality = tk.IntVar(value=6)
        tk.Scale(form, from_=1, to=10, orient=tk.HORIZONTAL, variable=sleep_quality).grid(row=2, column=1, padx=6, pady=4)

        def parse_time(s):
            try:
                return datetime.strptime(s.strip(), '%H:%M')
            except Exception:
                return None

        history_box = scrolledtext.ScrolledText(win, width=64, height=14)
        history_box.pack(padx=12, pady=8)

        def refresh_history():
            history_box.config(state=tk.NORMAL)
            history_box.delete('1.0', tk.END)
            rows = db.fetch_entries(limit=200, user_id=self.current_user['id'])
            for r in rows:
                _id, ts, typ, mood, anxiety, stress, energy, sq, text = r
                if typ == 'sleep':
                    history_box.insert(tk.END, f"[{ts}] Quality: {sq or 'N/A'} — {text}\n")
            history_box.config(state=tk.DISABLED)

        def save_sleep():
            bed = bed_entry.get().strip()
            wake = wake_entry.get().strip()
            b = parse_time(bed)
            w = parse_time(wake)
            dur = None
            if b and w:
                # compute approximate duration
                t0 = datetime.combine(date.today(), b.time())
                t1 = datetime.combine(date.today(), w.time())
                if t1 <= t0:
                    t1 += timedelta(days=1)
                dur_delta = t1 - t0
                dur = f"{int(dur_delta.total_seconds()//3600)}h{int((dur_delta.total_seconds()%3600)//60)}m"
            txt = f"bed:{bed}, wake:{wake}, dur:{dur}"
            db.insert_entry('sleep', sleep_quality=int(sleep_quality.get()), text=txt, user_id=self.current_user['id'])
            messagebox.showinfo('Saved', 'Sleep record saved')
            refresh_history()

        tk.Button(btn_frame, text='Show Analytics', command=lambda: self._show_sleep_analytics(self.current_user['id'])).grid(row=0, column=1, padx=8, pady=6)

        btn_frame = tk.Frame(win)
        btn_frame.pack()
        tk.Button(btn_frame, text='Save Sleep Record', command=save_sleep).grid(row=0, column=0, padx=8, pady=6)

        # White noise player (basic)
        wn_frame = tk.Frame(win)
        wn_frame.pack(pady=6)
        wn_playing = {'thread': None, 'stop': False}

        def _noise_thread():
            # simple continuous tone using winsound.Beep if available
            try:
                while not wn_playing['stop']:
                    if winsound:
                        # low frequency beep for calm tone (not real white noise)
                        winsound.Beep(440, 800)
                    else:
                        time.sleep(0.8)
            except Exception:
                pass

        def toggle_noise():
            if wn_playing['thread'] and wn_playing['thread'].is_alive():
                wn_playing['stop'] = True
                wn_playing['thread'].join(timeout=1)
                wn_playing['thread'] = None
                noise_btn.config(text='Play White Noise')
            else:
                wn_playing['stop'] = False
                t = threading.Thread(target=_noise_thread, daemon=True)
                wn_playing['thread'] = t
                t.start()
                noise_btn.config(text='Stop White Noise')

        noise_btn = tk.Button(wn_frame, text='Play White Noise', command=toggle_noise)
        noise_btn.pack()

        refresh_history()

    def _compute_sleep_stats(self, user_id: int, lookback_days=30):
        rows = db.fetch_entries(limit=1000, user_id=user_id)
        sleep_rows = []
        for r in rows:
            _id, ts, typ, mood, anxiety, stress, energy, sq, text = r
            if typ != 'sleep':
                continue
            sleep_rows.append((ts, sq, text))
        if not sleep_rows:
            return None
        # parse durations and collect qualities
        total_minutes = 0
        durations = []
        qualities = []
        for ts, sq, text in reversed(sleep_rows):
            qualities.append(sq or 0)
            dur = None
            if text:
                # expect 'dur:10h30m' or similar
                parts = text.split('dur:')
                if len(parts) > 1:
                    d = parts[1].split()[0]
                    # parse e.g. 7h30m
                    try:
                        h = 0
                        m = 0
                        if 'h' in d:
                            hp = d.split('h')[0]
                            h = int(hp)
                            rest = d.split('h')[1]
                            if rest.endswith('m'):
                                m = int(rest[:-1]) if rest[:-1] else 0
                        elif d.endswith('m'):
                            m = int(d[:-1])
                        dur = h * 60 + m
                    except Exception:
                        dur = None
            if dur is not None:
                durations.append(dur)
                total_minutes += dur
        avg_minutes = int(total_minutes / len(durations)) if durations else None
        avg_quality = sum(qualities) / len(qualities) if qualities else None
        # bedtime consistency: use durations stddev
        import math
        stddev = None
        if durations and len(durations) > 1:
            mean = sum(durations) / len(durations)
            var = sum((x - mean) ** 2 for x in durations) / (len(durations) - 1)
            stddev = math.sqrt(var)

        return {
            'count': len(sleep_rows),
            'avg_minutes': avg_minutes,
            'avg_quality': avg_quality,
            'durations': durations,
            'stddev_minutes': stddev,
        }

    def _show_sleep_analytics(self, user_id: int):
        stats = self._compute_sleep_stats(user_id)
        win = tk.Toplevel(self.root)
        win.title('Sleep Analytics')
        win.geometry('560x420')
        if not stats:
            tk.Label(win, text='No sleep records to analyze.').pack(padx=12, pady=12)
            return
        txt = f"Entries: {stats['count']}\nAverage sleep: {stats['avg_minutes']//60}h{stats['avg_minutes']%60}m\nAverage quality: {stats['avg_quality']:.1f}\nConsistency (std dev): {int(stats['stddev_minutes']) if stats['stddev_minutes'] else 0} min"
        tk.Label(win, text=txt, justify=tk.LEFT).pack(anchor=tk.W, padx=12, pady=12)

        # plot durations if matplotlib available
        if plt and stats['durations']:
            fig_w = 5
            fig_h = 2
            fig = plt.Figure(figsize=(fig_w, fig_h))
            ax = fig.add_subplot(111)
            ax.plot([d/60.0 for d in stats['durations']], marker='o')
            ax.set_title('Sleep duration (hours)')
            ax.set_ylabel('Hours')
            ax.set_xlabel('Recent nights')
            try:
                from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
                canvas = FigureCanvasTkAgg(fig, master=win)
                canvas.draw()
                canvas.get_tk_widget().pack(padx=12, pady=6)
            except Exception:
                pass

    def _show_daily_meme(self):
        # Show a richer meme browser with categories and random selection
        m = memes_mod.get_daily_meme()
        text = m.get('text') if isinstance(m, dict) else str(m)
        try:
            messagebox.showinfo('Daily Meme', text)
        except Exception:
            pass
        if hasattr(self, 'feed') and self.feed:
            try:
                self.feed.config(state=tk.NORMAL)
                self.feed.insert(tk.END, f"[Meme {date.today().isoformat()}] {text}\n")
                self.feed.config(state=tk.DISABLED)
            except Exception:
                pass
        return m

    def _open_meme_browser(self):
        if not self.current_user:
            messagebox.showwarning('Not logged in', 'Please login first')
            return
        memes_mod.ensure_images()
        win = tk.Toplevel(self.root)
        win.title('Meme Browser')
        win.geometry('720x480')

        left = tk.Frame(win, width=240)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)
        mid = tk.Frame(win)
        mid.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        right = tk.Frame(win, width=220)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=8)

        # tag filter
        tk.Label(left, text='Tags').pack(anchor=tk.W)
        tag_list = tk.Listbox(left, height=8, exportselection=False)
        tags = memes_mod.list_tags()
        tag_list.insert(tk.END, 'all')
        for t in tags:
            tag_list.insert(tk.END, t)
        tag_list.pack(fill=tk.X)

        # meme list (combined builtins + user uploads)
        meme_list = tk.Listbox(left, height=12)
        meme_list.pack(fill=tk.BOTH, expand=True, pady=(8,0))
        # mapping from list index to (kind, id, data)
        list_items = []

        def load_memes(tag=None):
            meme_list.delete(0, tk.END)
            list_items.clear()
            # builtins
            for m in memes_mod.MEME_BANK:
                if tag is None or tag in m.get('tags', []):
                    idx = meme_list.size()
                    meme_list.insert(tk.END, f"B:{m['id']}: {m['text'][:40]}...")
                    list_items.append(('builtin', m['id'], m))
            # user memes
            user_ms = db.fetch_user_memes(self.current_user['id'])
            for um in user_ms:
                uid, u_user_id, u_text, u_image, u_tags, u_created = um
                # um returned as (id, user_id, text, image_path, tags, created_at)
                if tag is None or (u_tags and tag in (u_tags or '')):
                    idx = meme_list.size()
                    meme_list.insert(tk.END, f"U:{um[0]}: {u_text[:40]}...")
                    list_items.append(('user', um[0], {'id': um[0], 'text': u_text, 'image_path': u_image, 'tags': u_tags}))

        # initial load
        load_memes()

        # meme display area
        text_box = scrolledtext.ScrolledText(mid, wrap=tk.WORD, state=tk.DISABLED)
        text_box.pack(fill=tk.BOTH, expand=True)

        # image panel
        img_label = tk.Label(right, text='Image')
        img_label.pack()
        img_canvas = tk.Label(right)
        img_canvas.pack(pady=8)

        def show_selected(index=None):
            try:
                sel = meme_list.curselection()
                if not sel and index is None:
                    return
                idx = sel[0] if sel else index
                kind, mid, data = list_items[idx]
                text_box.config(state=tk.NORMAL)
                text_box.delete('1.0', tk.END)
                if kind == 'builtin':
                    text_box.insert(tk.END, data.get('text'))
                    img_path = memes_mod.get_meme_image_path(data)
                else:
                    text_box.insert(tk.END, data.get('text'))
                    img_path = data.get('image_path')
                text_box.config(state=tk.DISABLED)
                # image
                if img_path and ImageGrab is not None and os.path.exists(img_path):
                    try:
                        from PIL import Image, ImageTk
                        im = Image.open(img_path)
                        im.thumbnail((180, 180))
                        tkimg = ImageTk.PhotoImage(im)
                        img_canvas.image = tkimg
                        img_canvas.config(image=tkimg)
                    except Exception:
                        img_canvas.config(image='', text='(no image)')
                else:
                    img_canvas.config(image='', text='(no image)')
            except Exception:
                pass

        def filter_by_tag(evt=None):
            tsel = tag_list.curselection()
            tag = None
            if tsel:
                t = tag_list.get(tsel[0])
                if t != 'all':
                    tag = t
            load_memes(tag)

        def favorite_selected():
            sel = meme_list.curselection()
            if not sel:
                return
            idx = sel[0]
            kind, mid, data = list_items[idx]
            db.add_meme_favorite(self.current_user['id'], mid, meme_kind=('user' if kind == 'user' else 'builtin'))
            messagebox.showinfo('Saved', 'Added to favorites')

        def view_favorites():
            favs = db.fetch_meme_favorites(self.current_user['id'])
            meme_list.delete(0, tk.END)
            list_items.clear()
            for mid, kind, ts in favs:
                if kind == 'builtin':
                    mm = memes_mod.get_meme_by_id(mid)
                    if mm:
                        meme_list.insert(tk.END, f"B:{mm['id']}: {mm['text'][:40]}...")
                        list_items.append(('builtin', mm['id'], mm))
                else:
                    um = db.fetch_user_meme_by_id(mid)
                    if um:
                        uid, u_user_id, u_text, u_image, u_tags, u_created = um
                        meme_list.insert(tk.END, f"U:{um[0]}: {u_text[:40]}...")
                        list_items.append(('user', um[0], {'id': um[0], 'text': u_text, 'image_path': u_image, 'tags': u_tags}))

        def random_pick():
            selm = memes_mod.get_random_meme()
            # select index
            # find in list_items
            for i, item in enumerate(list_items):
                if item[1] == selm['id'] and item[0] == 'builtin':
                    meme_list.selection_clear(0, tk.END)
                    meme_list.selection_set(i)
                    meme_list.see(i)
                    show_selected(i)
                    break

        meme_list.bind('<<ListboxSelect>>', lambda e: show_selected())
        tag_list.bind('<<ListboxSelect>>', filter_by_tag)

        btn_frame = tk.Frame(right)
        btn_frame.pack(pady=6)
        tk.Button(btn_frame, text='Favorite', command=favorite_selected).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text='View Favorites', command=view_favorites).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text='Random', command=random_pick).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text='Upload', command=lambda: upload_meme()).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text='Close', command=win.destroy).pack(side=tk.LEFT, padx=6)

        # Edit tags / remove meme helpers
        def edit_tags():
            sel = meme_list.curselection()
            if not sel:
                return
            idx = sel[0]
            kind, mid, data = list_items[idx]
            if kind != 'user':
                messagebox.showwarning('Edit', 'Only uploaded memes can be edited')
                return
            from tkinter import simpledialog
            current = data.get('tags') or ''
            new = simpledialog.askstring('Edit tags', 'Comma-separated tags', initialvalue=current)
            if new is None:
                return
            db.update_user_meme(mid, tags=new)
            messagebox.showinfo('Saved', 'Tags updated')
            load_memes()

        def remove_user():
            sel = meme_list.curselection()
            if not sel:
                return
            idx = sel[0]
            kind, mid, data = list_items[idx]
            if kind != 'user':
                messagebox.showwarning('Remove', 'Only uploaded memes can be removed')
                return
            if not messagebox.askyesno('Confirm', 'Delete this uploaded meme?'):
                return
            db.delete_user_meme(mid, self.current_user['id'])
            messagebox.showinfo('Deleted', 'Meme removed')
            load_memes()

        tk.Button(btn_frame, text='Edit Tags', command=edit_tags).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text='Delete Upload', command=remove_user).pack(side=tk.LEFT, padx=6)

        # upload / edit helpers
        def upload_meme():
            from tkinter import simpledialog
            path = filedialog.askopenfilename(title='Select image', filetypes=[('Image files','*.png;*.jpg;*.jpeg;*.gif;*.bmp')])
            if not path:
                return
            text = simpledialog.askstring('Meme text', 'Enter meme text (one-liner)')
            if not text:
                return
            tags = simpledialog.askstring('Tags', 'Comma-separated tags (optional)')
            # copy image into assets and register user meme
            memes_mod.ensure_images()
            dest_dir = os.path.join(os.path.dirname(__file__), 'assets', 'memes')
            os.makedirs(dest_dir, exist_ok=True)
            # create db record to get id
            umid = db.add_user_meme(self.current_user['id'], text, None, tags)
            if not umid:
                messagebox.showerror('Error', 'Could not save meme')
                return
            ext = os.path.splitext(path)[1]
            dest = os.path.join(dest_dir, f'user_meme_{umid}{ext}')
            try:
                import shutil
                shutil.copy(path, dest)
                # update record with image_path
                db.update_user_meme(umid, image_path=dest)
                messagebox.showinfo('Saved', 'Meme uploaded')
                load_memes()
            except Exception:
                messagebox.showerror('Error', 'Failed to copy image')

    def _open_meme_favorites(self):
        if not self.current_user:
            messagebox.showwarning('Not logged in', 'Please login first')
            return
        win = tk.Toplevel(self.root)
        win.title('Meme Favorites')
        win.geometry('640x420')

        left = tk.Frame(win, width=320)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        right = tk.Frame(win, width=320)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=8)

        fav_list = tk.Listbox(left)
        fav_list.pack(fill=tk.BOTH, expand=True)

        def load_favs():
            fav_list.delete(0, tk.END)
            rows = db.fetch_meme_favorites(self.current_user['id'])
            for mid, kind, ts in rows:
                if kind == 'builtin':
                    m = memes_mod.get_meme_by_id(mid)
                    if m:
                        fav_list.insert(tk.END, f"B:{m['id']}: {m['text'][:60]}...")
                else:
                    um = db.fetch_user_meme_by_id(mid)
                    if um:
                        fav_list.insert(tk.END, f"U:{um[0]}: {um[2][:60]}...")

        def export_csv():
            path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')])
            if not path:
                return
            rows = db.fetch_meme_favorites(self.current_user['id'])
            import csv
            with open(path, 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                w.writerow(['meme_id','kind','text','tags','image_path','favorited_at'])
                for mid, kind, ts in rows:
                    if kind == 'builtin':
                        m = memes_mod.get_meme_by_id(mid)
                        text = m.get('text') if m else ''
                        tags = ','.join(m.get('tags', [])) if m else ''
                        img = ''
                    else:
                        um = db.fetch_user_meme_by_id(mid)
                        text = um[2] if um else ''
                        tags = um[4] if um else ''
                        img = um[3] if um else ''
                    w.writerow([mid, kind, text, tags, img, ts])
            messagebox.showinfo('Exported', f'Favorites exported to {path}')

        tk.Button(right, text='Export CSV', command=export_csv).pack(pady=6)
        tk.Button(right, text='Close', command=win.destroy).pack(pady=6)
        load_favs()


    def _open_rex_chat(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login to chat with Rex")
            return
        win = tk.Toplevel(self.root)
        win.title("Rex — your AI buddy")
        win.geometry("520x420")
        top_row = tk.Frame(win)
        top_row.pack(fill=tk.X, padx=8, pady=(6,0))

        # small avatar canvas
        avatar_canvas = tk.Canvas(top_row, width=80, height=80, bg='white', highlightthickness=0)
        avatar_canvas.pack(side=tk.LEFT, padx=(0,8))
        avatar_text = avatar_canvas.create_text(40, 40, text='🐰', font=("Helvetica", 32))

        chat = scrolledtext.ScrolledText(win, width=64, height=16, state=tk.NORMAL)
        chat.pack(padx=8, pady=8)
        chat.insert(tk.END, "Rex: Hi! I'm Rex the rabbit — here to help.\n")
        chat.config(state=tk.DISABLED)

        entry = tk.Entry(win, width=52)
        entry.pack(side=tk.LEFT, padx=(8,4), pady=(0,8))

        rex = ai_buddy.get_rex()

        def push_message(speaker, text):
            chat.config(state=tk.NORMAL)
            chat.insert(tk.END, f"{speaker}: {text}\n")
            chat.see(tk.END)
            chat.config(state=tk.DISABLED)

        # simple avatar bobbing animation
        anim_state = {'dir': 1, 'y': 40, 'after_id': None}

        def avatar_step():
            try:
                anim_state['y'] += anim_state['dir'] * 2
                if anim_state['y'] > 46:
                    anim_state['dir'] = -1
                elif anim_state['y'] < 34:
                    anim_state['dir'] = 1
                avatar_canvas.coords(avatar_text, 40, anim_state['y'])
                anim_state['after_id'] = avatar_canvas.after(300, avatar_step)
            except Exception:
                pass

        avatar_step()

        def stop_avatar():
            try:
                if anim_state.get('after_id'):
                    avatar_canvas.after_cancel(anim_state['after_id'])
            except Exception:
                pass
        win.protocol('WM_DELETE_WINDOW', lambda: (stop_avatar(), win.destroy()))

        def handle_action(resp):
            act = resp.get('action')
            if act == 'breathing':
                push_message('Rex', 'Starting breathing exercise...')
                self._open_guided_breathing()
            elif act == 'meme':
                push_message('Rex', 'Here is a meme for today:')
                m = memes_mod.get_random_meme()
                push_message('Rex', m.get('text'))
            elif act == 'sleep_summary':
                push_message('Rex', 'Opening sleep analytics...')
                self._show_sleep_analytics(self.current_user['id'])
            elif act == 'open_journal':
                push_message('Rex', 'Opening Smart Journal...')
                self._open_smart_journal()

        def send():
            text = entry.get().strip()
            if not text:
                return
            push_message('You', text)
            entry.delete(0, tk.END)
            resp = rex.respond(text, user_id=self.current_user['id'])
            reply = resp.get('reply') if isinstance(resp, dict) else str(resp)
            push_message('Rex', reply)
            # handle optional action
            if isinstance(resp, dict) and resp.get('action'):
                handle_action(resp)

        send_btn = tk.Button(win, text='Send', command=send)
        send_btn.pack(side=tk.LEFT, padx=(4,8), pady=(0,8))

        # quick action buttons
        qa = tk.Frame(win)
        qa.pack(pady=(4,8))
        tk.Button(qa, text='Breathe (4-7-8)', command=lambda: send_pre('breathe')).pack(side=tk.LEFT, padx=6)
        tk.Button(qa, text='Daily Meme', command=lambda: send_pre('meme please')).pack(side=tk.LEFT, padx=6)
        tk.Button(qa, text='Sleep Summary', command=lambda: send_pre('sleep summary')).pack(side=tk.LEFT, padx=6)

        def send_pre(text):
            entry.delete(0, tk.END)
            entry.insert(0, text)
            send()


    def _generate_journal_summary(self, user_id: int, max_keywords=6):
        # Simple extractive summary based on keyword frequency
        rows = db.fetch_journal_texts(user_id, limit=200)
        texts = [t for t, ts in rows if t]
        if not texts:
            return "No journal entries to summarize."
        words = {}
        for t in texts:
            for w in ''.join((c if c.isalnum() else ' ') for c in t).lower().split():
                if w in STOPWORDS or len(w) < 3:
                    continue
                words[w] = words.get(w, 0) + 1

        # top keywords
        top = sorted(words.items(), key=lambda kv: kv[1], reverse=True)[:max_keywords]
        if not top:
            return "No clear themes found in your recent entries."
        keywords = [k for k, v in top]

        # find example sentence for each keyword
        examples = []
        for kw in keywords:
            found = None
            for t in texts:
                if kw in t.lower():
                    # take up to first sentence
                    s = t.split('.')
                    found = s[0].strip()
                    break
            if found:
                examples.append(found)

        summary = []
        summary.append(f"Common themes: {', '.join(keywords)}")
        if examples:
            summary.append("Example notes: \n- " + "\n- ".join(examples[:4]))
        summary.append(f"Entries analyzed: {len(texts)}")
        return '\n\n'.join(summary)

    def _open_smart_journal(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        win = tk.Toplevel(self.root)
        win.title("Smart Journal")
        win.geometry("520x420")

        left = tk.Frame(win)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        right = tk.Frame(win, width=240)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=8)

        # Prompt display and insert
        tk.Label(right, text="Daily Prompts", font=("Helvetica", 12, "bold")).pack(anchor=tk.N)
        prompts_box = tk.Listbox(right, height=8)
        for p in DAILY_PROMPTS:
            prompts_box.insert(tk.END, p)
        prompts_box.pack(fill=tk.BOTH, expand=True)

        def insert_prompt():
            sel = prompts_box.curselection()
            if not sel:
                sel = (random.randrange(0, len(DAILY_PROMPTS)),)
            prompt = prompts_box.get(sel[0])
            try:
                self.journal_text.insert(tk.INSERT, f"\n{prompt}\n")
                self.journal_text.focus_set()
            except Exception:
                pass

        tk.Button(right, text="Insert Prompt into Journal", command=insert_prompt).pack(pady=(6,4))

        # Summary and analysis
        tk.Label(right, text="AI Analysis", font=("Helvetica", 12, "bold")).pack(pady=(12,4))
        def generate_summary():
            opt = db.get_user_setting(self.current_user['id'], 'ai_analysis', 'false')
            if opt != 'true':
                if not messagebox.askyesno('Opt-in required', 'AI analysis requires opt-in. Enable now?'):
                    return
                db.set_user_setting(self.current_user['id'], 'ai_analysis', 'true')
            summary = self._generate_journal_summary(self.current_user['id'])
            messagebox.showinfo('Journal Summary', summary)

        tk.Button(right, text="Generate Summary", command=generate_summary).pack(pady=(4,6))

        # Larger journal entry area shows existing entries
        tk.Label(left, text="Recent Journal Entries", font=("Helvetica", 12, "bold")).pack(anchor=tk.W)
        entries_box = scrolledtext.ScrolledText(left, width=60, height=18)
        entries_box.pack(fill=tk.BOTH, expand=True)
        texts = db.fetch_journal_texts(self.current_user['id'], limit=50)
        for t, ts in texts:
            entries_box.insert(tk.END, f"[{ts}]\n{t}\n---\n")
        entries_box.config(state=tk.DISABLED)


    def export_csv(self):
        rows = db.fetch_entries(1000, user_id=self.current_user['id'] if self.current_user else None)
        if not rows:
            messagebox.showinfo("Export", "No data to export")
            return
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')])
        if not path:
            return
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id','timestamp','type','mood','anxiety','stress','energy','sleep_quality','text'])
            writer.writerows(rows)
        messagebox.showinfo("Exported", f"Exported to {path}")

    def _add_goal_dialog(self):
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        win = tk.Toplevel(self.root)
        win.title("New Goal")
        tk.Label(win, text="Title:").pack(padx=8, pady=(8,0))
        title = tk.Entry(win, width=40)
        title.pack(padx=8)
        tk.Label(win, text="Notes:").pack(padx=8, pady=(6,0))
        notes = scrolledtext.ScrolledText(win, width=40, height=6)
        notes.pack(padx=8, pady=(0,8))

        def save_goal():
            t = title.get().strip()
            n = notes.get('1.0', tk.END).strip()
            if not t:
                messagebox.showwarning("Missing", "Enter a title")
                return
            db.create_goal(self.current_user['id'], t, n)
            win.destroy()
            self.refresh_feed()

        tk.Button(win, text="Save", command=save_goal).pack(pady=(0,8))

    def _daily_greeting(self):
        h = datetime.now().hour
        if h < 12:
            return "Good morning"
        elif h < 18:
            return "Good afternoon"
        else:
            return "Good evening"

    def _today_affirmation(self):
        # deterministic per day
        idx = date.today().toordinal() % len(AFFIRMATIONS)
        return AFFIRMATIONS[idx]

    def _get_latest_mood(self):
        if not self.current_user:
            return "—"
        rows = db.fetch_entries(1, user_id=self.current_user['id'])
        for r in rows:
            _id, ts, typ, mood, anxiety, stress, energy, sleep_quality, text = r
            if typ == 'mood' and mood is not None:
                return str(mood)
        return "—"

    def _compute_streak(self):
        # count consecutive days with mood entries up to today
        if not self.current_user:
            return 0
        rows = db.fetch_entries(365, user_id=self.current_user['id'])
        dates = set()
        for r in rows:
            _id, ts, typ, mood, anxiety, stress, energy, sleep_quality, text = r
            if typ != 'mood':
                continue
            try:
                d = datetime.fromisoformat(ts).date()
            except Exception:
                try:
                    d = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").date()
                except Exception:
                    continue
            dates.add(d)
        streak = 0
        day = date.today()
        while day in dates:
            streak += 1
            day = day - timedelta(days=1)
        return streak

    def _quick_journal(self):
        win = tk.Toplevel(self.root)
        win.title("Quick Journal")
        win.geometry("400x240")
        txt = scrolledtext.ScrolledText(win, width=48, height=10)
        txt.pack(padx=8, pady=8)

        def save():
            content = txt.get('1.0', tk.END).strip()
            if not content:
                messagebox.showwarning("Empty", "Nothing to save")
                return
            db.insert_entry('journal', mood=None, text=content, user_id=self.current_user['id'])
            win.destroy()
            self.refresh_feed()

        tk.Button(win, text="Save", command=save).pack(pady=(0,8))

    def _quick_meditate(self):
        # simple meditation starter — logs entry and opens a message
        if not self.current_user:
            messagebox.showwarning("Not logged in", "Please login first")
            return
        db.insert_entry('meditation', mood=None, text='quick_meditation', user_id=self.current_user['id'])
        messagebox.showinfo("Meditation", "Starting a short meditation — breathe slowly for 2 minutes")

    def _open_mood_checkin(self):
        # open a dialog to log mood quickly
        win = tk.Toplevel(self.root)
        win.title("Mood Check-In")
        win.geometry("320x160")
        tk.Label(win, text="How are you feeling right now? (1-10)").pack(pady=(8,4))
        mv = tk.IntVar(value=5)
        tk.Scale(win, from_=1, to=10, orient=tk.HORIZONTAL, variable=mv).pack()

        def submit():
            m = int(mv.get())
            db.insert_entry('mood', mood=m, text=None, user_id=self.current_user['id'])
            win.destroy()
            self.refresh_feed()
            # update dashboard values
            self.curr_mood_var.set(f"Mood: {m}")
            self.streak_var.set(f"Streak: {self._compute_streak()} days")

        tk.Button(win, text="Submit", command=submit).pack(pady=8)

    def _open_mood_tracker(self):
        win = tk.Toplevel(self.root)
        win.title("Detailed Mood Tracker")
        win.geometry("420x420")
        frame = tk.Frame(win)
        frame.pack(padx=12, pady=8)

        tk.Label(frame, text="Mood (1-10)").grid(row=0, column=0, sticky=tk.W)
        mood_v = tk.IntVar(value=5)
        tk.Scale(frame, from_=1, to=10, orient=tk.HORIZONTAL, variable=mood_v).grid(row=0, column=1, sticky=tk.EW)

        tk.Label(frame, text="Anxiety (0-10)").grid(row=1, column=0, sticky=tk.W)
        anx_v = tk.IntVar(value=3)
        tk.Scale(frame, from_=0, to=10, orient=tk.HORIZONTAL, variable=anx_v).grid(row=1, column=1, sticky=tk.EW)

        tk.Label(frame, text="Stress (0-10)").grid(row=2, column=0, sticky=tk.W)
        stress_v = tk.IntVar(value=3)
        tk.Scale(frame, from_=0, to=10, orient=tk.HORIZONTAL, variable=stress_v).grid(row=2, column=1, sticky=tk.EW)

        tk.Label(frame, text="Energy (0-10)").grid(row=3, column=0, sticky=tk.W)
        energy_v = tk.IntVar(value=5)
        tk.Scale(frame, from_=0, to=10, orient=tk.HORIZONTAL, variable=energy_v).grid(row=3, column=1, sticky=tk.EW)

        tk.Label(frame, text="Sleep Quality (0-10)").grid(row=4, column=0, sticky=tk.W)
        sleep_v = tk.IntVar(value=6)
        tk.Scale(frame, from_=0, to=10, orient=tk.HORIZONTAL, variable=sleep_v).grid(row=4, column=1, sticky=tk.EW)

        tk.Label(frame, text="Notes (optional)").grid(row=5, column=0, sticky=tk.W, pady=(8,0))
        notes = scrolledtext.ScrolledText(frame, width=40, height=6)
        notes.grid(row=6, column=0, columnspan=2, pady=(0,8))

        def save():
            if not self.current_user:
                messagebox.showwarning("Not logged in", "Please login first")
                return
            m = int(mood_v.get())
            a = int(anx_v.get())
            s = int(stress_v.get())
            e = int(energy_v.get())
            sl = int(sleep_v.get())
            txt = notes.get('1.0', tk.END).strip() or None
            db.insert_entry('mood', mood=m, text=txt, user_id=self.current_user['id'], anxiety=a, stress=s, energy=e, sleep_quality=sl)
            messagebox.showinfo("Saved", "Detailed mood saved")
            win.destroy()
            self.refresh_feed()
            self.curr_mood_var.set(f"Mood: {m}")
            self.streak_var.set(f"Streak: {self._compute_streak()} days")

        tk.Button(frame, text="Save", command=save).grid(row=7, column=0, columnspan=2, pady=(4,0))

    def _show_analytics(self):
        stats = db.mood_stats(user_id=self.current_user['id'] if self.current_user else None)
        msg = f"Mood entries: {stats['count']}\nAverage: {stats['avg']}\nMin: {stats['min']}\nMax: {stats['max']}"
        messagebox.showinfo("Analytics", msg)

    def _save_snapshot(self):
        if ImageGrab is None:
            messagebox.showerror("Unavailable", "Pillow not installed; snapshot requires Pillow")
            return
        # get window coordinates
        x = self.root.winfo_rootx()
        y = self.root.winfo_rooty()
        w = x + self.root.winfo_width()
        h = y + self.root.winfo_height()
        try:
            img = ImageGrab.grab(bbox=(x, y, w, h))
            fname = f"men_mh_snapshot_{int(time.time())}.png"
            img.save(fname)
            messagebox.showinfo("Saved", f"Snapshot saved: {fname}")
            try:
                os.startfile(fname)
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Snapshot Failed", str(e))

    def _show_mood_chart(self):
        if plt is None:
            messagebox.showerror("Unavailable", "matplotlib not installed; mood chart requires matplotlib")
            return
        rows = db.fetch_entries(1000, user_id=self.current_user['id'] if self.current_user else None)
        # extract metrics
        times = []
        moods = []
        anx = []
        stress = []
        energy = []
        sleepq = []
        for r in reversed(rows):
            _id, ts, typ, mood, anxiety, st, en, slp, text = r
            if typ == 'mood':
                try:
                    times.append(datetime.fromisoformat(ts))
                except Exception:
                    times.append(len(times))
                moods.append(mood if mood is not None else None)
                anx.append(anxiety if anxiety is not None else None)
                stress.append(st if st is not None else None)
                energy.append(en if en is not None else None)
                sleepq.append(slp if slp is not None else None)

        if not any(m is not None for m in moods + anx + stress + energy + sleepq):
            messagebox.showinfo("No Data", "No mood data to chart")
            return
        try:
            plt.figure(figsize=(8, 4))
            plotted = False
            if any(m is not None for m in moods):
                plt.plot(times, moods, marker='o', label='Mood')
                plotted = True
            if any(a is not None for a in anx):
                plt.plot(times, anx, marker='x', label='Anxiety')
                plotted = True
            if any(s is not None for s in stress):
                plt.plot(times, stress, marker='s', label='Stress')
                plotted = True
            if any(e is not None for e in energy):
                plt.plot(times, energy, marker='^', label='Energy')
                plotted = True
            if any(sl is not None for sl in sleepq):
                plt.plot(times, sleepq, marker='d', label='Sleep Quality')
                plotted = True
            plt.title('Wellness Metrics Over Time')
            plt.ylabel('Scale')
            plt.xlabel('Time')
            plt.legend()
            plt.grid(True)
            fname = f"mood_chart_{int(time.time())}.png"
            plt.tight_layout()
            plt.savefig(fname)
            plt.close()
            try:
                os.startfile(fname)
            except Exception:
                pass
            messagebox.showinfo("Saved", f"Mood chart saved: {fname}")
        except Exception as e:
            messagebox.showerror("Chart Failed", str(e))

    def breathing_exercise(self):
        # run default breathing in separate thread so UI stays responsive
        self._start_breathing('default')

    def _start_breathing(self, method='default'):
        # method: 'default' (4-6-6), '4-7-8', 'box'
        t = threading.Thread(target=self._breathing_thread, args=(method,), daemon=True)
        t.start()

    def _breathing_thread(self, method='default'):
        # timed breathing sequences depending on method
        if method == '4-7-8':
            steps = [(4, "Breathe in"), (7, "Hold"), (8, "Breathe out")]
            cycles = 4
        elif method == 'box':
            steps = [(4, "Breathe in"), (4, "Hold"), (4, "Breathe out"), (4, "Hold")]
            cycles = 4
        else:
            steps = [(4, "Breathe in"), (6, "Hold"), (6, "Breathe out")]
            cycles = 3

        for i in range(cycles):
            for sec, label in steps:
                self._show_temporary_message(label, sec)
        self._show_temporary_message("Done", 2)

    def _show_temporary_message(self, text, seconds):
        def inner():
            self.feed.config(state=tk.NORMAL)
            self.feed.insert(tk.END, f"{text}\n")
            self.feed.see(tk.END)
            self.feed.config(state=tk.DISABLED)
        self.root.after(0, inner)
        time.sleep(seconds)

    def refresh_feed(self):
        rows = db.fetch_entries(200, user_id=self.current_user['id'] if self.current_user else None)
        self.feed.config(state=tk.NORMAL)
        self.feed.delete('1.0', tk.END)
        for r in rows:
            _id, ts, typ, mood, anxiety, stress, energy, sleep_quality, text = r
            if typ == 'mood':
                self.feed.insert(tk.END, f"[{ts}] Mood: {mood} | Anxiety: {anxiety} | Stress: {stress} | Energy: {energy} | Sleep: {sleep_quality}\n")
            elif typ == 'journal':
                self.feed.insert(tk.END, f"[{ts}] Journal: {text[:200]}\n---\n")
            else:
                # other types (sticker, quote, ai_checkin, meditation, etc.)
                display = text if text else typ
                self.feed.insert(tk.END, f"[{ts}] {typ.capitalize()}: {str(display)[:200]}\n---\n")
        self.feed.config(state=tk.DISABLED)
