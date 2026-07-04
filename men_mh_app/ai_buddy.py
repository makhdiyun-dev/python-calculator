from datetime import date
import random
from typing import Dict, Any
from . import db
from . import memes
import os

try:
    import requests
except Exception:
    requests = None


MEMES = [
    {'id': 1, 'text': "Why don’t scientists trust atoms? Because they make up everything! 😂", 'tags': ['joke', 'science']},
    {'id': 2, 'text': "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.' 😴", 'tags': ['tech', 'pun']},
    {'id': 3, 'text': "Me: 'I'm on a seafood diet.' Also me: 'I see food and I eat it.' 🍤😅", 'tags': ['food', 'pun']},
    {'id': 4, 'text': "I would tell you a joke about construction, but I'm still working on it. 🛠️", 'tags': ['work', 'pun']},
    {'id': 5, 'text': "Parallel lines have so much in common. Too bad they'll never meet. 🤷‍♂️", 'tags': ['math', 'dry']},
    {'id': 6, 'text': "I asked the librarian if the library had books on paranoia. She whispered, 'They're right behind you.' 👀", 'tags': ['books', 'spooky']},
    {'id': 7, 'text': "I used to play piano by ear, but now I use my hands. 😂", 'tags': ['music', 'one-liner']},
    {'id': 8, 'text': "I'm reading a book about anti-gravity — it's impossible to put down!", 'tags': ['science', 'pun']},
    {'id': 9, 'text': "Why did the scarecrow win an award? Because he was outstanding in his field.", 'tags': ['farm', 'classic']},
    {'id': 10, 'text': "What do you call fake spaghetti? An impasta.", 'tags': ['food', 'one-liner']},
]

def get_meme_by_id(mid: int):
    for m in MEMES:
        if m['id'] == mid:
            return m
    return None

def choose_random_meme(tags=None):
    if not tags:
        return random.choice(MEMES)
    # filter by any matching tag
    pool = [m for m in MEMES if any(t in m.get('tags', []) for t in tags)]
    if not pool:
        return random.choice(MEMES)
    return random.choice(pool)


class RexBot:
    """A tiny, local rule-based assistant named Rex the rabbit.

    It returns simple replies and optional actions the UI can interpret,
    e.g. {'reply': 'text', 'action': 'breathing'}
    """

    def __init__(self):
        # could load models or resources here later
        pass

    def _daily_meme(self):
        return memes.get_daily_meme()

    def _sleep_summary(self, user_id: int) -> str:
        # lightweight summary using db entries
        rows = db.fetch_entries(limit=200, user_id=user_id)
        sleep_rows = [r for r in rows if r[2] == 'sleep']
        if not sleep_rows:
            return "I don't see any sleep records yet. Try recording last night's sleep in Sleep Center."
        qualities = [r[7] or 0 for r in sleep_rows]
        avg_q = sum(qualities) / len(qualities)
        return f"I looked at your last {len(sleep_rows)} sleep records — average sleep quality is {avg_q:.1f}/10. Want me to show the chart?"

    def respond(self, text: str, user_id: int = None) -> Dict[str, Any]:
        t = (text or '').lower()
        # If user opted in and an API key is available, try an external model for richer replies
        try:
            if user_id and db.get_user_setting(user_id, 'rex_opt_in', 'false') == 'true':
                key = os.environ.get('OPENAI_API_KEY')
                if key and requests:
                    # call OpenAI Chat Completions (fallback to gpt-3.5-turbo)
                    payload = {
                        'model': 'gpt-3.5-turbo',
                        'messages': [
                            {'role': 'system', 'content': 'You are Rex the friendly rabbit assistant. Keep responses brief and helpful.'},
                            {'role': 'user', 'content': text}
                        ],
                        'max_tokens': 200,
                        'temperature': 0.8,
                    }
                    headers = {
                        'Authorization': f'Bearer {key}',
                        'Content-Type': 'application/json'
                    }
                    try:
                        resp = requests.post('https://api.openai.com/v1/chat/completions', json=payload, headers=headers, timeout=10)
                        if resp.status_code == 200:
                            j = resp.json()
                            content = j['choices'][0]['message']['content'].strip()
                            return {'reply': content}
                    except Exception:
                        pass
        except Exception:
            pass
        if any(k in t for k in ('breathe', 'breath', 'breathing')):
            return {'reply': "Let's do a quick breathing exercise (4-7-8). Tap 'Start' when ready.", 'action': 'breathing'}
        if any(k in t for k in ('meme', 'joke', 'laugh')):
            return {'reply': self._daily_meme(), 'action': 'meme'}
        if any(k in t for k in ('sleep', 'rest', 'tired')):
            return {'reply': self._sleep_summary(user_id) if user_id else 'I can summarize your sleep if you log some nights.', 'action': 'sleep_summary'}
        if any(k in t for k in ('journal', 'write', 'reflect')):
            return {'reply': "You can use the Smart Journal to write — want me to open it?", 'action': 'open_journal'}
        if any(k in t for k in ('hi', 'hello', 'hey', 'sup')):
            return {'reply': "Hi — I'm Rex the rabbit. I can help with breathing, memes, sleep summaries, or journal prompts. What would you like?"}
        if any(k in t for k in ('help', 'what can you do')):
            return {'reply': "I can suggest breathing exercises, fetch today's meme to cheer you up, summarize recent sleep, or open the journal."}

        # fallback friendly reply
        return {'reply': "I'm listening — tell me more, or ask me to 'breathe', 'meme', or 'sleep summary'."}


def get_rex():
    return RexBot()
