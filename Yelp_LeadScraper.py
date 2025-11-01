from selenium import webdriver
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import pandas as pd
import requests
from bs4 import BeautifulSoup
from seleniumbase import SB
import random

all_links = []

with SB(uc=True, test=True) as sb:
    url = "https://www.yelp.com/"
    sb.uc_open_with_reconnect(url, 4)
    #sb.uc_gui_click_captcha()

    # Type search keyword
    sb.wait_for_element('//input[@id="search_description"]', timeout=10)
    sb.type('//input[@id="search_description"]', 'dentists')

    # Click search
    sb.wait_for_element('//button[@type="submit"]', timeout=10)
    sb.click('//button[@type="submit"]')
    sb.sleep(7)

    while True:
        # Extract business links
        business_elements = sb.find_elements(
            '//div[@class="businessName__09f24__HG_pC y-css-mhg9c5"]/h3/a'
        )

        for elem in business_elements:
            href = elem.get_attribute("href")
            if href and href not in all_links:
                all_links.append(href)

        print(f"Collected {len(all_links)} links so far...")

        # XPath for next button
        next_button_xpath = '//button[@class="pagination-button__09f24__kbFYf y-css-1roxdez"]'

        try:
            # Check if next button is present
            next_button = sb.find_element(next_button_xpath)

            # Check if disabled
            if next_button.get_attribute("disabled"):
                print("Next button is disabled. Reached last page.")
                break

            # Click the button using the XPath string
            sb.click(next_button_xpath)
            sb.sleep(3)

        except Exception as e:
            print("No next button found or error occurred:", e)
            break

# Save to text file
with open("yelp_dentist_links.txt", "w", encoding="utf-8") as file:
    for link in all_links:
        file.write(link + "\n")

#=========================================================================

with open("yelp_dentist_links.txt", "r", encoding="utf-8") as f:
    links = [line.strip() for line in f if line.strip()]

links = links[:10]
seen_businesses = set()

# Empty list to store all results
data = []

with SB(uc=True, test=True) as sb:
    for idx, link in enumerate(links, start=1):
        print(f"🔗 Visiting {idx}/{len(links)}: {link}")
        sb.get(link)
        time.sleep(random.uniform(2.5, 5))

        time.sleep(random.uniform(0.5, 1.5))

        try:
            error_element = sb.find_element('//section[@class="page-content"]/div/h1')
            if error_element.text.strip() == "This page is not available":
                print("🚫 Skipping: Page not available")
                continue
        except:
            pass  # Error element not found, which means page is OK


        # Initialize empty fields
        title = phone = rating = address = ""

        # Try to extract each field, fallback to empty string
        try:
            title = sb.find_element('//div[@class=" y-css-74ugvt"]/h1').text
        except:
            try:
                # ✅ Try fallback XPath
                title = sb.find_element('//h1[@class="y-css-olzveb"]').text
            except:
                title = ""
        time.sleep(random.uniform(0.5, 1.2))

        try:
            phone = sb.find_element(
                '//div[@class="y-css-4cg16w"][2]/div/div/p[2]'
            ).text
        except:
            pass
        time.sleep(random.uniform(0.5, 1.2))

        try:
            rating = sb.find_element(
                '//div[@class="arrange__09f24__LDfbs gutter-1-5__09f24__vMtpw vertical-align-middle__09f24__zU9sE y-css-1pnalxe"]/div[2]/span[1]'
            ).text
        except:
            pass
        time.sleep(random.uniform(0.5, 1.2))

        try:
            address = sb.find_element(
                '//div[@class="y-css-y8tdj8"]/div[3]/div/div/p[2]'
            ).text
        except:
            pass
        time.sleep(random.uniform(0.5, 1.2))

        # 🧠 Identity key for deduplication
        identity_key = (title.strip(), phone.strip(), address.strip())

        if identity_key not in seen_businesses:
            seen_businesses.add(identity_key)
            data.append({
                "Title": title,
                "Phone": phone,
                "Rating": rating,
                "Address": address,
                "Link": link,
            })
            print("✅ Added:", title)
        else:
            print("🔁 Duplicate business found. Skipping.")

# Create pandas DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv("yelp_dentists_data.csv", index=False, encoding="utf-8-sig")

print(f"✅ Done! Data from {len(df)} profiles saved to yelp_dentists_data.csv")








