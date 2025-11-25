from extractors.logs_extractor import parse_linux_log

events = parse_linux_log("data/logs/linux/auth.log")
print(len(events))
for e in events[:10]:
    print(e)
