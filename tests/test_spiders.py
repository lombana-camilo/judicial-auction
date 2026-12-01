"""Parsers run against trimmed copies of real portal responses (tests/fixtures)."""

from scraper.spiders.fetch_courts_spider import CourtSpider
from scraper.spiders.fetch_departments_spider import DepartmentSpider
from scraper.spiders.fetch_municipalities import MunicipalitySpider


def make(spider_class, fake_db):
    spider = spider_class()
    spider._db_handler = fake_db
    return spider


def test_departments_keep_code_name_and_portal_id(fake_db, html_response):
    spider = make(DepartmentSpider, fake_db)

    spider.parse_departments(html_response("home.html"))

    assert fake_db.departments == [
        ("05", "ANTIOQUIA", "178845807"),
        ("08", "ATLÁNTICO", "178847290"),
        ("11", "BOGOTÁ", "178847780"),
    ]


def test_municipalities_skip_the_all_option_and_the_department_itself(fake_db, json_response):
    spider = make(MunicipalitySpider, fake_db)

    spider.parse_municipalities(json_response("department_05.json"), department_id="05")

    assert fake_db.municipalities == [
        ("05001", "MEDELLÍN", "05"),
        ("05002", "ABEJORRAL", "05"),
        ("05266", "ENVIGADO", "05"),  # trailing space trimmed
    ]


def test_courts_keep_leading_zeros_and_drop_the_code_prefix_from_the_name(fake_db, json_response):
    spider = make(CourtSpider, fake_db)

    spider.parse_courts(json_response("municipality_05266.json"), municipality_id="05266")

    assert fake_db.courts == [
        ("052663103001", "JUZGADO 001 CIVIL DEL CIRCUITO DE ENVIGADO", "05266"),
        ("052663105001", "JUZGADO 001 LABORAL DEL CIRCUITO DE ENVIGADO", "05266"),
    ]


def test_an_empty_response_writes_nothing(fake_db):
    from scrapy.http import TextResponse

    spider = make(CourtSpider, fake_db)
    empty = TextResponse(url="https://example.test", body=b'{"despachos": []}', encoding="utf-8")

    spider.parse_courts(empty, municipality_id="05266")

    assert fake_db.courts == []


def test_an_html_page_instead_of_json_is_logged_and_writes_nothing(fake_db, caplog):
    from scrapy.http import TextResponse

    spider = make(CourtSpider, fake_db)
    page = TextResponse(
        url="https://example.test/filter",
        body=b"<html><body>Sesion expirada</body></html>",
        headers={b"Content-Type": b"text/html"},
        encoding="utf-8",
    )

    spider.parse_courts(page, municipality_id="05266")

    assert fake_db.courts == []
    assert "Expected JSON" in caplog.text
