
from engine.utils_timestamps import chromium_time_to_dt, unix_to_dt, unix_ms_to_dt, exif_to_dt, filetime_to_dt
print("chromium example:", chromium_time_to_dt(13217414400000000))  # arbitrary microsecs
print("unix example:", unix_to_dt(1699990000))
print("unix ms example:", unix_ms_to_dt(1699990000000))
print("exif example:", exif_to_dt("2023:11:20 14:32:10"))
# sample FILETIME (example) - optional
print("filetime example:", filetime_to_dt(132174144000000000))
