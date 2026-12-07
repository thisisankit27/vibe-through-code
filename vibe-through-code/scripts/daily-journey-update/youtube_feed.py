import feedparser

CHANNEL_ID = "UCop7C-23lYcAEVbfCsLzZUw"

rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"

feed = feedparser.parse(rss_url)

latest = feed.entries[0]

print(latest.title)
print(latest.link)
print(latest.summary)