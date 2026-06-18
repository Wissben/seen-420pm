# 📱 WhatsApp Response Speed Exploration

> Settling, once and for all, who actually replies faster — with **data**, not vibes.

You know the argument. "I *always* reply first." "No you don't, you leave me on read for HOURS." "That was ONE time." This project takes your exported WhatsApp chat, crunches the numbers, and crowns a winner so you never have to argue again.

(You will still argue. But now there's a chart.)

---

## ✨ What you get

A single-page dashboard that opens in your browser and tells you, among other things:

- 🏆 **The Verdict** — a definitive ruling on who's the faster texter
- ⏱️ **Median Reply Speed** — per person, because averages lie when someone falls asleep mid-conversation
- 💬 **Total Messages** — who's actually doing the heavy lifting here
- 🗣️ **Conversations Started** — who slides in first
- 📏 **Average Message Length** — paragraphs vs. "k"
- 🎉 **Conversation Quirks & Fun Facts** — the petty little stats that win arguments

Plus filters so you can slice the data and conveniently exclude the time you were "definitely asleep."

---

## 🧰 What's in the box

| File | What it does |
|------|--------------|
| `sample_chat.txt` | Fake demo chat so you can try it in 10 seconds |
| `_chat.txt` | *Your* real WhatsApp export (you add this — it's git-ignored, stays private) |
| `process_chat.py` | Parses a chat into clean JSON/JS |
| `chat_data.json` | The processed data, human-readable |
| `data.js` | Same data, wrapped for the browser (dodges CORS drama) |
| `index.html` | The dashboard. The main event. |

The repo ships with `data.js` already built from `sample_chat.txt`, so **you can just open `index.html` right now** and poke around before importing anything.

---

## 🚀 Quick start

### 1. Get [uv](https://github.com/astral-sh/uv) (the fast Python thing)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Set up the environment

```bash
uv sync
```

That's it. No dependencies to install — `process_chat.py` runs on pure standard library, like the good old days. The command just creates the virtual environment and you're ready.

### 3. Try it with the fake data first 🎮

Want to see what you're getting into? Just open `index.html` — it already ships with a built-in demo chat between **Alex 🏎️** (replies in 12 seconds) and **Sam 🐌** (replies in a geological era). Spoiler: Sam loses.

```bash
open index.html        # macOS
xdg-open index.html    # Linux
start index.html       # Windows
```

If you want to regenerate the demo data from scratch:

```bash
uv run process_chat.py sample_chat.txt
```

### 4. Bring your own chat 🍿

In WhatsApp: open the chat → tap the contact name → **Export Chat** → **Without Media** → save the `.txt` and drop it in this folder as `_chat.txt`.

> ⚠️ **Heads up:** export the chat *without media*. We only care about who typed fastest, not your 400 memes.
>
> 🔒 Your `_chat.txt` is **git-ignored** — it stays on your machine and never gets pushed. Snoop in peace.

Then process it (no argument = it uses `_chat.txt` by default):

```bash
uv run process_chat.py
```

You'll see something triumphant like:

```
✅ Processed 16837 messages from '_chat.txt'.
   → chat_data.json and data.js updated. Open index.html to see the verdict.
```

### 5. Refresh the dashboard

Reopen (or refresh) `index.html`. The verdict is now based on *your* chat. May the fastest thumb win. 🏆

---

## ⚙️ Customizing the contestants

WhatsApp sender names are often messy (emojis, phone numbers, full legal names). Open `process_chat.py` and tweak the `SENDER_MAP` near the top:

```python
SENDER_MAP = {
    # "Raw WhatsApp Name": "Display Name",
    "Alex 🏎️": "Alex",
    "Sam 🐌": "Sam",
}
```

Put the names **exactly as they appear in the export** on the left, and whatever you want shown on the dashboard on the right. Anyone you don't list just shows up as-is, so you can even leave it empty. Re-run the script and you're set.

---

## 🧠 What counts as a "reply"?

A reply is when one person sends a message after the *other* person spoke. The gap between those two is the reply time. We use the **median** instead of the average because one person passing out at 3 AM shouldn't make them look like they take 7 hours to respond to everything.

The script also quietly handles:
- 📞 Call logs (voice/video/missed) — flagged, not counted as chatter
- 🖼️ "image/video/audio omitted" placeholders — flagged as media
- 🔒 That "Messages and calls are end-to-end encrypted" notice — ignored, obviously

---

## 🩹 Troubleshooting

- **"My chat shows 0 messages"** — WhatsApp's export format varies by phone/locale. The parser expects lines like `[05/01/2026, 7:06:09 PM] Name: text`. If yours looks different, the date regex in `process_chat.py` may need a tweak.
- **"The dashboard is blank"** — make sure `data.js` exists and you re-ran the script after dropping in a new `_chat.txt`.
- **"It says I'm slower"** — skill issue. Reply faster.

---

## 📝 A note on privacy

Your chat never leaves your computer. No servers, no uploads, no cloud — just you, some Python, and the cold hard truth about your texting habits. What you do with the verdict is between you and your group chat.

---

Made with ❤️, mild competitiveness, and an unhealthy need to be right.
