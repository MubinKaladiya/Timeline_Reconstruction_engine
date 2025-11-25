from datetime import datetime

def normalize_event(event):
    # Convert raw extractor output into a normalized event.

    src = event.get("source")
    e = {
        "ts": event["ts"],
        "source": src,
        "actor": None,
        "action": None,
        "severity": "info",
        "message": "",
        "raw": event
    }

    # WINDOWS LOGS

    if src == "windows_log":
        event_id = event.get("type")
        details = event.get('details', {})

        if event_id == "4624":
            e["action"] = "login_success"
            e["actor"] = details.get("TargetUserName")
            e["message"] = f"{e['actor']} logged in successfully."
            e["severity"] = "low"
        
        elif event_id =="4625":
            e["action"] = "login_failed"
            e["actor"] = details.get("TargetUserName")
            e["message"] = f"Failed login for {e['actor']}."
            e["severity"] = "medium"
        
        elif event_id == "4672":
            e["action"] = "privilege_assigned"
            e["actor"] = details.get("SubjectUserName")
            e["message"] = f"Special privileges assigned to {e['actor']}."
            e["severity"] = "high"

        else:
            e["action"] = f"win_event_{event_id}"
            e["message"] = f"Windows Event {event_id}"
    
    # LINUX LOGS

    elif src == "linux_log":
        process = event.get("type")
        message = event["details"].get("message", "")

        if "Failed password" in message:
            e["action"] = "ssh_failed"
            e["severity"] = "medium"

        elif "Accepted password" in message or "Accepted publickey" in message:
            e["action"] = "ssh_login"
            e["severity"] = "low"

        elif "sudo" in process:
            e["action"] = "sudo_command"
            e["severity"] = "medium"

        else:
            e["action"] = process

        e["actor"] = extract_actor_from_linux(message)
        e["message"] = message
    
    # CHAT

    elif src == "chat":
        e["action"] = "message"
        e["actor"] = event["details"].get("sender")
        e["message"] = event["details"].get("message")

    # BROWSER HISTORY

    elif src == "browser":
        e["action"] = "browser_visit"
        e["message"] = event["details"].get("url")
        e["actor"] = None

    # FILE SYSTEM

    elif src == "filesystem":
        e["action"] = event["details"]["event"]
        e["message"] = event["details"]["path"]

    # IMAGES

    elif src == "image":
        e["action"] = "image_taken"
        e["message"] = event["details"].get("filename")

    else:
        e["action"] = "unknown"

    return e

def extract_actor_from_linux(message: str):
    parts = message.split()
    for i, p in enumerate(parts):
        if p == "for" and i + 1 < len(parts):
            return parts[i + 1]
    return None