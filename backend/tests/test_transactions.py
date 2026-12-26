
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



def test_filter_transactions_by_type(client):
    client.post(
        "/transactions/",
        json={
            "type": "income",
            "amount": 500000,
            "description": "Salario",
            "transaction_date": "2026-12-10",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 50000,
            "description": "Mercado",
            "transaction_date": "2026-12-11",
            "currency": "COP"
        }
    )

    response = client.get(
        "/transactions/",
        params={"type": "income"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["type"] == "income"
    assert response.json()[0]["description"] == "Salario"


def test_filter_transactions_by_currency(client):
    client.post(
        "/transactions/",
        json={
            "type": "income",
            "amount": 500000,
            "description": "Ingreso COP",
            "transaction_date": "2026-12-10",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 100,
            "description": "Expense USD",
            "transaction_date": "2026-12-11",
            "currency": "USD"
        }
    )

    response = client.get(
        "/transactions/",
        params={"currency": "USD"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["currency"] == "USD"
    assert response.json()[0]["description"] == "Expense USD"


def test_filter_transactions_by_date_range(client):
    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 50000,
            "description": "Gasto anterior",
            "transaction_date": "2026-12-01",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 30000,
            "description": "Gasto dentro del rango",
            "transaction_date": "2026-12-15",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 20000,
            "description": "Gasto posterior",
            "transaction_date": "2026-12-25",
            "currency": "COP"
        }
    )

    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-10",
            "end_date": "2026-12-20"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["description"] == "Gasto dentro del rango"


def test_filter_transactions_invalid_date_range(client):
    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-20",
            "end_date": "2026-12-10"
        }
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "start_date cannot be later than end_date"
    ) 

def test_get_financial_summary(client):
    client.post(
        "/transactions/",
        json={
            "type": "income",
            "amount": 1000000,
            "description": "Salario",
            "transaction_date": "2026-12-10",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 300000,
            "description": "Mercado",
            "transaction_date": "2026-12-11",
            "currency": "COP"
        }
    )

    response = client.get(
        "/transactions/summary",
        params={"currency": "COP"}
    )

    assert response.status_code == 200

    summary = response.json()["COP"]

    assert float(summary["total_income"]) == 1000000
    assert float(summary["total_expense"]) == 300000
    assert float(summary["balance"]) == 700000
    assert summary["transaction_count"] == 2

def test_get_monthly_summary(client):
    client.post(
        "/transactions/",
        json={
            "type": "income",
            "amount": 1000000,
            "description": "Salario diciembre",
            "transaction_date": "2026-12-10",
            "currency": "COP"
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 300000,
            "description": "Mercado diciembre",
            "transaction_date": "2026-12-15",
            "currency": "COP"
        }
    )

    response = client.get(
        "/transactions/monthly-summary",
        params={"year": 2026}
    )

    assert response.status_code == 200

    summary = response.json()["COP"]
    december = summary["2026-12"]

    assert float(december["total_income"]) == 1000000
    assert float(december["total_expense"]) == 300000
    assert float(december["balance"]) == 700000

def test_get_expenses_by_category(client):
    category_response = client.post(
        "/categories/",
        json={
            "name": "Alimentación",
            "description": "Gastos de comida"
        }
    )

    assert category_response.status_code == 200

    category_id = category_response.json()["id"]

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 100000,
            "description": "Mercado",
            "transaction_date": "2026-12-10",
            "currency": "COP",
            "category_id": category_id
        }
    )

    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 50000,
            "description": "Restaurante",
            "transaction_date": "2026-12-15",
            "currency": "COP",
            "category_id": category_id
        }
    )

    response = client.get(
        "/transactions/expenses-by-category",
        params={"currency": "COP"}
    )

    assert response.status_code == 200

    expenses = response.json()["COP"]

    assert len(expenses) == 1
    assert expenses[0]["category_name"] == "Alimentación"
    assert float(expenses[0]["total"]) == 150000
    assert expenses[0]["transaction_count"] == 2


def test_get_expenses_without_category(client):
    client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 25000,
            "description": "Gasto sin categoría",
            "transaction_date": "2026-12-20",
            "currency": "COP"
        }
    )

    response = client.get(
        "/transactions/expenses-by-category",
        params={"currency": "COP"}
    )

    assert response.status_code == 200

    expenses = response.json()["COP"]

    assert len(expenses) == 1
    assert expenses[0]["category_name"] == "Sin categoría"
    assert float(expenses[0]["total"]) == 25000
    assert expenses[0]["transaction_count"] == 1

def test_create_transaction_with_invalid_category(client):
    response = client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 50000,
            "description": "Gasto con categoría inexistente",
            "transaction_date": "2026-12-20",
            "currency": "COP",
            "category_id": 9999
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"


def test_update_transaction_with_invalid_category(client):
    create_response = client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 50000,
            "description": "Compra inicial",
            "transaction_date": "2026-12-20",
            "currency": "COP"
        }
    )

    transaction_id = create_response.json()["id"]

    response = client.put(
        f"/transactions/{transaction_id}",
        json={
            "type": "expense",
            "amount": 60000,
            "description": "Compra actualizada",
            "transaction_date": "2026-12-20",
            "currency": "COP",
            "category_id": 9999
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"