from urllib.parse import parse_qs, urlsplit

from enums.categories import Category
from helpers.url_builder import URLBuilder

NAMESPACE = URLBuilder._NAMESPACE


def query(url):
    # The portal's URL keeps a literal "cacheLevelPage?&" before our parameters.
    return parse_qs(urlsplit(url).query.split("cacheLevelPage?&", 1)[1])


def test_department_filter_url_carries_type_id_and_portal_id():
    params = query(URLBuilder.filter_url(Category.DEPARTAMENTO, "05", "178845807"))

    assert params[f"{NAMESPACE}tipoFiltro"] == ["departamento"]
    assert params[f"{NAMESPACE}idFiltro"] == ["05"]
    assert params[f"{NAMESPACE}id"] == ["178845807"]


def test_municipality_filter_url_defaults_the_portal_id_like_the_portal_does():
    params = query(URLBuilder.filter_url(Category.MUNICIPIO, "05266"))

    assert params[f"{NAMESPACE}tipoFiltro"] == ["municipio"]
    assert params[f"{NAMESPACE}idFiltro"] == ["05266"]
    assert params[f"{NAMESPACE}id"] == ["undefined"]


def test_filter_url_targets_the_resource_lifecycle():
    url = URLBuilder.filter_url(Category.MUNICIPIO, "05266")

    assert url.startswith("https://publicacionesprocesales.ramajudicial.gov.co:443/")
    assert "p_p_lifecycle=2" in url
