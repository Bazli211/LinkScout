# LinkScout
Built LinkScout, a Python-based Discord bot that uses Selenium to safely visit URLs, capture screenshots, and calculate a 'Risk Score' based on red flags like credential forms and mixed content. Built with Python, Selenium, BeautifulSoup, and Discord.py.

# 🕵️ Phishing Scout Bot

A Python-powered Discord bot designed to perform safe, automated analysis of suspicious URLs. 
This tool allows users to "scout" links from their mobile devices without risking their own hardware or credentials.



## 🌟 Features
- **Headless Analysis:** Uses Selenium to visit links in an isolated environment.
- **Visual Evidence:** Automatically captures and uploads a full-page screenshot.
- **Risk Scoring:** Calculates a threat level (0-100) based on:
    - 🚩 Detected Password Fields (Credential Harvesting)
    - 🚩 Mixed Content (HTTP on HTTPS pages)
    - 🚩 Suspicious File Extensions (.exe, .scr, etc.)
- **Domain Blacklisting:** Instantly flags known malicious domains.
- **Discord Integration:** Accessible from anywhere via a simple `!scan` command.

## 🛠️ Tech Stack
- **Language:** Python 3.11+
- **Automation:** Selenium WebDriver
- **Parsing:** BeautifulSoup4
- **Framework:** Discord.py
- **Environment:** Docker (Recommended for production isolation)

## 🚀 Installation & Setup
1. **Clone the Repo:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/phishing-scout-bot.git](https://github.com/YOUR_USERNAME/phishing-scout-bot.git)

2. Setup Virtual Environment:

Bash
python -m venv venv
source venv/bin/activate  # Or .\venv\Scripts\activate on Windows
pip install -r requirements.txt
Configure Secrets: Set an environment variable named DISCORD_SCOUT_TOKEN with your Discord Bot Token.

Run the Bot:

Bash
python main.py

📜 Disclaimer
This tool is for educational and personal security use only. Please exercise caution when interacting with suspicious links.
---

## 3. Creating the `requirements.txt`

In your terminal, run this command:
```powershell
pip freeze > requirements.txt
