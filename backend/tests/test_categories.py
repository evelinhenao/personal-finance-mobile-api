
def test_get_categories(client):
    response = client.get("/categories/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_category(client):
    response = client.post(
        "/categories/",
        json={
            "name": "Educación",
            "description": "Gastos relacionados con educación"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Educación"
    assert response.json()["description"] == "Gastos relacionados con educación"
    assert response.json()["is_default"] is False



def test_create_duplicate_category(client):
    category_data = {
        "name": "Educación",
        "description": "Gastos educativos"
    }

    first_response = client.post(
        "/categories/",
        json=category_data
    )

    second_response = client.post(
        "/categories/",
        json=category_data
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Category already exists"


def test_get_category_by_id(client):
    create_response = client.post(
        "/categories/",
        json={
            "name": "Transporte",
            "description": "Gastos de transporte"
        }
    )

    category_id = create_response.json()["id"]

    response = client.get(
        f"/categories/{category_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == category_id
    assert response.json()["name"] == "Transporte"



def test_get_category_not_found(client):
    response = client.get("/categories/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"



def test_update_category(client):
    create_response = client.post(
        "/categories/",
        json={
            "name": "Compras",
            "description": "Compras generales"
        }
    )

    category_id = create_response.json()["id"]

    update_response = client.put(
        f"/categories/{category_id}",
        json={
            "name": "Compras del hogar",
            "description": "Productos para el hogar"
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["id"] == category_id
    assert update_response.json()["name"] == "Compras del hogar"
    assert update_response.json()["description"] == "Productos para el hogar"



def test_update_category_not_found(client):
    response = client.put(
        "/categories/9999",
        json={
            "name": "Nueva categoría",
            "description": "Descripción de prueba"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"



def test_update_category_duplicate_name(client):
    first_category = client.post(
        "/categories/",
        json={
            "name": "Salud",
            "description": "Gastos médicos"
        }
    )

    second_category = client.post(
        "/categories/",
        json={
            "name": "Educación",
            "description": "Gastos educativos"
        }
    )

    second_id = second_category.json()["id"]

    response = client.put(
        f"/categories/{second_id}",
        json={
            "name": "Salud",
            "description": "Nueva descripción"
        }
    )

    assert first_category.status_code == 200
    assert second_category.status_code == 200
    assert response.status_code == 409
    assert response.json()["detail"] == "Category name already exists"



def test_delete_category(client):
    create_response = client.post(
        "/categories/",
        json={
            "name": "Mascotas",
            "description": "Gastos de mascotas"
        }
    )

    category_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/categories/{category_id}"
    )

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Category deleted successfully"
    assert delete_response.json()["id"] == category_id

    get_response = client.get(
        f"/categories/{category_id}"
    )

    assert get_response.status_code == 404



def test_delete_category_with_transactions(client):
    category_response = client.post(
        "/categories/",
        json={
            "name": "Transporte",
            "description": "Gastos de transporte"
        }
    )

    category_id = category_response.json()["id"]

    transaction_response = client.post(
        "/transactions/",
        json={
            "type": "expense",
            "amount": 25000,
            "description": "Pasajes",
            "transaction_date": "2026-12-26",
            "currency": "COP",
            "category_id": category_id
        }
    )

    assert transaction_response.status_code == 200

    delete_response = client.delete(
        f"/categories/{category_id}"
    )

    assert delete_response.status_code == 409
    assert delete_response.json()["detail"] == (
        "Cannot delete category because it has associated transactions"
    )
