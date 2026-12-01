"""The remates spider against a trimmed copy of a real listing page (tests/fixtures)."""

from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

from enums.publication_types import PublicationType
from helpers.clock import portal_today
from helpers.url_builder import URLBuilder
from scraper.spiders.fetch_remates_spider import RematesSpider

LISTING = "remates_listing.html"


def make_spider(fake_db, **kwargs):
    spider = RematesSpider(**kwargs)
    spider._db_handler = fake_db
    return spider


def listing_params(url):
    namespace = URLBuilder._NAMESPACE
    return {
        key.removeprefix(namespace): value[0]
        for key, value in parse_qs(urlsplit(url).query, keep_blank_values=True).items()
    }


def test_cards_become_remates_with_court_code_and_name_split(fake_db, html_response):
    spider = make_spider(fake_db)

    list(spider.parse_listing(html_response(LISTING), municipality_id="", page=2))

    first, second = fake_db.remates
    assert first.article_id == "286730859"
    assert first.title == "REMATES 2026"
    assert first.publication_date == date(2026, 11, 27)
    assert first.court_id == "257544189001"
    assert first.court_name == "JUZGADO 001 DE PEQUEÑAS CAUSAS Y COMPETENCIA MÚLTIPLE DE SOACHA"
    assert first.municipality == "SOACHA"
    assert first.department == "CUNDINAMARCA"
    assert "articleId=286730859" in first.detail_url
    assert second.article_id == "286726195"
    assert second.court_id == "500014003006"


def test_the_first_page_requests_every_other_page(fake_db, html_response):
    spider = make_spider(fake_db)

    requests = list(spider.parse_listing(html_response(LISTING), municipality_id="05001", page=1))

    # "Página 1 de 1.384": the dot is a thousands separator
    assert len(requests) == 1383
    assert listing_params(requests[0].url)["cur"] == "2"
    assert listing_params(requests[-1].url)["cur"] == "1384"
    assert {listing_params(r.url)["idMuni"] for r in requests} == {"05001"}


def test_later_pages_do_not_request_more_pages(fake_db, html_response):
    spider = make_spider(fake_db)

    requests = list(spider.parse_listing(html_response(LISTING), municipality_id="", page=5))

    assert requests == []


def test_date_window_ends_tomorrow_because_the_portal_end_date_is_exclusive(fake_db):
    spider = make_spider(fake_db, days="7")

    assert (spider.date_to - spider.date_from).days == 7
    assert spider.date_to == portal_today() + timedelta(days=1)


def test_listing_url_filters_by_type_dates_municipality_and_page():
    url = URLBuilder.listing_url(
        PublicationType.REMATES,
        date(2026, 11, 1),
        date(2026, 12, 1),
        page=3,
        municipality_id="05001",
    )
    params = listing_params(url)

    assert params["idStructure"] == "6098997"
    assert params["fechaInicio"] == "2026-11-01"
    assert params["fechaFin"] == "2026-12-01"
    assert params["idMuni"] == "05001"
    assert params["cur"] == "3"
    assert params["delta"] == str(URLBuilder.PAGE_SIZE)


def test_listing_url_without_municipality_covers_the_whole_country():
    url = URLBuilder.listing_url(PublicationType.REMATES, date(2026, 11, 1), date(2026, 12, 1))

    assert listing_params(url)["idMuni"] == ""
