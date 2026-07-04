import random
from datetime import date
from typing import List, Dict, Optional

# Meme bank: each meme has text, tags (categories), optional image path, and weight for selection
MEME_BANK: List[Dict] = [
    {"id": 1, "text": "Why don’t scientists trust atoms? Because they make up everything! 😂", "tags": ["joke", "science"], "weight": 3},
    {"id": 2, "text": "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.' 😴", "tags": ["tech", "pun"], "weight": 2},
    {"id": 3, "text": "Me: 'I'm on a seafood diet.' Also me: 'I see food and I eat it.' 🍤😅", "tags": ["food", "pun"], "weight": 3},
    {"id": 4, "text": "I would tell you a joke about construction, but I'm still working on it. 🛠️", "tags": ["work", "pun"], "weight": 2},
    {"id": 5, "text": "Parallel lines have so much in common. Too bad they'll never meet. 🤷‍♂️", "tags": ["math", "dry"], "weight": 1},
    {"id": 6, "text": "I asked the librarian if the library had books on paranoia. She whispered, 'They're right behind you.' 👀", "tags": ["dark", "joke"], "weight": 1},
    {"id": 7, "text": "That moment when you open the fridge and forget what you wanted. The fridge is judging you.", "tags": ["relatable", "daily"], "weight": 4},
    {"id": 8, "text": "If at first you don't succeed, then skydiving definitely isn't for you.", "tags": ["dark", "one-liner"], "weight": 2},
]


def _weighted_choice(items: List[Dict]):
    total = sum(i.get('weight', 1) for i in items)
    r = random.uniform(0, total)
    upto = 0
    for it in items:
        w = it.get('weight', 1)
        if upto + w >= r:
            return it
        upto += w
    return items[-1]


def list_tags() -> List[str]:
    tags = set()
    for m in MEME_BANK:
        for t in m.get('tags', []):
            tags.add(t)
    return sorted(tags)


def get_random_meme(tag: Optional[str] = None) -> Dict:
    candidates = MEME_BANK
    if tag:
        candidates = [m for m in MEME_BANK if tag in m.get('tags', [])]
        if not candidates:
            candidates = MEME_BANK
    return _weighted_choice(candidates)


def get_daily_meme(for_date: date = None, tag: Optional[str] = None) -> Dict:
    d = for_date or date.today()
    # deterministic selection per day using ordinal
    seed = d.toordinal()
    items = [m for m in MEME_BANK if (not tag) or (tag in m.get('tags', []))]
    if not items:
        items = MEME_BANK
    idx = seed % len(items)
    # bias by weight: rotate and then weighted pick to keep determinism within day
    random.seed(seed)
    chosen = _weighted_choice(items)
    random.seed()  # reset
    return chosen


def get_meme_by_id(mid: int) -> Optional[Dict]:
    # search builtin bank
    for m in MEME_BANK:
        if m.get('id') == mid:
            return {**m, 'kind': 'builtin'}
    # search user memes via DB
    try:
        from . import db
        row = db.get_user_meme_by_id(mid)
        if row:
            # row: id, user_id, text, image_path, tags, created_at OR similar
            return {'id': row[0], 'user_id': row[1], 'text': row[2], 'image_path': row[3], 'tags': (row[4] or ''), 'kind': 'user'}
    except Exception:
        pass
    return None


def get_all_memes(user_id: int = None) -> List[Dict]:
    # return builtin memes first, then user memes (if user_id provided, only that user's memes)
    out = [dict(m, kind='builtin') for m in MEME_BANK]
    try:
        from . import db
        rows = db.fetch_user_memes(user_id) if user_id else db.fetch_user_memes(None)
        for r in rows:
            # r: id, user_id, text, image_path, tags, created_at (see db)
            # align keys
            if len(r) >= 5:
                mid, uid, text, image_path, tags = (r[0], r[1], r[2], r[3], r[4])
            else:
                mid = r[0]
                uid = r[1]
                text = r[2]
                image_path = r[3]
                tags = r[4] if len(r) > 4 else ''
            out.append({'id': mid, 'user_id': uid, 'text': text, 'image_path': image_path, 'tags': tags or '', 'kind': 'user'})
    except Exception:
        pass
    return out


def get_meme_by_id(mid: int) -> Optional[Dict]:
    for m in MEME_BANK:
        if m.get('id') == mid:
            return m
    return None


def ensure_images(out_dir: str = None):
    """Write embedded image assets to disk if they don't exist."""
    import os, base64
    here = out_dir or (os.path.join(os.path.dirname(__file__), 'assets', 'memes'))
    os.makedirs(here, exist_ok=True)
    # small placeholder image (1x1 PNG) used for some memes
    placeholder_b64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
    # map some meme ids to filenames
    for m in MEME_BANK:
        img_name = f"meme_{m['id']}.png"
        path = os.path.join(here, img_name)
        if not os.path.exists(path):
            try:
                with open(path, 'wb') as f:
                    f.write(base64.b64decode(placeholder_b64))
            except Exception:
                pass


def get_meme_image_path(meme: Dict) -> Optional[str]:
    import os
    here = os.path.join(os.path.dirname(__file__), 'assets', 'memes')
    img_path = os.path.join(here, f"meme_{meme.get('id')}.png")
    if os.path.exists(img_path):
        return img_path
    return None
