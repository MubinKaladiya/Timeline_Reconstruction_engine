import os
from datetime import datetime, timezone

def parse_filesystem(folder_path):
    events = []

    for root, dirs, files in os.walk(folder_path):
        for file in files:
            filepath = os.path.join(root, file)

            try:
                stats = os.stat(filepath)

                # Convert timestamps into datetime UTC
                created = datetime.fromtimestamp(stats.st_ctime, tz=timezone.utc)
                modified = datetime.fromtimestamp(stats.st_mtime, tz=timezone.utc)
                accessed = datetime.fromtimestamp(stats.st_atime, tz=timezone.utc)

                # CREATED event
                events.append({
                    "ts": created,
                    "source": "filesystem",
                    "type": "created",
                    "details": {
                        "file": file,
                        "path": filepath
                    }
                })

                # MODIFIED event
                events.append({
                    "ts": modified,
                    "source": "filesystem",
                    "type": "modified",
                    "details": {
                        "file": file,
                        "path": filepath
                    }
                })

                # ACCESSED event
                events.append({
                    "ts": accessed,
                    "source": "filesystem",
                    "type": "accessed",
                    "details": {
                        "file": file,
                        "path": filepath
                    }
                })

            except Exception as e:
                print(f"[ERROR] Filesystem parse failed for {filepath}: {e}")

    return events