# Digital Timeline Reconstruction Engine
A 'Digital Forensics Timeline Reconstruction Tool' that extracts, normalizes, and correlates evidence from multiple sources to rebuild a chronological activity timeline.

Supports:
- Browser history (Chrome)
- WhatsApp chat exports
- Image EXIF metadata
- Filesystem timestamps
- Windows Security Logs
- Linux System Logs
- Unified timeline merging

This tool provides investigators with a consolidated view of user activity across different devices and evidence sources.

#  Features

#  Evidence Extractors
| Source         | Extracts         | Details                                        |
|----------------|------------------|------------------------------------------------|
| Chrome History | URL visits       | Timestamp, URL, visit type                     |
| WhatsApp Chats | Messages         | Sender, message body, timestamp                |
| Image Metadata | EXIF             | GPS, datetime original, camera info            |
| Filesystem     | MAC Times        | Modified / Accessed / Created times            |
| Windows Logs   | Security Events  | Logon events, privilege escalation, audit logs |
| Linux Logs     | Linux system logs| SSH, sudo, kernel messages                     | 


# Installation

Clone the repository:

git clone https://github.com/MubinKaladiya/Timeline_Reconstruction_engine.git

cd Timeline_Reconstruction_engine

Install dependencies:
pip install -r requirements.txt


# Graphical User Interface (GUI)

A Tkinter-based GUI is included:

GUI Features:
    -Input folder selection
    -Output folder selection
    -Extractor toggles (browser/chat/images/files/windows/linux)
    -Date range selector
    -Event limit slider
    -Real-time console output
    -Run/Stop buttons

Start GUI:
python gui.py


# Command-Line Usage

Basic:
python main.py --input data/

With time filtering:
python main.py --input data/ --last 24h
python main.py --input data/ --from 2024-10-05 --to 2024-10-09

Source filtering:
python main.py --input data/ --only-browser
python main.py --input data/ --only-chats --only-images

Custom output folder:
python main.py --input data/ --output evidence_output/


📌 Example Use Cases
# Digital Forensics
    -Investigate a suspect’s activity timeline
    -Correlate browser + chat + filesystem events
    -Identify suspicious activity windows

# Incident Response
    -Detect unauthorized logins
    -Reconstruct attack paths
    -Analyze privilege escalation

# Malware Analysis
    -Correlate process creation with file timestamps
    -Find suspicious downloads & execution

# Personal OSINT
    -Analyze your own device activity across apps


🚀 Coming Soon (Future Enhancements)
    -PDF Report Generator
    -Event Heatmap Graph
    -Windows Registry & Prefetch extractor
    -Chrome cookies + downloads + search terms
    -Android SMS XML extractor

📝 License
MIT License — Free for personal and commercial use.

💬 Contact
If you want help improving this tool or adding more forensic modules:
contact: GitHub profile-MubinKaladiya
