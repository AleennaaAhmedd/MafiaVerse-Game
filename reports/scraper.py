# reports/scraper.py
# MafiaVerse — Web Scraping (BeautifulSoup) Gaming/Tech news scrape 

import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
from utils.helpers import log_game_event

def scrape_tech_news() -> list:

    url = "https://news.ycombinator.com/"

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36"
            )
        }

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code != 200:
            return [{
                "title": "Could not fetch news",
                "link": "",
                "source": "Hacker News"
            }]

        soup = BeautifulSoup(response.text, "html.parser")

        # News items dhundho
        news_items = soup.find_all("span", class_="titleline")

        news_list = []
        for item in news_items[:10]:  # Top 10 news
            link_tag = item.find("a")
            if link_tag:
                news_list.append({
                    "title": link_tag.text.strip(),
                    "link": link_tag.get("href", ""),
                    "source": "Hacker News"
                })

        log_game_event(
            f"Scraped {len(news_list)} news items from Hacker News"
        )
        return news_list

    except Exception as e:
        log_game_event(f"Scraping error: {str(e)}")
        return [{
            "title": f"Scraping error: {str(e)}",
            "link": "",
            "source": "Error"
        }]

def scrape_books_for_demo() -> list:

    url = "http://books.toscrape.com/"

    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return []

        soup = BeautifulSoup(response.text, "html.parser")

        books = soup.find_all("article", class_="product_pod")

        book_list = []
        for book in books[:10]:
            title = book.h3.a["title"]
            price = book.find("p", class_="price_color").text
            book_list.append({
                "title": title,
                "price": price
            })

        log_game_event(f"Scraped {len(book_list)} books!")
        return book_list

    except Exception as e:
        log_game_event(f"Books scraping error: {str(e)}")
        return []

def save_news_to_csv() -> str:

    news = scrape_tech_news()

    if not news:
        return "No news scraped!"

    df = pd.DataFrame(news)

    filepath = "exports/latest_tech_news.csv"
    df.to_csv(filepath, index=False)

    log_game_event(f"News saved to {filepath}")
    return filepath