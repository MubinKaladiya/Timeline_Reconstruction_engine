import argparse
import os
import json
from engine.merger import merge_events
from extractors.browser_extractor import parse_chrome_history
from extractors.chat_extractor import parse_whatsapp
from extractors.image_extractor import parse_images
from extractors.filesystem_extractor import parse_filesystem
from extractors.logs_extractor import parse_windows_log, parse_linux_log
from datetime import datetime

def run_extractors(base_path):
    print("[*] Starting extraction...")

    all_events = []

    # Browser
    chrome_path = os.path.join(base_path, "browser/history.db")
    if os.path.exists(chrome_path):
        print("[*] Extracting Chrome history...")
        events = parse_chrome_history(chrome_path)
        all_events.extend(events)
        print(f"    [+] {len(events)} browser events")
    
    # Chat
    chat_path = os.path.join(base_path, "chats/whatsapp.txt")
    if os.path.exists(chat_path):
        print("[*] Extracting WhatsApp chats...")
        events = parse_whatsapp(chat_path)
        all_events.extend(events)
        print(f"    [+] {len(events)} chat events")

    # Images
    img_dir = os.path.join(base_path, "images")
    if os.path.isdir(img_dir):
        print("[*] Extracting EXIF image metadata...")
        events = parse_images(img_dir)  # ✔ correct: pass folder, NOT file
        all_events.extend(events)
        print(f"    [+] {len(events)} image events")
    
    # File System
    fs_dir = os.path.join(base_path, "files")
    if os.path.isdir(fs_dir):
        print("[*] Extracting filesystem timestamps...")
        events = parse_filesystem(fs_dir)
        all_events.extend(events)
        print(f"    [+] {len(events)} filesystem events")

    # Windows logs
    win_log_path = os.path.join(base_path, "logs/windows/security.xml")
    if os.path.exists(win_log_path):
        print("[*] Extracting Windows security logs...")
        events = parse_windows_log(win_log_path)
        all_events.extend(events)
        print(f"    [+] {len(events)} windows log events")

    # Linux logs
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

    print(f"[✓] Exported JSON timeline → {output_path}")

def export_text(events, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        for e in events:
            f.write(f"{e['ts']} | {e['action']} | {e.get('actor')} | {e['source']} | {e['message']}\n")
    print(f"[✓] Exported text timeline → {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Digital Forensics Timeline Engine")
    parser.add_argument("--input", required=True, help="Path to base evidence folder")
    parser.add_argument("--output", default="output", help="Output folder")
    args = parser.parse_args()

    # Create output folder if missing
    if not os.path.exists(args.output):
        os.makedirs(args.output)

    # Extract raw events
    raw_events = run_extractors(args.input)

    print("[*] Merging + normalizing events...")
    timeline = merge_events(raw_events)

    print(f"[✓] Total unified timeline events: {len(timeline)}")

    # Build output file paths
    json_path = os.path.join(args.output, "timeline.json")
    text_path = os.path.join(args.output, "timeline.txt")

    # Export
    export_json(timeline, json_path)
    export_text(timeline, text_path)


if __name__ == "__main__":
    main()