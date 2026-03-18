import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import matplotlib.pyplot as plt



def get_books():

    books = []

    for page in range(1, 6):

        print(f"Scraping page {page}...")

        url = f'https://books.toscrape.com/catalogue/page-{page}.html'
        response = requests.get(url)

        soup = BeautifulSoup(response.text, 'html.parser')

        book_boxes = soup.find_all('article', class_='product_pod')

        rating_map = {
            "One":1,
            "Two":2,
            "Three":3,
            "Four":4,
            "Five":5
        }

        for box in book_boxes:

            title = box.h3.a['title']
            price = box.find('p', class_='price_color').text
            availability = box.find('p', class_='instock availability').text.strip()
            rating = rating_map[box.p["class"][1]]
            link = "https://books.toscrape.com/catalogue/" + box.h3.a["href"]

            books.append({
                "title": title,
                "price": price,
                "availability": availability,
                "rating": rating,
                "url": link
            })

        time.sleep(0.5)

    df = pd.DataFrame(books)

    df["price"] = df["price"].str.replace(r"[^\d.]", "", regex=True).astype(float)

    df.to_csv("books.csv", index=False)


    print(df.head())
    print("Total books scraped:", len(df))
    print("Average price:", round(df["price"].mean(), 2))
    print("Most common rating:", df["rating"].mode()[0])


    return df



def create_portfolio_charts(df):
    import matplotlib.pyplot as plt

    plt.style.use('seaborn-v0_8-whitegrid')

    # -----------------------------
    # 1. Price Distribution
    # -----------------------------
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.hist(
        df['price'],
        bins=30,
        edgecolor='white',
        linewidth=1.2,
        color='#2a9d8f'
    )

    mean_price = df['price'].mean()

    ax.axvline(mean_price, linestyle='--', linewidth=2)
    ax.text(
        mean_price,
        ax.get_ylim()[1]*0.9,
        f'Avg: €{mean_price:.2f}',
        ha='right',
        fontsize=10
    )

    ax.set_title('Distribution of Book Prices', fontsize=16, weight='bold', pad=15)
    ax.set_xlabel('Price (€)')
    ax.set_ylabel('Number of Books')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('price_distribution.png', dpi=300)
    plt.close()


    # -----------------------------
    # 2. Rating Distribution
    # -----------------------------
    fig, ax = plt.subplots(figsize=(8, 5))

    rating_counts = df['rating'].value_counts().sort_index()

    rating_counts.plot(
        kind='bar',
        ax=ax,
        color='#2a9d8f',
        width=0.6
    )

    ax.set_title('Number of Books by Rating', fontsize=15, weight='bold', pad=10)
    ax.set_xlabel('Rating')
    ax.set_ylabel('Count')

    for i, v in enumerate(rating_counts):
        ax.text(i, v, str(v), ha='center', va='bottom', fontsize=10)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('rating_distribution.png', dpi=300)
    plt.close()


    # -----------------------------
    # 3. Price vs Rating (Scatter)
    # -----------------------------
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.scatter(
        df['rating'],
        df['price'],
        alpha=0.6,
        color='#2a9d8f'
    )

    ax.set_title('Price vs Rating Relationship', fontsize=15, weight='bold', pad=10)
    ax.set_xlabel('Rating')
    ax.set_ylabel('Price (€)')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('price_vs_rating.png', dpi=300)
    plt.close()

    print("Charts saved: price_distribution.png, rating_distribution.png, price_vs_rating.png")



df = get_books()
create_portfolio_charts(df)