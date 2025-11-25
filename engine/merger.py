from engine.normalizer import normalize_event

def merge_events(*event_lists):
    
    merged = []

    # 1. Flatten lists
    for lst in event_lists:
        for event in lst:
            try:
                norm = normalize_event(event)
                merged.append(norm)
            except Exception as e:
                print(f"[ERROR] Normalizing event failed: {e}")

    # 2. Sort by timestamp
    merged.sort(key=lambda e: e["ts"])

    return merged
