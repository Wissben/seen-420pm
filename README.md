# WhatsApp Response Speed Exploration

A small dashboard that takes an exported WhatsApp chat and shows who replies faster. Built for two-person chats where this is a recurring argument.

## Screenshots

Verdict, filters, and per-person stats:

![Verdict and stats](examples/image_1.png)

Reply-time charts:

![Charts](examples/image_2.png)

## What it shows

A single page you open in your browser:

- A verdict on who's the faster texter
- Median reply speed per person
- Total messages and conversations started
- Average message length
- A few extra stats (most talkative, longest message, fastest replies)

There are filters to set the inactivity gap, switch the reply reference point, and include or exclude media and call logs.

## Files

| File | Purpose |
|------|---------|
| `sample_chat.txt` | A fake demo chat so you can try it right away |
| `_chat.txt` | Your real WhatsApp export (you add this; it's git-ignored) |
| `process_chat.py` | Parses a chat export into JSON/JS |
| `chat_data.json` | The processed data |
| `data.js` | The same data wrapped for the browser, so `index.html` loads without a server |
| `index.html` | The dashboard |

The repo ships with `data.js` already built from `sample_chat.txt`, so you can open `index.html` and look around before importing your own chat.

## Setup

1. Install [uv](https://github.com/astral-sh/uv):

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Create the environment:

   ```bash
   uv sync
   ```

   There are no dependencies; `process_chat.py` only uses the standard library. This just sets up the virtual environment.

## Try the demo

Open `index.html` in your browser. It comes with a sample chat between Alex and Sam.

```bash
open index.html        # macOS
xdg-open index.html    # Linux
start index.html       # Windows
```

To rebuild the demo data from the sample:

```bash
uv run process_chat.py sample_chat.txt
```

## Use your own chat

1. In WhatsApp: open the chat, tap the contact name, choose Export Chat, then Without Media. Export without media so the file stays small and parses cleanly.

2. Save the resulting `.txt` in this folder as `_chat.txt`. It's git-ignored, so it stays on your machine.

3. Process it (no argument means it reads `_chat.txt`):

   ```bash
   uv run process_chat.py
   ```

4. Refresh `index.html`. The dashboard now reflects your chat.

The two people are detected automatically from the data, so you don't need to configure names.

## Customizing names

WhatsApp sender names can be messy (emojis, phone numbers, full names). To clean them up, edit `SENDER_MAP` near the top of `process_chat.py`:

```python
SENDER_MAP = {
    # "Raw WhatsApp Name": "Display Name",
    "Alex 🏎️": "Alex",
    "Sam 🐌": "Sam",
}
```

Put the name exactly as it appears in the export on the left, and the display name on the right. Anyone not listed is shown as-is, so you can leave this empty. Re-run the script after changing it.

## How a reply is measured

A reply is a message sent after the other person's turn. The gap between the two is the reply time. The dashboard uses the median rather than the mean, so one long overnight gap doesn't skew someone's number.

The parser also handles:

- Call logs (voice, video, missed) — flagged, not counted as messages
- "image/video/audio omitted" placeholders — flagged as media
- The end-to-end encryption notice — ignored

## Troubleshooting

- Chat shows 0 messages: WhatsApp's export format varies by phone and locale. The parser expects lines like `[05/01/2026, 7:06:09 PM] Name: text`. If yours differs, adjust the date regex in `process_chat.py`.
- Dashboard is blank: make sure `data.js` exists and that you re-ran the script after adding a new `_chat.txt`.

## Privacy

Everything runs locally. Nothing is uploaded; the chat stays on your machine.
