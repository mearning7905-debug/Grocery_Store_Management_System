# python_projects_grocery_webapp
In this python project, we will build a grocery store management application. It is a 3-tier application:
1. Front end: UI written in HTML/CSS/Javascript/Bootstrap (`ui/`)
2. Backend: Python and Flask (`backend/`)
3. Database: SQLite by default (zero-config, auto-initialized at `backend/grocery_store.db`) or MySQL (`database/schema_mysql.sql`)

![](homepage.JPG)

### Installation & Running

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python backend/server.py
```

3. Open your browser at [http://127.0.0.1:5000](http://127.0.0.1:5000).

*(Optional) To use MySQL instead of SQLite, copy `.env.example` to `.env`, set `DB_ENGINE=mysql` with your MySQL credentials, and load `database/schema_mysql.sql`.*

### Features Implemented

1. **Products Module — Edit Product**: Edit button next to Delete lets you update existing product name, unit, and price.
2. **Products Module — Add New UOM**: "Add New UOM" modal and `/insertUOM` endpoint allow creating new units of measurement (e.g., `Cubic Meter`).
3. **Orders Module — Validation**: Validates customer name, item selection, positive quantity, and non-negative pricing on both client and server.
4. **Orders Module — Manual Total Recalculation**: Manually updating an item's total price recalculates the order grand total automatically.
5. **Orders Module — View Order Details**: "View" button on each order row opens a modal displaying the itemized breakdown of products, unit prices, quantities, and totals.

### Running Tests

```bash
pytest -v
```
