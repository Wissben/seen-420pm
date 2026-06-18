import re
import sys
import json
from pathlib import Path
from datetime import datetime

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
# Where everything lives (relative to this script, so it works on any machine).
BASE_DIR = Path(__file__).resolve().parent

# Input chat export. Pass a different file as the first CLI argument, e.g.:
#   uv run process_chat.py sample_chat.txt
DEFAULT_INPUT = "_chat.txt"

# Output files consumed by index.html / used for inspection.
JSON_OUTPUT = "chat_data.json"
JS_OUTPUT = "data.js"

# Map the raw sender names (exactly as they appear in the export) to the
# display names you want on the dashboard. Anyone not listed here is shown
# as-is, so you can leave this empty if your export names are already fine.
SENDER_MAP = {
    # "Raw WhatsApp Name": "Display Name",
    "Alex 🏎️": "Alex",
    "Sam 🐌": "Sam",
}

# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------
# Header regex to match: [05/01/2026, 7:06:09 PM] Alex: hello
header_pattern = re.compile(
    r'^[‎‏]*\[(\d{2})/(\d{2})/(\d{4}),\s*(\d{1,2}):(\d{2}):(\d{2})(?:[ \s]*([AP]M))?\]\s*(.*?):\s*(.*)$',
    re.DOTALL
)


def parse_messages(file_path):
    messages = []
    current_msg = None

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            # Check if line starts a new message
            m = header_pattern.match(line)
            if m:
                # Save the previous message if it exists
                if current_msg:
                    messages.append(current_msg)

                day = int(m.group(1))
                month = int(m.group(2))
                year = int(m.group(3))
                hour = int(m.group(4))
                minute = int(m.group(5))
                second = int(m.group(6))
                ampm = m.group(7)
                sender = m.group(8).replace('‎', '').replace('‏', '').strip()
                text = m.group(9)

                # Convert to 24-hour time
                if ampm:
                    ampm = ampm.strip()
                    if ampm == 'PM' and hour < 12:
                        hour += 12
                    elif ampm == 'AM' and hour == 12:
                        hour = 0

                # Parse datetime
                try:
                    dt = datetime(year, month, day, hour, minute, second)
                    timestamp = int(dt.timestamp())
                except ValueError:
                    # Fallback if datetime parsing fails
                    timestamp = 0
                    dt = None

                current_msg = {
                    "timestamp": timestamp,
                    "datetime_str": dt.strftime("%Y-%m-%d %H:%M:%S") if timestamp else "",
                    "sender": sender,
                    "text": text
                }
            else:
                # It's a continuation of the current message
                if current_msg:
                    current_msg["text"] += line
                else:
                    # File started with non-matching lines; nothing to attach to.
                    pass

    # Add the last message
    if current_msg:
        messages.append(current_msg)

    return messages


def clean_messages(messages):
    cleaned_messages = []
    for msg in messages:
        text = msg["text"].replace('‎', '').replace('‏', '').strip()
        sender = msg["sender"]

        # Map sender names to friendly display names.
        display_sender = SENDER_MAP.get(sender, sender)

        # Ignore WhatsApp system encryption notice
        if "Messages and calls are end-to-end encrypted" in text:
            continue

        # Check if call log
        # e.g., "Video call 4 sec", "Voice call 13 min", "Missed voice call"
        is_call = False
        lower_text = text.lower()
        if "video call" in lower_text or "voice call" in lower_text or "missed call" in lower_text:
            is_call = True

        # Check if media omitted placeholder
        is_media = False
        media_keywords = ["image omitted", "video omitted", "audio omitted", "sticker omitted", "document omitted", "gif omitted", "contact card omitted"]
        if any(keyword in lower_text for keyword in media_keywords):
            is_media = True

        cleaned_messages.append({
            "timestamp": msg["timestamp"],
            "datetime": msg["datetime_str"],
            "sender": display_sender,
            "text": text,
            "is_call": is_call,
            "is_media": is_media,
            "char_count": len(text),
            "word_count": len(text.split())
        })

    return cleaned_messages


def main():
    input_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT
    input_path = (BASE_DIR / input_name) if not Path(input_name).is_absolute() else Path(input_name)

    if not input_path.exists():
        sys.exit(
            f"❌ Could not find '{input_path.name}'.\n"
            f"   Drop your WhatsApp export here as '{DEFAULT_INPUT}', or pass a file:\n"
            f"   uv run process_chat.py sample_chat.txt"
        )

    cleaned_messages = clean_messages(parse_messages(input_path))

    data_to_export = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_messages": len(cleaned_messages),
        "messages": cleaned_messages
    }

    json_path = BASE_DIR / JSON_OUTPUT
    with open(json_path, "w", encoding="utf-8") as out:
        json.dump(data_to_export, out, indent=2, ensure_ascii=False)

    # Export as JS too, so index.html can load it without a server (no CORS pain).
    js_path = BASE_DIR / JS_OUTPUT
    with open(js_path, "w", encoding="utf-8") as out:
        out.write("window.chatData = ")
        json.dump(data_to_export, out, ensure_ascii=False)
        out.write(";")

    print(f"✅ Processed {len(cleaned_messages)} messages from '{input_path.name}'.")
    print(f"   → {json_path.name} and {js_path.name} updated. Open index.html to see the verdict.")


if __name__ == "__main__":
    main()
