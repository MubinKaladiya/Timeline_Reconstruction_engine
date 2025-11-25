import xml.etree.ElementTree as ET
import re
from engine.utils_timestamps import to_utc
from datetime import datetime

EVENT_PATTERN = re.compile(r"<Event[\s\S]*?</Event>")

def parse_windows_log(xml_path):
    events = []

    try:
        raw = open(xml_path, "r", encoding="utf-8", errors="ignore").read()

        # Find each <Event>...</Event> block
        event_blocks = EVENT_PATTERN.findall(raw)

        for block in event_blocks:
            try:
                evt = ET.fromstring(block)   # parse single event

                # detect namespace inside <Event ... >
                tag = evt.tag
                ns = ""
                if tag.startswith("{"):
                    ns = tag.split("}")[0] + "}"

                system = evt.find(f"{ns}System")
                eventdata = evt.find(f"{ns}EventData")

                # Timestamp
                time_node = system.find(f"{ns}TimeCreated")
                ts = time_node.get("SystemTime") if time_node is not None else None
                dt = to_utc(ts)

                # Event ID
                event_id_node = system.find(f"{ns}EventID")
                event_id = event_id_node.text if event_id_node is not None else None

                # Channel
                channel_node = system.find(f"{ns}Channel")
                channel = channel_node.text if channel_node is not None else None

                # EventData (key/value)
                details = {}
                if eventdata is not None:
                    for d in eventdata:
                        key = d.get("Name")
                        value = d.text
                        details[key] = value

                events.append({
                    "ts": dt,
                    "source": "windows_log",
                    "type": event_id,
                    "details": {
                        "channel": channel,
                        **details
                    }
                })

            except Exception:
                continue

    except Exception as e:
        print(f"[ERROR] Cannot parse XML file: {e}")

    return events

#Linux logs parser

LINUX_LOG_PATTERN = re.compile(
    r"^([A-Za-z]{3})\s+(\d{1,2})\s+(\d{2}:\d{2}:\d{2})\s+(\S+)\s+([^\s:]+)(?:\[(\d+)\])?:\s+(.*)$"
)

MONTH_MAP = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
}

def parse_linux_log(file_path):
    events = []

    try:
        lines = open(file_path, "r", encoding="utf-8", errors="ignore").read().splitlines()

        current_year = datetime.now().year

        for line in lines:
            match = LINUX_LOG_PATTERN.match(line)
            if not match:
                continue

            month_str, day, time_str, host, process, pid, message = match.groups()

            month = MONTH_MAP.get(month_str)
            if not month:
                continue

            # Build datetime object (local time first)
            dt_local = datetime.strptime(
                f"{current_year}-{month}-{day} {time_str}",
                "%Y-%m-%d %H:%M:%S"
            )

            # Convert to UTC using your utils
            dt = to_utc(dt_local.isoformat())

            events.append({
                "ts": dt,
                "source": "linux_log",
                "type": process,
                "details": {
                    "host": host,
                    "process": process,
                    "pid": pid,
                    "message": message
                }
            })

    except Exception as e:
        print(f"[ERROR] Linux log parsing failed: {e}")

    return events