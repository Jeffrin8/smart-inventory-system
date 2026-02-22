# Smart Inventory Monitoring & Alert System

A complete, production-ready, beginner-friendly inventory monitoring system built with Python, Flask, and SQLite. This project is ideal for a college final-year submission.

## Features

- **Role-Based Access Control**: Separate views and permissions for `Admin` and `Staff`.
- **Dynamic Dashboard**: Real-time visualization of inventory data using **Chart.js**.
- **Low Stock Alerts**: Automatic low stock boundary checking and simulated email alerts.
- **Smart Demand Forecasting (ML)**: Uses Scikit-Learn (Linear Regression) to analyze past `STOCK_OUT` history and suggest a reorder quantity.
- **Reporting**: Export current inventory to a neatly formatted CSV file.
- **Beautiful UI**: Modern aesthetics featuring responsive glassmorphism design and Bootstrap 5.

## Technology Stack
- **Backend**: Python 3, Flask, Flask-Login, Flask-SQLAlchemy
- **Frontend**: HTML5, CSS3, Bootstrap 5, FontAwesome, Chart.js
- **Database**: SQLite (Easy to migrate to MySQL)
- **Machine Learning**: Pandas, NumPy, Scikit-Learn

## How to Run the Project Local
1. **Ensure Python is installed** (Create a virtual environment if preferred).
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize the Database**:
   Run the setup script to create tables and prepopulate data. This provides a rich starting state for your demonstration.
   ```bash
   python seed.py
   ```
4. **Run the Server**:
   ```bash
   python app.py
   ```
5. **Open Browser**: Next, visit `http://127.0.0.1:5000`

## Default Users
- **Admin**: `admin` / Password: `admin123`
- **Staff**: `staff` / Password: `staff123`

## Code Structure (For Viva)
- `app.py`: The Main Flask App containing all routes.
- `models.py`: SQLAlchemy Database definitions.
- `ml_utils.py`: Contains the `predict_demand` helper which performs linear regression on stock history dates.
- `email_utils.py`: Contains simulated Email warning logic.
- `seed.py`: Clears and re-seeds the DB with realistic data.
- `templates/`: HTML structures using Jinja2 inheritance (`base.html`).
- `static/css/style.css`: All the custom "glass" aesthetics.

## Future Enhancements
- Integration with an actual Email service via SMTP or API (e.g., SendGrid).
- Automatic PDF Invoice generation via ReportLab.
- Expand machine learning to use more sophisticated time-series models like ARIMA.
