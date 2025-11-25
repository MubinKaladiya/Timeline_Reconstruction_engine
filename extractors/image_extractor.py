import os
import exifread
from engine.utils_timestamps import exif_to_dt

def parse_images(folder_path):
    events = []

    for filename in os.listdir(folder_path):
        if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        filepath = os.path.join(folder_path, filename)

        try:
            with open(filepath, "rb") as f:
                tags = exifread.process_file(f, details=False)
            
            dt_str = str(tags.get("EXIF DateTimeOriginal"))
            camera = str(tags.get("Image Model"))
            gps_lat = str(tags.get("GPS GPSLatitude"))
            gps_lon = str(tags.get("GPS GPSLongitude"))

            dt = exif_to_dt(dt_str)

            events.append({
                "ts": dt,
                "source": "image",
                "type": "photo_taken",
                "details": {
                    "file": filename,
                    "camera": camera,
                    "gps_lat": gps_lat,
                    "gps_lon": gps_lon
                }
            })

        except Exception as e:
            print(f"[ERROR] Failed to parse {filename}: {e}")
    return events

