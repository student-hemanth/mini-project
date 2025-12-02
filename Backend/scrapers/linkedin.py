import time
import undetected_chromedriver as uc
from bs4 import BeautifulSoup

def scrape_linkedin(skill):
    keyword = skill.replace(" ", "%20")
    url = f"https://www.linkedin.com/jobs/search?keywords={keyword}%20intern"

    options = uc.ChromeOptions()
    options.add_argument("--headless=new")
    driver = uc.Chrome(options=options)

    driver.get(url)
    time.sleep(4)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()

    cards = soup.select(".base-card")
    internships = []

    for card in cards[:10]:
        try:
            title = card.select_one(".base-search-card__title").text.strip()
            company = card.select_one(".base-search-card__subtitle").text.strip()
            loc = card.select_one(".job-search-card__location").text.strip()
            link = card.find("a")["href"]

            internships.append({
                "title": title,
                "company": company,
                "location": loc,
                "stipend": "N/A",
                "duration": "N/A",
                "platform": "LinkedIn",
                "applyUrl": link,
                "skills": [skill]
            })
        except:
            pass

    return internships
