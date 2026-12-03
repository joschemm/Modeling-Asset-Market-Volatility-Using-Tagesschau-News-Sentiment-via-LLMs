from bs4 import BeautifulSoup #lets Python read and search through HTML
import requests #lets Python make web requests (like a browser visiting a URL)
import csv
from datetime import timedelta, datetime
import time 

BASE_URL = "https://www.tagesschau.de"

# --- Date setup --- now months instead of days
start = datetime(2020, 1, 1)
finish = datetime(2020, 12, 31)

# Build a list of all months instead of days
all_months = []
current = start
while current <= finish:
    all_months.append(current)
    current = current + timedelta(days=32)          # jump ~32 days to get to next month
    current = current.replace(day=1)                # snap back to the 1st of that month

total_months = len(all_months)
print(f"Scraping {total_months} months: {start} to {finish}")

results = []

for i, month in enumerate(all_months):
    date_str = month.strftime("%Y-%m-01")           # always the 1st of the month
    archive_url = f"{BASE_URL}/archiv?datum={date_str}"

    percent = round((i / total_months) * 100)
    print(f"[{percent}%] Month {i+1} of {total_months} — Scraping {date_str}...")

    # --- Pagination loop — keeps going until no "next" button ---
    page_number = 1
    while True:
        print(f"  Page {page_number}...")

        try:
            response = requests.get(archive_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        except:
            print(f" Could not load {archive_url}, skipping...")
            break

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.find_all("div", class_="teaser-right__teaserheadline")

        for article in articles:
            date_tag = article.find("div", class_="teaser-right__date")
            date_text = date_tag.text.strip() if date_tag else "No date found"

            headline_tag = article.find("span", class_="teaser-right__headline")
            title = headline_tag.text.strip() if headline_tag else "No title found"

            # First try finding <a> inside the container (Structure 1)
            link_tag = article.find("a", class_="teaser-right__link")
            
            # If not found, check if the container's parent is the <a> (Structure 2)
            if not link_tag:
                link_tag = article.find_parent("a", class_="teaser-right__link")

            if not link_tag:
                continue

            article_url = link_tag.get("href")
            if article_url.startswith("/"):
                article_url = BASE_URL + article_url

            if "podcast" in article_url:
                continue

            try:
                article_response = requests.get(article_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            except:
                print(f" Could not load {article_url}, skipping...")
                continue

            article_soup = BeautifulSoup(article_response.text, "html.parser")

            url_parts = article_url.split("/")
            topic = url_parts[3].capitalize() if len(url_parts) > 3 else "No topic found"
            if topic in ["Multimedia", "Wetter"]:
                continue

            shorttext_tag = article_soup.find("p", class_="article-head__shorttext")
            if shorttext_tag:
                strong = shorttext_tag.find("strong")
                shorttext = strong.text.strip() if strong else shorttext_tag.text.strip()
            else:
                shorttext = "No shorttext found"

            paragraphs = article_soup.find_all("p", class_="textabsatz")
            full_text = "\n".join([p.text.strip() for p in paragraphs])

            results.append({        
                "date": date_text,
                "topic": topic,
                "title": title,
                "shorttext": shorttext,
                "article": full_text,  
                "url": article_url
            })

            time.sleep(0.5)

        # --- Check for next page ---
        next_button = soup.find("li", class_="next")
        if not next_button:
            break  # no more pages, move to next month

        next_href = next_button.find("a").get("href")
        archive_url = BASE_URL + "/archiv" + next_href   # build full next page URL
        page_number += 1

    # Save after every month
    with open("tagesschau.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "topic", "title", "shorttext", "article", "url"])
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved {len(results)} articles so far...")
    if len(results) % 50 == 0:
        print(" Taking a longer break...")
        time.sleep(10)
print(f"\n Done! Scraped {len(results)} articles in total")
print("Saved to tagesschau.csv")
