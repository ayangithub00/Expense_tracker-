def make_category(client, name="food"):
    return client.post("/categories", json={"name": name}).json()["id"]


def expense_body(category_id, amount=150):
    return {
        "title": "Lunch",
        "amount": amount,
        "expense_date": "2026-12-02",
        "category_id": category_id,
    }


def test_create_expense(client):
    cat_id = make_category(client)
    response = client.post("/expenses", json=expense_body(cat_id))
    assert response.status_code == 201
    assert response.json()["title"] == "Lunch"


def test_negative_amount(client):
    cat_id = make_category(client)
    response = client.post("/expenses", json=expense_body(cat_id, amount=-5))
    assert response.status_code == 422


def test_invalid_category(client):
    response = client.post("/expenses", json=expense_body(999))
    assert response.status_code == 404


def test_duplicate_category(client):
    client.post("/categories", json={"name": "food"})
    response = client.post("/categories", json={"name": "food"})
    assert response.status_code == 409


def test_monthly_summary(client):
    cat_id = make_category(client)
    client.post("/expenses", json=expense_body(cat_id, amount=150))
    response = client.get("/summary/monthly?month=2026-12")
    assert response.status_code == 200
    assert float(response.json()["total"]) == 150
    
def create_expense(client, cat_id, amount=150, date="2026-12-02", title="Lunch"):
    body = {
        "title": title,
        "amount": amount,
        "expense_date": date,
        "category_id": cat_id,
    }
    return client.post("/expenses", json=body).json()["id"]


def test_list_filter_by_category(client):
    food = make_category(client, "food")
    travel = make_category(client, "travel")
    create_expense(client, food)
    create_expense(client, travel)

    response = client.get(f"/expenses?category_id={food}")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category_id"] == food


def test_list_filter_by_date_range(client):
    cat_id = make_category(client)
    create_expense(client, cat_id, date="2026-11-10")
    create_expense(client, cat_id, date="2026-12-10")

    response = client.get("/expenses?start_date=2026-12-01&end_date=2026-12-31")
    assert len(response.json()) == 1
    assert response.json()[0]["expense_date"] == "2026-12-10"


def test_pagination(client):
    cat_id = make_category(client)
    for i in range(3):
        create_expense(client, cat_id, title=f"E{i}")

    response = client.get("/expenses?page=1&page_size=2")
    assert len(response.json()) == 2
    response = client.get("/expenses?page=2&page_size=2")
    assert len(response.json()) == 1


def test_patch_expense(client):
    cat_id = make_category(client)
    exp_id = create_expense(client, cat_id)

    response = client.patch(f"/expenses/{exp_id}", json={"title": "Dinner"})
    assert response.status_code == 200
    assert response.json()["title"] == "Dinner"
    assert float(response.json()["amount"]) == 150  # untouched


def test_delete_expense(client):
    cat_id = make_category(client)
    exp_id = create_expense(client, cat_id)

    assert client.delete(f"/expenses/{exp_id}").status_code == 204
    assert client.get(f"/expenses/{exp_id}").status_code == 404


def test_delete_category_in_use(client):
    cat_id = make_category(client)
    create_expense(client, cat_id)

    assert client.delete(f"/categories/{cat_id}").status_code == 409


def test_delete_empty_category(client):
    cat_id = make_category(client)
    assert client.delete(f"/categories/{cat_id}").status_code == 204
    assert client.delete("/categories/999").status_code == 404