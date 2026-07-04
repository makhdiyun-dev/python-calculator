Men's Mental Health Companion

A simple desktop app to track mood, write journal entries, perform breathing exercises, and export data.

Run:

```bash
python -m men_mh_app.cli
```

Or from the workspace root:

```bash
python menmentalhealthapp.py
```

Features:
- User accounts (register/login)
- Mood logging, journaling, breathing exercise
- Goals (create/complete)
- Export CSV and simple analytics (average/min/max mood)

Notes:
- Uses Tkinter (included with standard Python on Windows/macOS).
 - Uses Tkinter (included with standard Python on Windows/macOS).
 - Optional features:
	 - `Pillow` for saving GUI snapshots (`pip install Pillow`).
	 - `matplotlib` for generating mood charts (`pip install matplotlib`).
 - `Stickers`: quick emoji stickers available in the Journal panel.
 - `Motivational Quotes`: get curated famous quotes via the "Get Quote" button; you can insert them into your journal.
 - `Smart Journal`: daily prompts and an opt-in AI summary generator for your journal entries.
