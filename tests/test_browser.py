from extractors.browser_extractor import parse_chrome_history

events = parse_chrome_history("data/browser/History_copy")

for e in events[:10]:
    print(e)
