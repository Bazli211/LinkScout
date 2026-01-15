from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time

def run_ultimate_scout(url):
    print(f"🚀 Scout is investigating: {url}")
    
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    # Set a standard window size so the screenshot looks normal
    options.add_argument('--window-size=1920,1080') 
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get(url)
        print("🕒 Waiting for page to fully render...")
        time.sleep(5) # Give it extra time for images/scripts to load
        
        # --- NEW: Take the Polaroid ---
        screenshot_name = "scout_report.png"
        driver.save_screenshot(screenshot_name)
        print(f"📸 Polaroid taken! Saved as: {screenshot_name}")
        
        # --- Existing Analysis Logic ---
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        page_domain = urlparse(url).netloc
        password_found = bool(soup.find('input', {'type': 'password'}))
        
        print(f"🏠 Home Domain: {page_domain}")
        if password_found:
            print("⚠️ ALERT: Credential fields detected.")
            # Check form actions here as we did before...
            
    except Exception as e:
        print(f"❌ Scout Error: {e}")
    finally:
        driver.quit()

# Test it
run_ultimate_scout("https://www.wikipedia.org")