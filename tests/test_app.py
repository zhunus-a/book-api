import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.text == "OK"


def test_books(client):
    response = client.get("/books")

    assert response.status_code == 200

    books = response.get_json()

    assert len(books) >= 3
    assert books[0]["title"] == "Абай жолы"


def test_book_by_id(client):
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.get_json()["title"] == "Абай жолы"


def test_book_not_found(client):
    response = client.get("/books/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Book not found"}


def test_metrics(client):
    client.get("/healthz")
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "http_requests_total" in response.text


def test_search_by_title(client):
    response = client.get("/books", query_string={"title": "Абай жолы"})

    assert response.status_code == 200
    assert response.text == (
        'This book is "Абай жолы" and its author is Мұхтар Әуезов. '
        "The book was published in 1942"
    )


def test_search_ignores_case(client):
    response = client.get("/books", query_string={"title": "абай жолы"})

    assert response.status_code == 200
    assert "Мұхтар Әуезов" in response.text


def test_search_not_found(client):
    response = client.get("/books", query_string={"title": "No such book"})

    assert response.status_code == 404
