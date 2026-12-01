# 🛒 Grocery Store Management System

A web-based **Grocery Store Management System** designed to simplify daily store operations, manage products, and handle customer orders efficiently.

This project uses Python Flask for backend development, SQLite (zero-config default) or MySQL for database management, and HTML, CSS, JavaScript, and Bootstrap for the user interface.


## 📌 About the Project

The Grocery Store Management System is designed to make grocery store operations easier and more organized.

It provides a centralized platform to manage grocery products and customer orders while maintaining information in a database.

The application follows a **3-Tier Architecture**, separating the presentation layer, application logic, and database layer.

## ✨ Key Features

- **Product Management** – Add, edit, and delete grocery products and their details.
- **Order Management** – Create customer orders with client/server validation and inspect itemized order details.
- **Unit of Measurement (UOM)** – Manage and add custom product measurement units (e.g., `Cubic Meter`).
- **Price Calculation** – Automatically calculate item prices and order grand totals (including manual item total overrides).
- **Database Integration** – Zero-config SQLite out of the box or MySQL via `.env` (`database/schema_mysql.sql`).
- **User-Friendly Interface** – Simple and responsive interface using Bootstrap.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Backend web framework |
| SQLite / MySQL | Database management |
| HTML5 | Web page structure |
| CSS3 | Styling |
| JavaScript | Frontend functionality |
| Bootstrap | Responsive UI |
| MySQL Connector | Python-MySQL connectivity |

## 🏗️ Project Architecture

The application follows a three-tier architecture:

```text
        USER
          |
          ▼
   PRESENTATION LAYER
 HTML | CSS | JavaScript
       Bootstrap
          |
          ▼
    APPLICATION LAYER
       Python Flask
          |
          ▼
      DATA LAYER
    SQLite / MySQL
```

## 📂 Project Structure

```text
Grocery_Store_Management_System/
│
├── backend/
│   └── Python backend files (server.py, *_dao.py, sql_connection.py)
│
├── database/
│   └── schema_mysql.sql
│
├── ui/
│   └── HTML, CSS, JavaScript files
│
├── tests/
│   └── test_app.py
│
├── Dockerfile
├── Procfile
├── render.yaml
├── requirements.txt
├── homepage.JPG
├── .gitignore
└── README.md
```

## ⚙️ Installation & Running

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application locally:
   ```bash
   python backend/server.py
   ```
3. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

*(Optional) To use MySQL instead of SQLite, copy `.env.example` to `.env`, set `DB_ENGINE=mysql` with your credentials, and load `database/schema_mysql.sql`.*

### Running Tests

```bash
pytest -v
```

### Deployment

- **Render**: Includes `render.yaml` (`gunicorn backend.server:app --bind 0.0.0.0:$PORT --workers 2 --threads 4`, health check `/health`).
- **Railway / Heroku / Procfile hosts**: Uses `Procfile` and `requirements.txt`.
- **Docker**:
  ```bash
  docker build -t grocery-webapp .
  docker run -p 5000:5000 -v grocery_data:/app/data -e SQLITE_DB_PATH=/app/data/grocery_store.db grocery-webapp
  ```

## 📸 Application Preview

<img width="1342" height="811" alt="homepage" src="https://github.com/user-attachments/assets/2f1ad634-50f2-4c62-85c7-654d04e44872" />


## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Python backend development.
- Building web applications using Flask.
- Connecting Python applications with SQLite and MySQL.
- Performing database operations.
- Frontend development using HTML, CSS and JavaScript.
- Understanding three-tier application architecture.
- Integrating frontend and backend components.

## 🚀 Future Improvements

- Add user authentication and authorization.
- Implement product search and filtering.
- Add inventory and stock management.
- Generate sales reports and analytics.
- Improve dashboard design.
- Add order history and customer management.

## 👨‍💻 Developer

**Developed by:** Basopiya Charmy

**Project:** Grocery Store Management System

---

⭐ If you find this project interesting, consider giving the repository a star!
