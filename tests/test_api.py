from app import create_app


def test_health_ok():
    app = create_app()
    client = app.test_client()

    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_create_and_list_loans():
    app = create_app()
    client = app.test_client()

    payload = {
        "borrower_id": "usr_test_1",
        "amount": 1234.50,
        "currency": "INR",
        "term_months": 6,
        "interest_rate_apr": 24.0,
    }

    create_res = client.post("/api/loans", json=payload)
    assert create_res.status_code == 201
    created = create_res.get_json()
    assert created["borrower_id"] == payload["borrower_id"]
    assert created["currency"] == "INR"

    list_res = client.get("/api/loans")
    assert list_res.status_code == 200
    loans = list_res.get_json()
    assert isinstance(loans, list)
    assert len(loans) == 1
    assert loans[0]["id"] == created["id"]
