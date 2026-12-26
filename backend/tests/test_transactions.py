
def test_create_transaction(client):
    transaction_data = {
        "type": "income",
        "amount": 250000,
        "description": "Salary",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    response = client.post(
        "/transactions/",
        json=transaction_data
    )

    assert response.status_code == 200
    assert response.json()["type"] == "income"
    assert response.json()["amount"] == "250000.00"
    assert response.json()["currency"] == "COP"


def test_get_transactions(client):
    response = client.get("/transactions/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_transaction_negative_amount(client):
    transaction_data = {
        "type": "expense",
        "amount": -50000,
        "description": "Invalid expense",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    response = client.post(
        "/transactions/",
        json=transaction_data
    )

    assert response.status_code == 422


def test_create_transaction_unsupported_currency(client):
    transaction_data = {
        "type": "expense",
        "amount": 50000,
        "description": "Invalid currency",
        "transaction_date": "2026-12-26",
        "currency": "EUR"
    }

    response = client.post(
        "/transactions/",
        json=transaction_data
    )

    assert response.status_code == 422


def test_update_transaction(client):
    transaction_data = {
        "type": "income",
        "amount": 250000,
        "description": "Original salary",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    create_response = client.post(
        "/transactions/",
        json=transaction_data
    )

    transaction_id = create_response.json()["id"]

    updated_data = {
        "type": "income",
        "amount": 300000,
        "description": "Updated salary",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    response = client.put(
        f"/transactions/{transaction_id}",
        json=updated_data
    )

    assert response.status_code == 200
    assert response.json()["amount"] == "300000.00"
    assert response.json()["description"] == "Updated salary"


def test_update_transaction_not_found(client):
    transaction_data = {
        "type": "income",
        "amount": 100000,
        "description": "Test",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    response = client.put(
        "/transactions/9999",
        json=transaction_data
    )

    assert response.status_code == 404


def test_delete_transaction(client):
    transaction_data = {
        "type": "expense",
        "amount": 50000,
        "description": "Test expense",
        "transaction_date": "2026-12-26",
        "currency": "COP"
    }

    create_response = client.post(
        "/transactions/",
        json=transaction_data
    )

    transaction_id = create_response.json()["id"]

    response = client.delete(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Transaction deleted successfully"

    get_response = client.get("/transactions/")
    assert get_response.status_code == 200
    assert get_response.json() == []


def test_delete_transaction_not_found(client):
    response = client.delete("/transactions/9999")

    assert response.status_code == 404
