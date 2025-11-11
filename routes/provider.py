from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from models import db
from models.menu_item import MenuItem
from models.order import Order
from models.order_detail import OrderDetail
from models.user import User
from forms.menu_forms import MenuItemForm
from forms.order_forms import OrderStatusForm
from utils.decorators import provider_only
from datetime import datetime, timedelta
from sqlalchemy import func

provider_bp = Blueprint('provider', __name__, url_prefix='/provider')


@provider_bp.route('/dashboard')
@provider_only
def dashboard():
    """Provider dashboard - overview of orders and menu items"""
    # Get today's date
    today = datetime.now().date()
    
    # Get statistics
    total_menu_items = MenuItem.query.filter_by(provider_id=current_user.user_id).count()
    
    active_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                               .filter(Order.order_status.in_(['Pending', 'Preparing', 'Ready']))\
                               .count()
    
    today_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                              .filter(func.date(Order.created_at) == today)\
                              .count()
    
    today_revenue = db.session.query(func.sum(Order.total_amount))\
                             .filter_by(provider_id=current_user.user_id)\
                             .filter(func.date(Order.created_at) == today)\
                             .scalar() or 0.0
    
    # Get pending orders
    pending_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Pending')\
                                .order_by(Order.created_at.asc())\
                                .limit(5).all()
    
    # Get preparing orders
    preparing_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Preparing')\
                                  .order_by(Order.created_at.asc())\
                                  .limit(5).all()
    
    # Get ready orders
    ready_orders = Order.query.filter_by(provider_id=current_user.user_id, order_status='Ready')\
                              .order_by(Order.created_at.asc())\
                              .limit(5).all()
    
    return render_template('provider/dashboard.html',
                         total_menu_items=total_menu_items,
                         active_orders=active_orders,
                         today_orders=today_orders,
                         today_revenue=today_revenue,
                         pending_orders=pending_orders,
                         preparing_orders=preparing_orders,
                         ready_orders=ready_orders)


@provider_bp.route('/orders')
@provider_only
def orders():
    """View all orders with filters"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    date_filter = request.args.get('date', '')
    
    # Build query
    query = Order.query.filter_by(provider_id=current_user.user_id)
    
    # Apply status filter
    if status_filter:
        query = query.filter_by(order_status=status_filter)
    
    # Apply date filter
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(func.date(Order.created_at) == filter_date)
        except ValueError:
            flash('Invalid date format.', 'warning')
    
    # Paginate results
    pagination = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    orders = pagination.items
    
    # Get order statuses for filter
    statuses = ['Pending', 'Preparing', 'Ready', 'Completed', 'Cancelled']
    
    return render_template('provider/orders.html',
                         orders=orders,
                         pagination=pagination,
                         statuses=statuses,
                         current_status=status_filter,
                         current_date=date_filter)


@provider_bp.route('/update-order-status/<int:order_id>', methods=['POST'])
@provider_only
def update_order_status(order_id):
    """Update order status"""
    order = Order.query.get_or_404(order_id)
    
    # Verify order belongs to current provider
    if order.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.orders'))
    
    # Additional security: verify the order is from a user of the same company
    if order.customer.company_name != current_user.company_name:
        flash('Access denied - invalid order.', 'danger')
        return redirect(url_for('provider.orders'))
    
    new_status = request.form.get('status')
    
    # Validate status
    valid_statuses = ['Pending', 'Preparing', 'Ready', 'Completed']
    if new_status not in valid_statuses:
        flash('Invalid order status.', 'danger')
        return redirect(url_for('provider.orders'))
    
    # Don't allow updating cancelled orders
    if order.order_status == 'Cancelled':
        flash('Cannot update a cancelled order.', 'warning')
        return redirect(url_for('provider.orders'))
    
    try:
        order.order_status = new_status
        order.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Order {order.token_number} status updated to {new_status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating order status.', 'danger')
        print(f"Update order status error: {e}")
    
    # Redirect back to referring page or orders page
    return redirect(request.referrer or url_for('provider.orders'))


@provider_bp.route('/manage-menu')
@provider_only
def manage_menu():
    """View and manage all menu items"""
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category', '')
    availability_filter = request.args.get('availability', '')
    
    # Build query
    query = MenuItem.query.filter_by(provider_id=current_user.user_id)
    
    # Apply filters
    if category_filter:
        query = query.filter_by(category=category_filter)
    
    if availability_filter:
        is_available = availability_filter == 'available'
        query = query.filter_by(availability_status=is_available)
    
    # Paginate results
    pagination = query.order_by(MenuItem.category, MenuItem.name).paginate(
        page=page, per_page=15, error_out=False
    )
    
    menu_items = pagination.items
    
    # Get categories
    categories = ['Breakfast', 'Lunch', 'Snacks', 'Beverages', 'Desserts']
    
    return render_template('provider/manage_menu.html',
                         menu_items=menu_items,
                         pagination=pagination,
                         categories=categories,
                         current_category=category_filter,
                         current_availability=availability_filter)


@provider_bp.route('/add-item', methods=['GET', 'POST'])
@provider_only
def add_item():
    """Add new menu item"""
    form = MenuItemForm()
    
    if form.validate_on_submit():
        try:
            menu_item = MenuItem(
                provider_id=current_user.user_id,
                name=form.name.data.strip(),
                category=form.category.data,
                price=round(form.price.data, 2),
                description=form.description.data.strip() if form.description.data else None,
                availability_status=form.availability_status.data
            )
            
            db.session.add(menu_item)
            db.session.commit()
            
            flash(f'{menu_item.name} added to menu successfully!', 'success')
            return redirect(url_for('provider.manage_menu'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the menu item.', 'danger')
            print(f"Add item error: {e}")
    
    return render_template('provider/add_item.html', form=form)


@provider_bp.route('/edit-item/<int:item_id>', methods=['GET', 'POST'])
@provider_only
def edit_item(item_id):
    """Edit existing menu item"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    form = MenuItemForm(obj=menu_item)
    
    if form.validate_on_submit():
        try:
            menu_item.name = form.name.data.strip()
            menu_item.category = form.category.data
            menu_item.price = round(form.price.data, 2)
            menu_item.description = form.description.data.strip() if form.description.data else None
            menu_item.availability_status = form.availability_status.data
            menu_item.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            flash(f'{menu_item.name} updated successfully!', 'success')
            return redirect(url_for('provider.manage_menu'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the menu item.', 'danger')
            print(f"Edit item error: {e}")
    
    return render_template('provider/edit_item.html', form=form, menu_item=menu_item)


@provider_bp.route('/delete-item/<int:item_id>', methods=['POST'])
@provider_only
def delete_item(item_id):
    """Delete menu item"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    # Check if item has any pending orders
    pending_orders = db.session.query(OrderDetail)\
                               .join(Order)\
                               .filter(OrderDetail.item_id == item_id)\
                               .filter(Order.order_status.in_(['Pending', 'Preparing']))\
                               .count()
    
    if pending_orders > 0:
        flash('Cannot delete item with pending orders. Mark it as unavailable instead.', 'warning')
        return redirect(url_for('provider.manage_menu'))
    
    try:
        item_name = menu_item.name
        db.session.delete(menu_item)
        db.session.commit()
        flash(f'{item_name} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the menu item.', 'danger')
        print(f"Delete item error: {e}")
    
    return redirect(url_for('provider.manage_menu'))


@provider_bp.route('/toggle-availability/<int:item_id>', methods=['POST'])
@provider_only
def toggle_availability(item_id):
    """Toggle menu item availability"""
    menu_item = MenuItem.query.get_or_404(item_id)
    
    # Verify item belongs to current provider
    if menu_item.provider_id != current_user.user_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('provider.manage_menu'))
    
    try:
        menu_item.availability_status = not menu_item.availability_status
        menu_item.updated_at = datetime.utcnow()
        db.session.commit()
        
        status = "available" if menu_item.availability_status else "unavailable"
        flash(f'{menu_item.name} marked as {status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating availability.', 'danger')
        print(f"Toggle availability error: {e}")
    
    return redirect(url_for('provider.manage_menu'))


@provider_bp.route('/reports')
@provider_only
def reports():
    """View basic reports and statistics"""
    # Date range for reports (last 30 days)
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    # Total orders in date range
    total_orders = Order.query.filter_by(provider_id=current_user.user_id)\
                              .filter(func.date(Order.created_at) >= start_date)\
                              .filter(func.date(Order.created_at) <= end_date)\
                              .count()
    
    # Total revenue in date range
    total_revenue = db.session.query(func.sum(Order.total_amount))\
                             .filter_by(provider_id=current_user.user_id)\
                             .filter(Order.order_status != 'Cancelled')\
                             .filter(func.date(Order.created_at) >= start_date)\
                             .filter(func.date(Order.created_at) <= end_date)\
                             .scalar() or 0.0
    
    # Orders by status
    orders_by_status = db.session.query(Order.order_status, func.count(Order.order_id))\
                                 .filter_by(provider_id=current_user.user_id)\
                                 .filter(func.date(Order.created_at) >= start_date)\
                                 .filter(func.date(Order.created_at) <= end_date)\
                                 .group_by(Order.order_status)\
                                 .all()
    
    # Top selling items
    top_items = db.session.query(
                    MenuItem.name,
                    func.sum(OrderDetail.quantity).label('total_quantity'),
                    func.sum(OrderDetail.subtotal).label('total_revenue')
                )\
                .join(OrderDetail)\
                .join(Order)\
                .filter(MenuItem.provider_id == current_user.user_id)\
                .filter(Order.order_status != 'Cancelled')\
                .filter(func.date(Order.created_at) >= start_date)\
                .filter(func.date(Order.created_at) <= end_date)\
                .group_by(MenuItem.name)\
                .order_by(func.sum(OrderDetail.quantity).desc())\
                .limit(10)\
                .all()
    
    # Recent completed orders
    recent_completed = Order.query.filter_by(provider_id=current_user.user_id, order_status='Completed')\
                                  .order_by(Order.updated_at.desc())\
                                  .limit(10).all()
    
    return render_template('provider/reports.html',
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         orders_by_status=orders_by_status,
                         top_items=top_items,
                         recent_completed=recent_completed,
                         start_date=start_date,
                         end_date=end_date)