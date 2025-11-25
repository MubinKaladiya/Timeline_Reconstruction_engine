import sqlite3
from engine.utils_timestamps import chromium_time_to_dt

def parse_chrome_history(db_path, limit=5000):
    events = []
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        query = """
            SELECT urls.url, urls.title, visits.visit_time
            FROM urls
            JOIN visits ON urls.id = visits.url
            ORDER BY visits.visit_time ASC
            LIMIT ?
        """
        for row in cursor.execute(query,(limit,)):
                url, title, visit_time = row

                dt = chromium_time_to_dt(visit_time)

                events.append({
                     "ts": dt,
                     "source": "browser",
                     "type": "visit",
                     "details": {
                          "url": url,
                          "title": title
                     }
                })
    except Exception as e:
         print(f"[ERROR] Failed to parse Chrome history: {e}")

    finally:
         try:
              conn.close()
         except:
              pass
    return events
         
