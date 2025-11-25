from datetime import datetime, timezone, timedelta
from dateutil import parser 

def to_utc(dt):
    if dt is None:
        return None
    if isinstance(dt, str):
        return parser.parse(dt).astimezone(timezone.utc)
    if isinstance(dt, datetime):
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    raise TypeError("Unsupported type for to_utc(): %s" % type(dt))

# Unix seconds -> datetime UTC
def unix_to_dt(ts):
    return datetime.fromtimestamp(float(ts), tz=timezone.utc)

# Unix milliseconds -> datetime UTC
def unix_ms_to_dt(ms):
    return datetime.fromtimestamp(float(ms)/1000.0, tz=timezone.utc)

# Chrome/Chromium/Webkit time ->
# Chrome stores microseconds since 1601-01-01 (UTC)
def chromium_time_to_dt(mircosecs):
    if mircosecs is None:
        return None
    try:
        microsecs = int(mircosecs)
    except:
        return None
    base = datetime(1601, 1, 1, tzinfo=timezone.utc)
    return base + timedelta(microseconds=microsecs)

# Windows FILETIME (100-ns intervals since 1601) -> datetime UTC
def filetime_to_dt(filetime):
    if filetime is None:
        return None
    try:
        ft = int(ft)
    except:
        return None
    # FILETIME for epoch 1970-01-01 in 100-ns intervals
    EPOCH_AS_FILETIME = 116444736000000000
    # convert 100-ns intervals to microseconds
    microseconds = (ft - EPOCH_AS_FILETIME) // 10
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=microseconds)

# EXIF DateTimeOriginal (format "YYYY:MM:DD HH:MM:SS") -> datetime UTC (assume naive -> UTC)
def exif_to_dt(exif_str):
    if exif_str is None:
        return None
    try:
        s = str(exif_str)
        s = s.replace(b"\x00".decode("utf-8"), "") if isinstance(s, bytes) else s
        parts = s.split(" ")
        if len(parts)>=2 and ":" in parts[0]:
            date_part = parts[0].replace(":", "-", 2)
            s2 = date_part + " " + " ".join(parts[1:])
        else:
            s2 = s
        dt = parser.parse(s2)
        
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt
    except Exception:
        try:
            return parser.parse(str(exif_str)).astimezone(timezone.utc)
        except Exception:
            return None


