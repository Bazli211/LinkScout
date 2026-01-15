import discord
from discord.ext import commands
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time
import os

TOKEN = os.getenv('DISCORD_SCOUT_TOKEN')

# --- DISCORD BOT SETUP ---
intents = discord.Intents.default()
intents.message_content = True 
bot = commands.Bot(command_prefix='!', intents=intents)

# --- SCOUT SETUP (Same as before) ---
def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def calculate_risk_score(url, soup):
    score = 0
    reasons = []
    
    # 1. Blacklist Check
    if os.path.exists("blacklist.txt"):
        with open("blacklist.txt", "r") as f:
            blacklist = [line.strip().lower() for line in f.readlines()]
            if urlparse(url).netloc.lower() in blacklist:
                score += 100
                reasons.append("🚨 Domain is Blacklisted")

    # 2. Password Field
    if soup.find('input', {'type': 'password'}):
        score += 40
        reasons.append("⚠️ Login form detected")

    # 3. Suspicious Files
    dangerous_exts = ['.exe', '.zip', '.scr', '.bat']
    for link in soup.find_all('a', href=True):
        if any(ext in link['href'].lower() for ext in dangerous_exts):
            score += 30
            reasons.append(f"⚠️ Suspicious file link: {link['href']}")
            break

    return score, reasons

# --- DISCORD BOT SETUP ---
intents = discord.Intents.default()
intents.message_content = True # Required to read your links
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ ScoutBot is online! Logged in as {bot.user}')

@bot.command(name='scan')
async def scan_link(ctx, url: str):
    # 1. Tell the user we are working
    await ctx.send(f"🕵️ **Scout is investigating:** {url}\nPlease wait...")

    driver = None
    try:
        # 2. Run the Scout Logic
        driver = setup_driver()
        driver.get(url)
        time.sleep(4) 

        # Take Screenshot
        domain_name = urlparse(url).netloc.replace(".", "_")
        screenshot_filename = f"scout_{domain_name}.png"
        driver.save_screenshot(screenshot_filename)
        
        # Analyze
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        score, reasons = calculate_risk_score(url, soup)
        
        # 3. Create the Discord Report
        risk_level = "🟢 SAFE"
        color = discord.Color.green()
        
        if score > 70: 
            risk_level = "🔴 DANGEROUS"
            color = discord.Color.red()
        elif score > 40: 
            risk_level = "🟡 SUSPICIOUS"
            color = discord.Color.orange()

        # Build the Embed Message (Pretty box)
        embed = discord.Embed(title="🛡️ Scout Mission Report", color=color)
        embed.add_field(name="Target", value=url, inline=False)
        embed.add_field(name="Risk Level", value=f"**{risk_level}** (Score: {score}/100)", inline=False)
        
        if reasons:
            embed.add_field(name="Red Flags", value="\n".join(reasons), inline=False)
        else:
            embed.add_field(name="Analysis", value="No obvious threats detected.", inline=False)

        # 4. Send Results + Screenshot back to Discord
        file = discord.File(screenshot_filename, filename="image.png")
        embed.set_image(url="attachment://image.png")
        
        await ctx.send(file=file, embed=embed)
        
        # Clean up local file
        os.remove(screenshot_filename)

    except Exception as e:
        await ctx.send(f"❌ Mission Failed: {e}")
    
    finally:
        if driver:
            driver.quit()

# --- RUN THE BOT ---
# PASTE YOUR TOKEN BELOW inside the quotes
bot.run('Token here')
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("❌ ERROR: TOKEN not found. Please set 'DISCORD_SCOUT_TOKEN' in your environment.")