from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from sqlalchemy import or_
from flask_login import current_user
from models import db
from models.menu_item import MenuItem
from models.order import Order
from models.order_detail import OrderDetail
from models.user import User
from forms.order_forms import CheckoutForm
from utils.decorators import user_only
from utils.helpers import generate_token_number, generate_order_id, calculate_order_total, format_currency
from datetime import datetime

user_bp = Blueprint('user', __name__, url_prefix='/user')


@user_bp.route('/dashboard')
@user_only
def dashboard():
    """User dashboard - shows recent orders and featured menu items"""
    # Get user's recent orders
    recent_orders = Order.query.filter_by(user_id=current_user.user_id)\
                               .order_by(Order.created_at.desc())\
                               .limit(5).all()
    
    # Get current/active order (if any)
    active_order = Order.query.filter_by(user_id=current_user.user_id)\
                              .filter(Order.order_status.in_(['Pending', 'Preparing', 'Ready']))\
                              .order_by(Order.created_at.desc())\
                              .first()
    
    # Get current location providers
    current_providers = User.query.filter_by(
        role='provider',
        company_name=current_user.company_name,
        location=current_user.location,
        is_active=True
    ).all()
    
    # Get featured menu items from current location providers only
    featured_items = MenuItem.query.join(User, MenuItem.provider_id == User.user_id)\
                                   .filter(MenuItem.availability_status == True)\
                                   .filter(User.company_name == current_user.company_name)\
                                   .filter(User.location == current_user.location)\
                                   .order_by(MenuItem.created_at.desc())\
                                   .limit(8).all()
    
    return render_template('user/dashboard.html', 
                         recent_orders=recent_orders,
                         active_order=active_order,
                         featured_items=featured_items,
                         current_providers=current_providers)


@user_bp.route('/menu')
@user_only
def menu():
    """Display all available menu items with search and filter"""
    # Get filter parameters
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    
    # Get nearby providers for auto-selection
    nearby_providers = current_user.get_nearby_providers()
    nearby_provider_ids = [p.user_id for p in nearby_providers]
    
    # Build query - only show providers from same company and location
    query = MenuItem.query.join(User, MenuItem.provider_id == User.user_id)\
                          .filter(MenuItem.availability_status == True)\
                          .filter(User.company_name == current_user.company_name)\
                          .filter(User.location == current_user.location)
    
    # Apply filters
    if category:
        query = query.filter_by(category=category)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                MenuItem.name.ilike(search_term),
                MenuItem.description.ilike(search_term)
            )
        )
    
    # Paginate results
    per_page = 12
    pagination = query.order_by(MenuItem.category, MenuItem.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    menu_items = pagination.items
    
    # Get all categories for filter (from same company providers only)
    categories = db.session.query(MenuItem.category)\
                          .join(User, MenuItem.provider_id == User.user_id)\
                          .filter(User.company_name == current_user.company_name)\
                          .distinct().all()
    categories = [cat[0] for cat in categories]
    
    # Get current location providers for display
    current_providers = User.query.filter_by(
        role='provider',
        company_name=current_user.company_name,
        location=current_user.location,
        is_active=True
    ).all()
    
    return render_template('user/menu.html',
                         menu_items=menu_items,
                         categories=categories,
                         pagination=pagination,
                         current_category=category,
                         search_query=search,
                         current_providers=current_providers)


@user_bp.route('/add-to-cart/<int:item_id>', methods=['POST'])
@user_only
def add_to_cart(item_id):
    """Add item to cart (stored in session)"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Check if item belongs to a provider from same company
    if menu_item.provider.company_name != current_user.company_name:
        flash('You can only order from providers of your company.', 'danger')
        return redirect(url_for('user.menu'))
    
    if not menu_item.availability_status:
        flash('This item is currently unavailable.', 'warning')
        return redirect(url_for('user.menu'))
    
    # Get quantity from form
    quantity = request.form.get('quantity', 1, type=int)
    
    if quantity < 1 or quantity > 50:
        flash('Invalid quantity. Please select between 1 and 50.', 'danger')
        return redirect(url_for('user.menu'))
    
    # Initialize cart in session if not exists
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    item_key = str(item_id)
    
    # Add or update item in cart
    if item_key in cart:
        cart[item_key]['quantity'] += quantity
    else:
        cart[item_key] = {
            'item_id': item_id,
            'name': menu_item.name,
            'price': menu_item.price,
            'quantity': quantity,
            'provider_id': menu_item.provider_id
        }
    
    session['cart'] = cart
    session.modified = True
    
    flash(f'{menu_item.name} added to cart!', 'success')
    return redirect(url_for('user.menu'))


@user_bp.route('/cart')
@user_only
def cart():
    """View shopping cart"""
    cart = session.get('cart', {})
    
    if not cart:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('user.menu'))
    
    # Calculate total
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    
    return render_template('user/cart.html', cart=cart, total=total)


@user_bp.route('/update-cart/<int:item_id>', methods=['POST'])
@user_only
def update_cart(item_id):
    """Update item quantity in cart"""
    cart = session.get('cart', {})
    item_key = str(item_id)
    
    if item_key not in cart:
        flash('Item not found in cart.', 'danger')
        return redirect(url_for('user.cart'))
    
    quantity = request.form.get('quantity', 1, type=int)
    
    if quantity < 1:
        # Remove item if quantity is 0
        del cart[item_key]
        flash('Item removed from cart.', 'info')
    else:
        cart[item_key]['quantity'] = quantity
        flash('Cart updated successfully.', 'success')
    
    session['cart'] = cart
    session.modified = True
    
    return redirect(url_for('user.cart'))


@user_bp.route('/remove-from-cart/<int:item_id>')
@user_only
def remove_from_cart(item_id):
    """Remove item from cart"""
    cart = session.get('cart', {})
    item_key = str(item_id)
    
    if item_key in cart:
        item_name = cart[item_key]['name']
        del cart[item_key]
        session['cart'] = cart
        session.modified = True
        flash(f'{item_name} removed from cart.', 'info')
    
    return redirect(url_for('user.cart'))


@user_bp.route('/checkout', methods=['GET', 'POST'])
@user_only
def checkout():
    """Checkout and place order"""
    cart = session.get('cart', {})
    
    if not cart:
        flash('Your cart is empty. Add items before checkout.', 'warning')
        return redirect(url_for('user.menu'))
    
    form = CheckoutForm()
    
    if form.validate_on_submit():
        try:
            # Check if all items are from same provider
            provider_ids = set(item['provider_id'] for item in cart.values())
            
            if len(provider_ids) > 1:
                flash('All items must be from the same canteen provider.', 'danger')
                return redirect(url_for('user.cart'))
            
            provider_id = provider_ids.pop()
            
            # Verify provider belongs to same company as user
            provider = User.query.get(provider_id)
            if not provider or provider.company_name != current_user.company_name:
                flash('Invalid provider. Items must be from your company providers only.', 'danger')
                session.pop('cart', None)  # Clear invalid cart
                return redirect(url_for('user.menu'))
            
            # Calculate total
            total_amount = sum(item['price'] * item['quantity'] for item in cart.values())
            
            # Generate order ID and token
            token_number = generate_token_number()
            
            # Create order
            order = Order(
                user_id=current_user.user_id,
                provider_id=provider_id,
                token_number=token_number,
                total_amount=total_amount,
                order_status='Pending',
                notes=form.notes.data
            )
            
            db.session.add(order)
            db.session.flush()  # Get order_id
            
            # Create order details
            for item_data in cart.values():
                order_detail = OrderDetail(
                    order_id=order.order_id,
                    item_id=item_data['item_id'],
                    quantity=item_data['quantity'],
                    subtotal=item_data['price'] * item_data['quantity']
                )
                db.session.add(order_detail)
            
            db.session.commit()
            
            # Clear cart
            session.pop('cart', None)
            session.modified = True
            
            flash(f'Order placed successfully! Your token number is: {token_number}', 'success')
            return redirect(url_for('user.order_status', order_id=order.order_id))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while placing your order. Please try again.', 'danger')
            print(f"Checkout error: {e}")
    
    # Calculate total for display
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    
    return render_template('user/checkout.html', cart=cart, total=total, form=form)


@user_bp.route('/my-orders')
@user_only
def my_orders():
    """View order history"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Order.query.filter_by(user_id=current_user.user_id)
    
    if status_filter:
        query = query.filter_by(order_status=status_filter)
    
    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    orders = pagination.items
    
    return render_template('user/my_orders.html', 
                         orders=orders, 
                         pagination=pagination,
                         current_status=status_filter)


@user_bp.route('/order-status/<int:order_id>')
@user_only
def order_status(order_id):
    """View live order status"""
    order = Order.query.get_or_404(order_id)
    
    # Verify order belongs to current user
    if order.user_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('user.dashboard'))
    
    return render_template('user/order_status.html', order=order)


@user_bp.route('/cancel-order/<int:order_id>', methods=['POST'])
@user_only
def cancel_order(order_id):
    """Cancel a pending order"""
    order = Order.query.get_or_404(order_id)
    
    # Verify order belongs to current user
    if order.user_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('user.dashboard'))
    
    # Check if order can be cancelled
    if not order.is_cancellable:
        flash('This order cannot be cancelled as it is already being prepared.', 'warning')
        return redirect(url_for('user.my_orders'))
    
    try:
        order.order_status = 'Cancelled'
        db.session.commit()
        flash('Order cancelled successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while cancelling the order.', 'danger')
        print(f"Cancel order error: {e}")
    
    return redirect(url_for('user.my_orders'))


@user_bp.route('/reorder/<int:order_id>')
@user_only
def reorder(order_id):
    """Reorder a previous order"""
    order = Order.query.get_or_404(order_id)
    
    # Verify order belongs to current user
    if order.user_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('user.dashboard'))
    
    # Clear existing cart
    session['cart'] = {}
    
    # Add all items from order to cart (only if from same company provider)
    for detail in order.order_details:
        if (detail.menu_item.availability_status and 
            detail.menu_item.provider.company_name == current_user.company_name):
            item_key = str(detail.item_id)
            session['cart'][item_key] = {
                'item_id': detail.item_id,
                'name': detail.menu_item.name,
                'price': detail.menu_item.price,
                'quantity': detail.quantity,
                'provider_id': detail.menu_item.provider_id
            }
    
    session.modified = True
    
    if session['cart']:
        flash('Items added to cart! Review and place your order.', 'success')
    else:
        flash('No items could be added to cart. Items may no longer be available or from a different company.', 'warning')
    
    return redirect(url_for('user.cart'))


@user_bp.route('/api/nearby-providers')
@user_only
def api_nearby_providers():
    """API endpoint to get nearby providers"""
    from flask import jsonify
    
    nearby_providers = current_user.get_nearby_providers()[:5]
    providers_data = [{
        'id': p.user_id,
        'name': p.name,
        'location': p.location,
        'menu_count': p.menu_items.filter_by(availability_status=True).count()
    } for p in nearby_providers]
    
    return jsonify(providers_data)


@user_bp.route('/profile', methods=['GET', 'POST'])
@user_only
def profile():
    """Update user profile (company and location)"""
    from forms.user_forms import ProfileUpdateForm
    
    form = ProfileUpdateForm()
    
    # Pre-populate form with current values
    if request.method == 'GET':
        form.company_name.data = current_user.company_name
        form.location.data = current_user.location
    
    if form.validate_on_submit():
        try:
            current_user.company_name = form.company_name.data
            current_user.location = form.location.data
            db.session.commit()
            
            flash('Profile updated successfully! You can now see canteens from your new location.', 'success')
            return redirect(url_for('user.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your profile.', 'danger')
            print(f"Profile update error: {e}")
    
    return render_template('user/profile.html', form=form)