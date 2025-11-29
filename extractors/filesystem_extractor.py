import os
from datetime import datetime, timezone

def parse_filesystem(folder_path):
    events = []

    if not os.path.isdir(folder_path):
        return events
    
    for filename in os.listdir(folder_path):
        full = os.path.join(folder_path, filename)

        if not os.path.isfile(full):
            continue

        try:
            # Windows timestamps are UNIX seconds
            created = os.path.getctime(full)   # creation time
            modified = os.path.getmtime(full)  # modification
            accessed = os.path.getatime(full)  # last access

            # Convert to UTC datetime
            dt_created  = datetime.fromtimestamp(created, tz=timezone.utc)
            dt_modified = datetime.fromtimestamp(modified, tz=timezone.utc)
            dt_accessed = datetime.fromtimestamp(accessed, tz=timezone.utc)

            # Create THREE proper events
            events.append({
                "ts": dt_created,
                "source": "filesystem",
                "type": "created",
                "details": {
                    "path": full,
                    "filename": filename,
                }
            })

            events.append({
                "ts": dt_modified,
                "source": "filesystem",
                "type": "modified",
                "details": {
                    "path": full,
                    "filename": filename,
                }
            })

            events.append({
                "ts": dt_accessed,
                "source": "filesystem",
                "type": "accessed",
                "details": {
                    "path": full,
                    "filename": filename,
                }
            })

        except Exception as e:
            print("[FILE ERROR]", full, e)

    return events
