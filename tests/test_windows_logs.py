from extractors.logs_extractor import parse_windows_log

events = parse_windows_log("data/logs/windows/security.xml")

print(len(events))
print(events[:10])
    