from extractors.chat_extractor import parse_whatsapp

events = parse_whatsapp("data/chats/WhatsApp Chat with Aditya (Hostel).txt")

for e in events[:10]:
    print(e)
