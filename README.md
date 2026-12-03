# Expense Tracker

This is a simple web app to track your daily spending.
You can add categories, save your expenses, edit or delete them, and see your monthly total.

---

## What You Can Do

- **Add Categories:** Create categories like `Food`, `Travel`, or `Bills`.
- **Delete Categories:** Delete a category if no expense uses it.
- **Add Expenses:** Save an expense with a title, amount, date, category, and an optional note.
- **Edit or Delete Expenses:** Change any detail of an expense or remove it.
- **Filter Expenses:** Search expenses by start date, end date, or category.
- **Pagination:** View expenses page by page (10, 20, or 50 items per page).
- **See Summaries:**
  - Total money spent in a selected month (`YYYY-MM`).
  - Total money spent in each category.

---

## Tools Used

- **Backend:** FastAPI (Python)
- **Database:** SQLite with SQLAlchemy
- **Validation:** Pydantic
- **Frontend:** HTML, CSS, and JavaScript
- **Testing:** Pytest

---

## Project Structure

```text
expense_tracker/
├── app/
│   ├── main.py              # Starts FastAPI, connects routes, and serves the frontend
│   ├── database.py          # Connects to the SQLite database (expenses.db)
│   ├── models.py            # Database tables: Category and Expense
│   ├── schemas.py           # Checks input and output data formats
│   ├── routers/
│   │   ├── categories.py    # API routes for categories
│   │   ├── expenses.py      # API routes for expenses
│   │   └── summary.py       # API routes for monthly and category totals
│   └── crud/
│       ├── categories.py    # Database actions for categories
│       ├── expenses.py      # Database actions for expenses
│       └── summary.py       # Database math (SUM and GROUP BY) for summaries
├── frontend/
│   ├── index.html           # Main web page
│   ├── styles.css           # Simple page styling
│   └── app.js               # Sends requests to the API and updates the page
├── tests/
│   ├── conftest.py          # Creates a clean temporary database for tests
│   └── test_expense.py      # 12 automated tests for the API
├── pytest.ini               # Pytest settings
└── requirements.txt         # Needed Python packages
```

---

## How It Works

1. You open the web page in your browser (`http://127.0.0.1:8000`).
2. `app/main.py` sends `frontend/index.html` to your browser.
3. When you add or filter an expense, `frontend/app.js` sends a `fetch` request to the FastAPI backend.
4. The **router** (`app/routers/`) receives the request and uses **Pydantic** (`app/schemas.py`) to check the data. For example, the amount must be bigger than `0`.
5. The **CRUD** file (`app/crud/`) saves, reads, updates, or deletes the data in SQLite (`expenses.db`) using **SQLAlchemy**.
6. The backend sends JSON data back, and `app.js` updates the table and summary on your screen.

---

## How to Run the App

1. Open the project folder in your terminal:
   ```bash
   cd expense_tracker
   ```

2. Create and activate a virtual environment (if you do not have one yet):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Open your browser:
   - **App UI:** `http://127.0.0.1:8000`
   - **API Docs (Swagger):** `http://127.0.0.1:8000/docs`

---

## How to Run Tests

Run this command inside the `expense_tracker` folder:

```bash
pytest
```

The tests use an in-memory SQLite database (`tests/conftest.py`), so they do not change your real `expenses.db` data.

---

## API Endpoints

### Categories
- `GET /categories` — Get all categories
- `POST /categories` — Create a new category
- `DELETE /categories/{category_id}` — Delete a category (only if no expense uses it)

### Expenses
- `GET /expenses` — List expenses (supports `start_date`, `end_date`, `category_id`, `page`, `page_size`)
- `POST /expenses` — Create a new expense
- `GET /expenses/{expense_id}` — Get one expense by ID
- `PATCH /expenses/{expense_id}` — Update part of an expense
- `DELETE /expenses/{expense_id}` — Delete an expense

### Summary
- `GET /summary/monthly?month=YYYY-MM` — Get total spending for one month
- `GET /summary/by-category` — Get total spending per category (supports `start_date` and `end_date`)
