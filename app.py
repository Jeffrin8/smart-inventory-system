import os
import csv
from io import StringIO
from datetime import datetime

from flask import (
    Flask, render_template, redirect, url_for,
    flash, request, Response
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Product, Category, Supplier, StockHistory
from email_utils import send_low_stock_alert
from ml_utils import predict_demand

# -------------------------------------------------
# App Configuration
# -------------------------------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-inventory-key-for-college-project'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# -------------------------------------------------
# Extensions
# -------------------------------------------------
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# -------------------------------------------------
# Authentication Routes
# -------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))

        flash('Invalid username or password', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# -------------------------------------------------
# Dashboard
# -------------------------------------------------
@app.route('/')
@login_required
def dashboard():
    total_products = Product.query.count()
    low_stock = Product.query.filter(
        Product.quantity < Product.min_stock,
        Product.quantity > 0
    ).count()
    out_of_stock = Product.query.filter(Product.quantity == 0).count()

    return render_template(
        'dashboard.html',
        total_products=total_products,
        low_stock=low_stock,
        out_of_stock=out_of_stock
    )


# -------------------------------------------------
# Products
# -------------------------------------------------
@app.route('/products')
@login_required
def products():
    return render_template(
        'products.html',
        products=Product.query.all(),
        categories=Category.query.all(),
        suppliers=Supplier.query.all()
    )


@app.route('/product/add', methods=['POST'])
@login_required
def add_product():
    if current_user.role != 'admin':
        flash('Admin access required.', 'danger')
        return redirect(url_for('products'))

    product = Product(
        name=request.form['name'],
        category_id=request.form.get('category_id') or None,
        supplier_id=request.form.get('supplier_id') or None,
        price=float(request.form['price']),
        quantity=int(request.form.get('quantity', 0)),
        min_stock=int(request.form.get('min_stock', 10))
    )

    db.session.add(product)
    db.session.commit()

    if product.quantity > 0:
        history = StockHistory(
            product_id=product.id,
            change_type='STOCK_IN',
            quantity_changed=product.quantity,
            notes='Initial stock',
            user_id=current_user.id
        )
        db.session.add(history)
        db.session.commit()

    flash('Product added successfully.', 'success')
    return redirect(url_for('products'))


@app.route('/product/delete/<int:id>')
@login_required
def delete_product(id):
    if current_user.role != 'admin':
        flash('Admin access required.', 'danger')
        return redirect(url_for('products'))

    StockHistory.query.filter_by(product_id=id).delete()
    db.session.delete(Product.query.get_or_404(id))
    db.session.commit()

    flash('Product deleted.', 'success')
    return redirect(url_for('products'))


# -------------------------------------------------
# Stock Update
# -------------------------------------------------
@app.route('/stock/update/<int:id>', methods=['POST'])
@login_required
def update_stock(id):
    product = Product.query.get_or_404(id)
    update_type = request.form['update_type']
    qty = int(request.form['quantity'])
    notes = request.form.get('notes', '')

    if qty <= 0:
        flash('Quantity must be greater than zero.', 'danger')
        return redirect(url_for('products'))

    if update_type == 'STOCK_OUT' and product.quantity < qty:
        flash('Insufficient stock.', 'danger')
        return redirect(url_for('products'))

    product.quantity += qty if update_type == 'STOCK_IN' else -qty

    history = StockHistory(
        product_id=product.id,
        change_type=update_type,
        quantity_changed=qty if update_type == 'STOCK_IN' else -qty,
        notes=notes,
        user_id=current_user.id
    )

    db.session.add(history)
    db.session.commit()

    if product.quantity < product.min_stock:
        send_low_stock_alert(product.name, product.quantity, product.min_stock)

        if update_type == 'STOCK_OUT':
            history_data = StockHistory.query.filter_by(
                product_id=product.id,
                change_type='STOCK_OUT'
            ).order_by(StockHistory.timestamp).all()

            suggestion = predict_demand(history_data)
            flash(
                f'Low stock alert! Suggested reorder quantity: {suggestion}',
                'warning'
            )
            return redirect(url_for('products'))

    flash('Stock updated successfully.', 'success')
    return redirect(url_for('products'))


# -------------------------------------------------
# Export CSV
# -------------------------------------------------
@app.route('/export/csv')
@login_required
def export_csv():
    if current_user.role != 'admin':
        flash('Admin access required.', 'danger')
        return redirect(url_for('dashboard'))

    si = StringIO()
    writer = csv.writer(si)
    writer.writerow(['ID', 'Name', 'Category', 'Price', 'Quantity', 'Min Stock'])

    for p in Product.query.all():
        writer.writerow([
            p.id,
            p.name,
            p.category.name if p.category else 'N/A',
            p.price,
            p.quantity,
            p.min_stock
        ])

    return Response(
        si.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=inventory_report.csv'}
    )


# -------------------------------------------------
# Chart API
# -------------------------------------------------
@app.route('/api/chart-data')
@login_required
def chart_data():
    products = Product.query.all()

    return {
        'bar': {
            'labels': [p.name for p in products],
            'data': [p.quantity for p in products]
        }
    }


# -------------------------------------------------
# Main Entry
# -------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            staff = User(
                username='staff',
                email='staff@example.com',
                password_hash=generate_password_hash('staff123'),
                role='staff'
            )
            db.session.add_all([admin, staff])
            db.session.commit()

    app.run(debug=True)


if __name__ == "__main__":
    app.run(port=8000, debug=False)
