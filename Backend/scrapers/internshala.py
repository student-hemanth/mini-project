from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

def scrape_internshala(skill):
    try:
        url = f"https://internshala.com/internships/keywords-{skill.replace(' ', '-')}"

        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")

        driver = webdriver.Chrome(options=options)
        driver.get(url)

        time.sleep(4)  # let React load

        cards = driver.find_elements(By.CSS_SELECTOR, ".individual_internship")

        results = []
        for c in cards[:6]:
            try:
                title = c.find_element(By.CSS_SELECTOR, ".profile").text
                company = c.find_element(By.CSS_SELECTOR, ".company_name").text
                location = c.find_element(By.CSS_SELECTOR, ".location_names").text
                stipend = c.find_element(By.CSS_SELECTOR, ".stipend").text
                duration = c.find_element(By.CSS_SELECTOR, ".item_body").text
                apply_link = c.find_element(By.CSS_SELECTOR, "a.view_detail_button").get_attribute("href")

                results.append({
                    "title": title,
                    "company": company,
                    "location": location,
                    "stipend": stipend,
                    "duration": duration,
                    "platform": "Internshala",
                    "applyUrl": apply_link
                })
            except:
                continue

        driver.quit()
        return results

    except Exception as e:
        print("Internshala scraper failed:", e)
        return []
