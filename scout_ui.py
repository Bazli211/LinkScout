from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time
import os

# --- 1. Risk Calculation Function ---
def calculate_risk_score(url, soup, driver):
    score = 0
    reasons = []

    # 🚩 FLAG 1: Check Blacklist
    if is_blacklisted(url):
        score += 100
        reasons.append("Domain is on the BLACKLIST")

    # 🚩 FLAG 2: Check for Password Fields
    if soup.find('input', {'type': 'password'}):
        score += 40
        reasons.append("Login form detected (Credential Harvester potential)")

    # 🚩 FLAG 3: Check for Mixed Content (HTTPS site loading HTTP)
    if url.startswith("https"):
        insecure_elements = soup.find_all(['img', 'script', 'form'], src=True) or soup.find_all(['img', 'script', 'form'], action=True)
        for el in insecure_elements:
            src = el.get('src') or el.get('action')
            if src and src.startswith("http:"):
                score += 20
                reasons.append("Mixed Content: Insecure HTTP element found on HTTPS page")
                break 

    # 🚩 FLAG 4: Suspicious File Extensions
    dangerous_exts = ['.exe', '.scr', '.zip', '.bat', '.dmg']
    all_links = soup.find_all('a', href=True)
    for link in all_links:
        if any(ext in link['href'].lower() for ext in dangerous_exts):
            score += 30
            reasons.append(f"Suspicious file link detected: {link['href']}")
            break

    return score, reasons

# --- 2. Report Generation Function ---
def generate_html_report(url, score, reasons, screenshot_path):
    # Determine color based on risk
    color = "green" if score < 40 else "orange" if score < 70 else "red"
    
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f4f4f4; }}
            .report-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }}
            .header {{ border-bottom: 2px solid #ddd; padding-bottom: 10px; }}
            .risk-badge {{ display: inline-block; padding: 10px 20px; color: white; background-color: {color}; border-radius: 5px; font-weight: bold; }}
            .screenshot {{ max-width: 100%; height: auto; border: 1px solid #ccc; margin-top: 20px; }}
            ul {{ line-items: 1.5; }}
        </style>
    </head>
    <body>
        <div class="report-card">
            <div class="header">
                <h1>🕵️ Scout Mission Report</h1>
                <p><strong>Analyzed URL:</strong> <a href="{url}">{url}</a></p>
            </div>
            
            <h2>Risk Assessment: <span class="risk-badge">{score}/100</span></h2>
            
            <h3>Red Flags Found:</h3>
            <ul>
                {"".join([f"<li>{r}</li>" for r in reasons]) if reasons else "<li>No significant threats detected.</li>"}
            </ul>

            <h3>Captured Evidence:</h3>
            <img src="{screenshot_path}" class="screenshot" alt="Website Screenshot">
            
            <p><small>Report generated on: {time.ctime()}</small></p>
        </div>
    </body>
    </html>
    """
    
    # Save the report
    with open("scout_report.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"📄 Final report generated: scout_report.html")

# --- 3. Blacklist Checker ---
def is_blacklisted(url):
    if not os.path.exists("blacklist.txt"):
        return False
    domain = urlparse(url).netloc.lower()
    
    with open("blacklist.txt", "r") as f:
        blacklisted_domains = [line.strip().lower() for line in f.readlines()]
    
    return domain in blacklisted_domains

# --- 4. Main Mission Logic (FIXED) ---
def run_scout_mission(url):
    print(f"\n--- 🕵️ NEW MISSION: {url} ---")
    
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--window-size=1920,1080') 
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get(url)
        time.sleep(4) 
        
        # 1. Take Screenshot
        domain_name = urlparse(url).netloc.replace(".", "_")
        screenshot_name = f"scout_{domain_name}.png"
        driver.save_screenshot(screenshot_name)
        print(f"📸 Screenshot saved as: {screenshot_name}")
        
        # 2. Parse HTML
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 3. Calculate Score (Now happening INSIDE the function)
        score, reasons = calculate_risk_score(url, soup, driver)
        print(f"📊 Risk Score Calculated: {score}/100")
        
        # 4. Generate Report (Now happening INSIDE the function)
        generate_html_report(url, score, reasons, screenshot_name)
            
    except Exception as e:
        print(f"❌ Mission Failed: {e}")
    finally:
        driver.quit() # Close driver only AFTER everything is done

# --- 5. Interactive Loop ---
print("🛡️ WELCOME TO SCOUT BOT v1.0")
print("Enter a URL to scan, or type 'exit' to quit.")

while True:
    user_url = input("\n🔗 Paste link here: ").strip()

    if user_url.lower() == 'exit':
        print("Scout returning to base. Goodbye!")
        break

    if is_blacklisted(user_url):
        print("🛑 STOP! This domain is on your BLACKLIST.")
        print("Mission aborted for safety.")
        continue
    
    if not user_url.startswith('http'):
        print("❗ Error: Please include 'http://' or 'https://' in the link.")
        continue
    
    # We just run the mission function, and it handles everything now
    run_scout_mission(user_url)