from flask import Flask, render_template
import feedparser
import requests
import time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

app = Flask(__name__)

games = [
    {"name": "Grand Theft Auto VI", "tag": "Главная игра", "genre": "Экшен • Открытый мир", "platform": "PS5 / Xbox Series X|S", "description": "Исследуй современный Вайс-Сити вместе с Джейсоном и Люсией.", "image": "https://images.unsplash.com/photo-1511512578047-dfb367046420?auto=format&fit=crop&w=1200&q=85"},
    {"name": "Forza Horizon 5", "tag": "Гонки", "genre": "Гонки • Открытый мир", "platform": "PC / Xbox / PS5", "description": "Большой фестиваль скорости в красочной Мексике.", "image": "https://images.unsplash.com/photo-1504213948634-9e7f3b3d7f5b?auto=format&fit=crop&w=900&q=85"},
    {"name": "Minecraft", "tag": "Песочница", "genre": "Выживание • Строительство", "platform": "PC / Консоли / Мобильные", "description": "Строй собственный мир и отправляйся в приключения.", "image": "https://images.unsplash.com/photo-1607513746994-51f730a44832?auto=format&fit=crop&w=900&q=85"},
    {"name": "Cyberpunk 2077", "tag": "RPG", "genre": "RPG • Фантастика", "platform": "PC / PS5 / Xbox", "description": "Погрузись в неоновый мегаполис Найт-Сити.", "image": "https://images.unsplash.com/photo-1519608487953-e999c86e7455?auto=format&fit=crop&w=900&q=85"},
    {"name": "The Witcher 3", "tag": "Приключения", "genre": "RPG • Фэнтези", "platform": "PC / Консоли", "description": "Большое фэнтезийное приключение Геральта из Ривии.", "image": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=900&q=85"},
    {"name": "BeamNG.drive", "tag": "Симулятор", "genre": "Автосимулятор", "platform": "PC", "description": "Реалистичная физика автомобилей и открытые локации.", "image": "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=900&q=85"},
]

# RSS-ленты игровых изданий. Сайт показывает заголовки и ведёт на оригинальные статьи.
RSS_FEEDS = [
    ("IGN", "https://www.ign.com/rss/v2/articles/feed"),
    ("PC Gamer", "https://www.pcgamer.com/rss/"),
    ("Rock Paper Shotgun", "https://www.rockpapershotgun.com/feed"),
]

_news_cache = {"time": 0, "items": []}
CACHE_SECONDS = 600  # обновлять новости не чаще одного раза в 10 минут


def clean_summary(value):
    """Убирает HTML-разметку из краткого описания RSS."""
    import re
    from html import unescape
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = unescape(value)
    return " ".join(value.split())[:260]


def load_news():
    now = time.time()
    if _news_cache["items"] and now - _news_cache["time"] < CACHE_SECONDS:
        return _news_cache["items"], None

    items = []
    errors = []

    for source, feed_url in RSS_FEEDS:
        try:
            response = requests.get(
                feed_url,
                headers={"User-Agent": "NEXPLAY gaming news reader/1.0"},
                timeout=8,
            )
            response.raise_for_status()
            parsed = feedparser.parse(response.content)

            if not parsed.entries:
                errors.append(source)
                continue

            for entry in parsed.entries[:10]:
                link = entry.get("link", "")
                title = clean_summary(entry.get("title", "Без названия"))
                summary = clean_summary(entry.get("summary", entry.get("description", "")))
                published = entry.get("published", entry.get("updated", ""))
                date_label = "Дата не указана"

                if published:
                    try:
                        dt = parsedate_to_datetime(published)
                        date_label = dt.astimezone().strftime("%d.%m.%Y")
                    except (TypeError, ValueError, OverflowError):
                        date_label = published[:40]

                if title and link:
                    items.append({
                        "source": source,
                        "title": title,
                        "description": summary or "Открой статью, чтобы прочитать подробности.",
                        "date": date_label,
                        "url": link,
                    })
        except (requests.RequestException, ValueError) as error:
            print(f"Не удалось загрузить RSS {source}: {error}")
            errors.append(source)

    # Сначала новые публикации, если RSS содержит дату.
    items = items[:30]
    if items:
        _news_cache["items"] = items
        _news_cache["time"] = now
        return items, ("Не удалось загрузить некоторые ленты: " + ", ".join(errors)) if errors else None

    # Если интернет-ленты временно недоступны, показываем сохранённую копию.
    if _news_cache["items"]:
        return _news_cache["items"], "Сейчас RSS-источники недоступны. Показаны последние успешно загруженные новости."

    return [], "Не получилось загрузить новости. Проверь подключение к интернету и попробуй обновить страницу."


@app.route("/")
def home():
    news, news_error = load_news()
    return render_template("index.html", games=games, news=news, news_error=news_error)


if __name__ == "__main__":
    app.run(debug=True)
