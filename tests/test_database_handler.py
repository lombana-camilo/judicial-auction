"""Integration tests against a real Postgres. They write rows, so they only run when
RUN_DB_TESTS=1 and POSTGRES_* point at a throwaway database (CI starts one)."""

import os

import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1", reason="set RUN_DB_TESTS=1 with a throwaway database"
)


@pytest.fixture
def handler():
    from db.init_db import init_db
    from db.postgres import SessionLocal
    from helpers.database_handler import DatabaseHandler

    init_db()
    session = SessionLocal()
    yield DatabaseHandler(session)
    session.close()


def test_inserts_are_idempotent_so_spiders_can_rerun(handler):
    handler.insert_department("99", "TEST DEPARTMENT", "1")
    handler.insert_department("99", "TEST DEPARTMENT RENAMED", "1")

    rows = [d for d in handler.fetch_departments() if d.id_department == "99"]
    assert len(rows) == 1
    assert rows[0].name == "TEST DEPARTMENT RENAMED"


def test_only_active_municipalities_are_returned_when_asked(handler):
    from db.models.municipality_model import Municipality

    handler.insert_department("98", "TEST", "1")
    handler.insert_municipality("98001", "ACTIVE TOWN", "98")
    handler.insert_municipality("98002", "INACTIVE TOWN", "98")
    handler._session.query(Municipality).filter_by(id_municipality="98001").update({"active": True})
    handler._session.commit()

    active_ids = {m.id_municipality for m in handler.fetch_municipalities(only_active=True)}

    assert "98001" in active_ids
    assert "98002" not in active_ids


def test_court_codes_keep_their_leading_zeros(handler):
    from db.models.court_all_model import CourtAll

    handler.insert_department("97", "TEST", "1")
    handler.insert_municipality("97001", "TEST TOWN", "97")
    handler.insert_court_all("097001310300", "JUZGADO DE PRUEBA", "97001")

    court = handler._session.get(CourtAll, "097001310300")
    assert court is not None
    assert court.id_municipality == "97001"


def test_saving_the_same_remate_twice_keeps_one_row(handler):
    from datetime import date

    from db.models.remate_model import Remate

    def remate(title):
        return Remate(
            article_id="test-remate-1",
            title=title,
            publication_date=date(2026, 11, 27),
            court_id="257544189001",
            detail_url="https://example.test/remate",
        )

    handler.save_remate(remate("REMATES 2026"))
    handler.save_remate(remate("REMATES 2026 (updated)"))

    rows = handler._session.query(Remate).filter_by(article_id="test-remate-1").all()
    assert len(rows) == 1
    assert rows[0].title == "REMATES 2026 (updated)"
