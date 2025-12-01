import argparse
import os
import json
from engine.merger import merge_events
from extractors.browser_extractor import parse_chrome_history
from extractors.chat_extractor import parse_whatsapp
from extractors.image_extractor import parse_images
from extractors.filesystem_extractor import parse_filesystem
from extractors.logs_extractor import parse_windows_log, parse_linux_log
from datetime import datetime, timedelta, timezone

def parse_relative_time(s):
    """
    Convert 24h, 7d, 30m into a datetime threshold.
    Supported: h = hours, d = days, m = minutes
    """
    now = datetime.now(timezone.utc)

    if s.endswith("h"):
        hours = int(s[:-1])
        return now - timedelta(hours=hours)

    if s.endswith("d"):
        days = int(s[:-1])
        return now - timedelta(days=days)

    if s.endswith("m"):
        mins = int(s[:-1])
        return now - timedelta(minutes=mins)

    raise ValueError("Invalid --last value. Use 24h, 7d, 30m etc.")

def run_extractors(base_path, args):
    selected = {
        "browser": args.only_browser,
        "chats": args.only_chats,
        "images": args.only_images,
        "files": args.only_files,
        "windows": args.only_windows,
        "linux": args.only_linux
    }
    no_filter = not any(selected.values())

    print("[*] Starting extraction...")

    all_events = []

    # Browser
    if no_filter or selected["browser"]:
        chrome_path = os.path.join(base_path, "browser/History_copy")
        if os.path.exists(chrome_path):
            print("[*] Extracting Chrome history...")
            events = parse_chrome_history(chrome_path)
            all_events.extend(events)
            print(f"    [+] {len(events)} browser events")
    
    # Chat
    if no_filter or selected["chats"]:
        chat_path = os.path.join(base_path, "chats/whatsapp.txt")
        if os.path.exists(chat_path):
            print("[*] Extracting WhatsApp chats...")
            events = parse_whatsapp(chat_path)
            all_events.extend(events)
            print(f"    [+] {len(events)} chat events")

    # Images
    if no_filter or selected["images"]:
        img_dir = os.path.join(base_path, "images")
        if os.path.isdir(img_dir):
            print("[*] Extracting EXIF image metadata...")
            events = parse_images(img_dir)  # ✔ correct: pass folder, NOT file
            all_events.extend(events)
            print(f"    [+] {len(events)} image events")
    
    # File System
    if no_filter or selected["files"]:
        fs_dir = os.path.join(base_path, "filesystem")
        if os.path.isdir(fs_dir):
            print("[*] Extracting filesystem timestamps...")
            events = parse_filesystem(fs_dir)
            all_events.extend(events)
            print(f"    [+] {len(events)} filesystem events")

    # Windows logs
    if no_filter or selected["windows"]:
        win_log_path = os.path.join(base_path, "logs/windows/security.xml")
        if os.path.exists(win_log_path):
            print("[*] Extracting Windows security logs...")
            events = parse_windows_log(win_log_path)
            all_events.extend(events)
            print(f"    [+] {len(events)} windows log events")

    # Linux logs
    if no_filter or selected["linux"]:
        linux_log_path = os.path.join(base_path, "logs/linux/auth.log")
        if os.path.exists(linux_log_path):
            print("[*] Extracting Linux logs...")
            events = parse_linux_log(linux_log_path)
            all_events.extend(events)
            print(f"    [+] {len(events)} linux log events")

    return all_events

def export_json(events, output_path):
    def serializer(o):
        if isinstance(o, datetime):
            return o.isoformat()
        return o

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=4, default=serializer)

    print(f"[OK] Exported JSON timeline -> {output_path}")

def export_text(events, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        for e in events:
            f.write(f"{e['ts']} | {e['action']} | {e.get('actor')} | {e['source']} | {e['message']}\n")
    print(f"[OK] Exported text timeline -> {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Digital Forensics Timeline Engine")
    parser.add_argument("--input", required=True, help="Path to base evidence folder")
    parser.add_argument("--output", default="output", help="Output folder")
    parser.add_argument("--last", help="Get events from last X hours (e.g. 24h, 7d)")
    parser.add_argument("--from", dest="from_date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", help="End date (YYYY-MM-DD)")
    parser.add_argument("--only-browser", action="store_true", help="Include only browser history events")
    parser.add_argument("--only-chats", action="store_true", help="Include only chat messages")
    parser.add_argument("--only-images", action="store_true", help="Include only image metadata")
    parser.add_argument("--only-files", action="store_true", help="Include only filesystem events")
    parser.add_argument("--only-windows", action="store_true", help="Include only Windows logs")
    parser.add_argument("--only-linux", action="store_true", help="Include only Linux logs")

    args = parser.parse_args()

    # Create output folder if missing
    if not os.path.exists(args.output):
        os.makedirs(args.output)

    # Extract raw events
    raw_events = run_extractors(args.input, args)

    print("[*] Merging + normalizing events...")
    timeline = merge_events(raw_events)

    print("DEBUG: sample sources =", list({e["source"] for e in timeline})[:10])
    print("DEBUG: total events extracted =", len(timeline))


    # Time Filtering
    start_time = None
    end_time = None

    if args.last:
        start_time = parse_relative_time(args.last)

    if args.from_date:
        start_time = datetime.fromisoformat(args.from_date).replace(tzinfo=timezone.utc)

    if args.to_date:
        end_time = datetime.fromisoformat(args.to_date).replace(tzinfo=timezone.utc)

    if start_time or end_time:
        filtered = []
        for e in timeline:
            ts = e["ts"]
            if start_time and ts < start_time:
                continue
            if end_time and ts > end_time:
                continue

            filtered.append(e)
        print(f"[OK] Filtered events: {len(filtered)} out of {len(timeline)}")
        timeline = filtered

    # Source Filtering
    selected_sources = []

    if args.only_browser:
        selected_sources.append("browser")

    if args.only_chats:
        selected_sources.append("chat")

    if args.only_images:
        selected_sources.append("image")

    if args.only_files:
        selected_sources.append("filesystem")

    if args.only_windows:
        selected_sources.append("windows_log")

    if args.only_linux:
        selected_sources.append("linux_log")

    # If no filters selected → skip filtering
    if len(selected_sources) > 0:
        timeline = [e for e in timeline if e["source"] in selected_sources]


    print(f"[OK] Total unified timeline events: {len(timeline)}")

    # Build output file paths
    json_path = os.path.join(args.output, "timeline.json")
    text_path = os.path.join(args.output, "timeline.txt")

    # Export
    export_json(timeline, json_path)
    export_text(timeline, text_path)


if __name__ == "__main__":
    main()