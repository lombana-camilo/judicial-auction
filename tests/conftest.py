from pathlib import Path

import pytest
from scrapy.http import HtmlResponse, TextResponse

FIXTURES = Path(__file__).parent / "fixtures"


class FakeDatabaseHandler:
    """Records the rows a spider would write, instead of touching Postgres."""

    def __init__(self):
        self.departments = []
        self.municipalities = []
        self.courts = []
        self.remates = []
        self.documents = []

    def insert_department(self, department_id, name, portal_id):
        self.departments.append((department_id, name, portal_id))

    def insert_municipality(self, municipality_id, name, department_id):
        self.municipalities.append((municipality_id, name, department_id))

    def insert_court_all(self, court_id, name, municipality_id):
        self.courts.append((court_id, name, municipality_id))

    def save_remate(self, remate):
        self.remates.append(remate)

    def save_remate_document(self, document):
        self.documents.append(document)

    def close(self):
        pass


@pytest.fixture
def encryption_key(monkeypatch):
    """A fresh key for each test, set the way the spiders read it."""
    from cryptography.fernet import Fernet

    key = Fernet.generate_key().decode()
    monkeypatch.setenv("DOCUMENTS_ENCRYPTION_KEYS", key)
    return key


@pytest.fixture
def fake_db():
    return FakeDatabaseHandler()


@pytest.fixture
def html_response():
    def _build(name, url="https://publicacionesprocesales.ramajudicial.gov.co/"):
        return HtmlResponse(url=url, body=(FIXTURES / name).read_bytes(), encoding="utf-8")

    return _build


@pytest.fixture
def json_response():
    def _build(name, url="https://publicacionesprocesales.ramajudicial.gov.co/filter"):
        return TextResponse(url=url, body=(FIXTURES / name).read_bytes(), encoding="utf-8")

    return _build
