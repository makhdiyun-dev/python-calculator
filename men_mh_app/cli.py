import tkinter as tk
from .ui import MentalHealthApp

def run():
    root = tk.Tk()
    app = MentalHealthApp(root)
    root.mainloop()

if __name__ == "__main__":
    run()
