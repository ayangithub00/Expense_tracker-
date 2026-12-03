# Helper to create a category via API and return its ID.
def make_category(client, name="food"):
    return client.post("/categories", json={"name": name}).json()["id"]


# Helper to build a sample expense request payload.
def expense_body(category_id, amount=150):
    return {
        "title": "Lunch",
        "amount": amount,
        "expense_date": "2026-12-02",
        "category_id": category_id,
    }


# Verify creating a valid expense returns 201 and the saved title.
def test_create_expense(client):
    cat_id = make_category(client)
    response = client.post("/expenses", json=expense_body(cat_id))
    assert response.status_code == 201
    assert response.json()["title"] == "Lunch"


# Verify negative amounts are rejected with 422 validation error.
def test_negative_amount(client):
    cat_id = make_category(client)
    response = client.post("/expenses", json=expense_body(cat_id, amount=-5))
    assert response.status_code == 422


# Verify creating an expense with a non-existent category returns 404.
def test_invalid_category(client):
    response = client.post("/expenses", json=expense_body(999))
    assert response.status_code == 404


# Verify creating a category with a duplicate name returns 409 conflict.
def test_duplicate_category(client):
    client.post("/categories", json={"name": "food"})
    response = client.post("/categories", json={"name": "food"})
    assert response.status_code == 409


# Verify monthly summary returns the correct sum for a given month.
def test_monthly_summary(client):
    cat_id = make_category(client)
    client.post("/expenses", json=expense_body(cat_id, amount=150))
    response = client.get("/summary/monthly?month=2026-12")
    assert response.status_code == 200
    assert float(response.json()["total"]) == 150
    
# Helper to create an expense via API and return its ID.
def create_expense(client, cat_id, amount=150, date="2026-12-02", title="Lunch"):
    body = {
        "title": title,
        "amount": amount,
        "expense_date": date,
        "category_id": cat_id,
    }
    return client.post("/expenses", json=body).json()["id"]


# Verify listing expenses filtered by category_id returns only matching items.
def test_list_filter_by_category(client):
    food = make_category(client, "food")
    travel = make_category(client, "travel")
    create_expense(client, food)
    create_expense(client, travel)

    response = client.get(f"/expenses?category_id={food}")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category_id"] == food


# Verify listing expenses filtered by start_date and end_date returns only in-range items.
def test_list_filter_by_date_range(client):
    cat_id = make_category(client)
    create_expense(client, cat_id, date="2026-11-10")
    create_expense(client, cat_id, date="2026-12-10")

    response = client.get("/expenses?start_date=2026-12-01&end_date=2026-12-31")
    assert len(response.json()) == 1
    assert response.json()[0]["expense_date"] == "2026-12-10"


# Verify page and page_size parameters split expenses across pages.
def test_pagination(client):
    cat_id = make_category(client)
    for i in range(3):
        create_expense(client, cat_id, title=f"E{i}")

    response = client.get("/expenses?page=1&page_size=2")
    assert len(response.json()) == 2
    response = client.get("/expenses?page=2&page_size=2")
    assert len(response.json()) == 1


# Verify PATCH updates only provided fields and leaves other fields unchanged.
def test_patch_expense(client):
    cat_id = make_category(client)
    exp_id = create_expense(client, cat_id)

    response = client.patch(f"/expenses/{exp_id}", json={"title": "Dinner"})
    assert response.status_code == 200
    assert response.json()["title"] == "Dinner"
    assert float(response.json()["amount"]) == 150  # untouched


# Verify deleting an expense removes it so subsequent GET returns 404.
def test_delete_expense(client):
    cat_id = make_category(client)
    exp_id = create_expense(client, cat_id)

    assert client.delete(f"/expenses/{exp_id}").status_code == 204
    assert client.get(f"/expenses/{exp_id}").status_code == 404


# Verify deleting a category that still has expenses returns 409 conflict.
def test_delete_category_in_use(client):
    cat_id = make_category(client)
    create_expense(client, cat_id)

    assert client.delete(f"/categories/{cat_id}").status_code == 409


# Verify deleting an unused category returns 204 and missing ID returns 404.
def test_delete_empty_category(client):
    cat_id = make_category(client)
    assert client.delete(f"/categories/{cat_id}").status_code == 204
    assert client.delete("/categories/999").status_code == 404