# extractors/chat_extractor.py
import re
from engine.utils_timestamps import to_utc

# Flexible regex that:
# - captures date (M/D/YY)
# - captures time (H:MM) and optional AM/PM
# - allows sender: message OR system messages without sender
CHAT_REGEX = re.compile(
    r"""^
    (?P<date>\d{1,2}/\d{1,2}/\d{2})    # e.g. 10/5/24
    ,\s*
    (?P<time>\d{1,2}:\d{2})            # e.g. 11:08
    (?:\s*(?P<ampm>AM|PM))?            # optional AM/PM
    \s*-\s*
    (?:(?P<sender>[^:]+):\s*)?         # optional sender followed by colon
    (?P<message>.*)                    # rest is the message (can be empty)
    $""",
    re.VERBOSE | re.IGNORECASE,
)

def parse_whatsapp(path):
    events = []
    current_message = None

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw_line in f:
            # Normalize narrow no-break spaces to normal space
            line = raw_line.replace("\u202f", " ").rstrip("\n")

            m = CHAT_REGEX.match(line.strip())
            if m:
                # push previous multi-line message
                if current_message:
                    events.append(current_message)

                date = m.group("date")
                time = m.group("time")
                ampm = m.group("ampm")
                sender = m.group("sender")
                message = m.group("message") or ""

                # if sender missing, mark as SYSTEM (system messages)
                if sender:
                    sender = sender.strip()
                else:
                    sender = "SYSTEM"

                # Build timestamp string intelligently
                if ampm:
                    timestamp_str = f"{date} {time} {ampm.upper()}"
                else:
                    timestamp_str = f"{date} {time}"

                dt = to_utc(timestamp_str)

                current_message = {
                    "ts": dt,
                    "source": "chat",
                    "type": "message",
                    "details": {"sender": sender, "message": message.strip()},
                }
            else:
                # Continuation line (multi-line message)
                if current_message:
                    current_message["details"]["message"] += "\n" + line.strip()
                # else: stray line — ignore

    # add last message
    if current_message:
        events.append(current_message)

    return events
