"""Scrapy settings. The portal is a public government service: crawl slowly and identifiably."""

BOT_NAME = "scraper"
SPIDER_MODULES = ["scraper.spiders"]
NEWSPIDER_MODULE = "scraper.spiders"

# Identify the crawler and how to reach its maintainer
USER_AGENT = "judicial-auction/0.1 (+https://github.com/lombana-camilo/judicial-auction)"
ROBOTSTXT_OBEY = True

# Politeness: few parallel requests per host, a small base delay, and AutoThrottle backing off
# further whenever the portal slows down. Failed requests are retried with Scrapy's defaults.
CONCURRENT_REQUESTS_PER_DOMAIN = 4
DOWNLOAD_DELAY = 0.5
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
RETRY_TIMES = 3

# Debug consoles that run arbitrary Python inside the crawler: not needed for a batch scraper
TELNETCONSOLE_ENABLED = False
REMOTE_CONTROL_ENABLED = False

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
