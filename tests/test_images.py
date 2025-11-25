from extractors.image_extractor import parse_images

events = parse_images("data/images")

print("Total images parsed:", len(events))
for e in events[:5]:
    print(e)
