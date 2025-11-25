from extractors.filesystem_extractor import parse_filesystem

events = parse_filesystem("data/filesystem")

print("Total filesystem events:", len(events))
for e in events[:10]:
    print(e)
