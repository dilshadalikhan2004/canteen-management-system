import random
import string
from datetime import datetime
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def generate_token_number():
    """
    Generate a unique token number for order pickup
    Format: TOKEN-YYYYMMDD-XXXX (e.g., TOKEN-20250103-A1B2)
    """
    date_str = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"TOKEN-{date_str}-{random_str}"


def generate_order_id():
    """
    Generate a unique order ID
    Format: ORD-TIMESTAMP-RANDOM (e.g., ORD-1704297600-X9Y2)
    """
    timestamp = int(datetime.now().timestamp())
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"ORD-{timestamp}-{random_str}"


def format_currency(amount):
    """
    Format amount as currency (Indian Rupees)
    """
    return f"₹{amount:,.2f}"


def format_datetime(dt):
    """
    Format datetime for display
    """
    if dt is None:
        return "N/A"
    return dt.strftime('%d %b %Y, %I:%M %p')


def format_date(dt):
    """
    Format date for display
    """
    if dt is None:
        return "N/A"
    return dt.strftime('%d %b %Y')


def calculate_order_total(order_items):
    """
    Calculate total amount for order items
    order_items: list of tuples (item, quantity) or list of dicts with 'price' and 'quantity'
    """
    total = 0
    for item in order_items:
        if isinstance(item, tuple):
            menu_item, quantity = item
            total += menu_item.price * quantity
        elif isinstance(item, dict):
            total += item['price'] * item['quantity']
    return round(total, 2)


def get_order_status_badge_class(status):
    """
    Return Bootstrap badge class based on order status
    """
    status_classes = {
        'Pending': 'bg-warning text-dark',
        'Preparing': 'bg-info text-white',
        'Ready': 'bg-success text-white',
        'Completed': 'bg-secondary text-white',
        'Cancelled': 'bg-danger text-white'
    }
    return status_classes.get(status, 'bg-secondary text-white')


def is_order_cancellable(order_status):
    """
    Check if order can be cancelled based on status
    """
    return order_status in ['Pending']


def paginate_query(query, page, per_page):
    """
    Helper function to paginate SQLAlchemy queries
    Returns: (items, has_prev, has_next, prev_page, next_page, total_pages)
    """
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return (
        pagination.items,
        pagination.has_prev,
        pagination.has_next,
        pagination.prev_num,
        pagination.next_num,
        pagination.pages
    )


def flash_errors(form):
    """
    Flash all form validation errors
    """
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'danger')


def allowed_file(filename, allowed_extensions={'png', 'jpg', 'jpeg', 'gif'}):
    """
    Check if file extension is allowed
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def sanitize_search_query(query):
    """
    Sanitize search query to prevent SQL injection
    """
    if query:
        return query.strip().replace('%', '').replace('_', '')
    return ''


def validate_company_access(user, target_user):
    """
    Validate if user can access data from target_user based on company
    Returns True if access is allowed, False otherwise
    """
    if not user or not target_user:
        return False
    
    # Admin can access all data
    if user.role == 'admin':
        return True
    
    # Users and providers can only access data from same company
    return user.company_name == target_user.company_name


def get_company_providers(company_name):
    """
    Get all providers for a specific company
    """
    from models.user import User
    return User.query.filter_by(role='provider', company_name=company_name, is_active=True).all()


def get_company_menu_items(company_name, available_only=True):
    """
    Get all menu items from providers of a specific company
    """
    from models.menu_item import MenuItem
    from models.user import User
    
    query = MenuItem.query.join(User, MenuItem.provider_id == User.user_id)\
                          .filter(User.company_name == company_name)
    
    if available_only:
        query = query.filter(MenuItem.availability_status == True)
    
    return query.all()