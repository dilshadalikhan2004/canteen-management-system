from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from models import db
from models.user import User
from models.order import Order
from models.menu_item import MenuItem
from utils.decorators import admin_only
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@admin_only
def dashboard():
    """Admin dashboard - company overview"""
    # Get today's date
    today = datetime.now().date()
    
    # User statistics (filtered by company)
    total_users = User.query.filter_by(role='user', company_name=current_user.company_name).count()
    total_providers = User.query.filter_by(role='provider', company_name=current_user.company_name).count()
    total_admins = User.query.filter_by(role='admin', company_name=current_user.company_name).count()
    
    # Order statistics (filtered by company through user relationship)
    total_orders = Order.query.join(User, Order.user_id == User.user_id)\
                              .filter(User.company_name == current_user.company_name).count()
    today_orders = Order.query.join(User, Order.user_id == User.user_id)\
                              .filter(User.company_name == current_user.company_name)\
                              .filter(func.date(Order.created_at) == today).count()
    pending_orders = Order.query.join(User, Order.user_id == User.user_id)\
                                .filter(User.company_name == current_user.company_name)\
                                .filter_by(order_status='Pending').count()
    
    # Revenue statistics (filtered by company)
    total_revenue = db.session.query(func.sum(Order.total_amount))\
                             .join(User, Order.user_id == User.user_id)\
                             .filter(User.company_name == current_user.company_name)\
                             .filter(Order.order_status != 'Cancelled')\
                             .scalar() or 0.0
    
    today_revenue = db.session.query(func.sum(Order.total_amount))\
                             .join(User, Order.user_id == User.user_id)\
                             .filter(User.company_name == current_user.company_name)\
                             .filter(func.date(Order.created_at) == today)\
                             .filter(Order.order_status != 'Cancelled')\
                             .scalar() or 0.0
    
    # Menu statistics (filtered by company through provider relationship)
    total_menu_items = MenuItem.query.join(User, MenuItem.provider_id == User.user_id)\
                                     .filter(User.company_name == current_user.company_name).count()
    available_items = MenuItem.query.join(User, MenuItem.provider_id == User.user_id)\
                                    .filter(User.company_name == current_user.company_name)\
                                    .filter_by(availability_status=True).count()
    
    # Recent activity (filtered by company)
    recent_users = User.query.filter_by(company_name=current_user.company_name)\
                             .order_by(User.date_joined.desc()).limit(5).all()
    recent_orders = Order.query.join(User, Order.user_id == User.user_id)\
                               .filter(User.company_name == current_user.company_name)\
                               .order_by(Order.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_providers=total_providers,
                         total_admins=total_admins,
                         total_orders=total_orders,
                         today_orders=today_orders,
                         pending_orders=pending_orders,
                         total_revenue=total_revenue,
                         today_revenue=today_revenue,
                         total_menu_items=total_menu_items,
                         available_items=available_items,
                         recent_users=recent_users,
                         recent_orders=recent_orders)


@admin_bp.route('/manage-users')
@admin_only
def manage_users():
    """Manage company users"""
    page = request.args.get('page', 1, type=int)
    role_filter = request.args.get('role', '')
    search = request.args.get('search', '')
    
    # Build query (filtered by company)
    query = User.query.filter_by(company_name=current_user.company_name)
    
    # Apply role filter
    if role_filter:
        query = query.filter_by(role=role_filter)
    
    # Apply search
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                User.name.ilike(search_term),
                User.email.ilike(search_term)
            )
        )
    
    # Paginate results
    pagination = query.order_by(User.date_joined.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    users = pagination.items
    
    # Get roles for filter
    roles = ['user', 'provider', 'admin']
    
    return render_template('admin/manage_users.html',
                         users=users,
                         pagination=pagination,
                         roles=roles,
                         current_role=role_filter,
                         search_query=search)


@admin_bp.route('/toggle-user-status/<int:user_id>', methods=['POST'])
@admin_only
def toggle_user_status(user_id):
    """Activate/Deactivate user account"""
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deactivating themselves
    if user.user_id == current_user.user_id:
        flash('You cannot deactivate your own account.', 'warning')
        return redirect(url_for('admin.manage_users'))
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        status = "activated" if user.is_active else "deactivated"
        flash(f'User {user.name} has been {status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while updating user status.', 'danger')
        print(f"Toggle user status error: {e}")
    
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/delete-user/<int:user_id>', methods=['POST'])
@admin_only
def delete_user(user_id):
    """Delete user account"""
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deleting themselves
    if user.user_id == current_user.user_id:
        flash('You cannot delete your own account.', 'warning')
        return redirect(url_for('admin.manage_users'))
    
    # Check if user has associated data
    if user.role == 'user' and user.orders_placed.count() > 0:
        flash('Cannot delete user with existing orders. Deactivate instead.', 'warning')
        return redirect(url_for('admin.manage_users'))
    
    if user.role == 'provider' and user.menu_items.count() > 0:
        flash('Cannot delete provider with existing menu items. Deactivate instead.', 'warning')
        return redirect(url_for('admin.manage_users'))
    
    try:
        user_name = user.name
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user_name} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the user.', 'danger')
        print(f"Delete user error: {e}")
    
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/reports')
@admin_only
def reports():
    """Company-wide reports and analytics"""
    # Date range selector
    range_type = request.args.get('range', 'month')
    
    end_date = datetime.now().date()
    if range_type == 'week':
        start_date = end_date - timedelta(days=7)
    elif range_type == 'month':
        start_date = end_date - timedelta(days=30)
    elif range_type == 'year':
        start_date = end_date - timedelta(days=365)
    else:
        start_date = end_date - timedelta(days=30)
    
    # Order statistics (filtered by company)
    total_orders = Order.query.join(User, Order.user_id == User.user_id)\
                              .filter(User.company_name == current_user.company_name)\
                              .filter(func.date(Order.created_at) >= start_date)\
                              .filter(func.date(Order.created_at) <= end_date)\
                              .count()
    
    completed_orders = Order.query.join(User, Order.user_id == User.user_id)\
                                  .filter(User.company_name == current_user.company_name)\
                                  .filter_by(order_status='Completed')\
                                  .filter(func.date(Order.created_at) >= start_date)\
                                  .filter(func.date(Order.created_at) <= end_date)\
                                  .count()
    
    cancelled_orders = Order.query.join(User, Order.user_id == User.user_id)\
                                  .filter(User.company_name == current_user.company_name)\
                                  .filter_by(order_status='Cancelled')\
                                  .filter(func.date(Order.created_at) >= start_date)\
                                  .filter(func.date(Order.created_at) <= end_date)\
                                  .count()
    
    # Revenue statistics (filtered by company)
    total_revenue = db.session.query(func.sum(Order.total_amount))\
                             .join(User, Order.user_id == User.user_id)\
                             .filter(User.company_name == current_user.company_name)\
                             .filter(Order.order_status != 'Cancelled')\
                             .filter(func.date(Order.created_at) >= start_date)\
                             .filter(func.date(Order.created_at) <= end_date)\
                             .scalar() or 0.0
    
    # Top providers by order count (filtered by company)
    customer_alias = db.aliased(User)
    top_providers = db.session.query(
                        User.name,
                        func.count(Order.order_id).label('order_count'),
                        func.sum(Order.total_amount).label('revenue')
                    )\
                    .join(Order, User.user_id == Order.provider_id)\
                    .join(customer_alias, Order.user_id == customer_alias.user_id)\
                    .filter(User.company_name == current_user.company_name)\
                    .filter(customer_alias.company_name == current_user.company_name)\
                    .filter(Order.order_status != 'Cancelled')\
                    .filter(func.date(Order.created_at) >= start_date)\
                    .filter(func.date(Order.created_at) <= end_date)\
                    .group_by(User.user_id)\
                    .order_by(func.count(Order.order_id).desc())\
                    .limit(10)\
                    .all()
    
    # Top customers by order count (filtered by company)
    top_customers = db.session.query(
                        User.name,
                        User.email,
                        func.count(Order.order_id).label('order_count'),
                        func.sum(Order.total_amount).label('total_spent')
                    )\
                    .join(Order, User.user_id == Order.user_id)\
                    .filter(User.company_name == current_user.company_name)\
                    .filter(Order.order_status != 'Cancelled')\
                    .filter(func.date(Order.created_at) >= start_date)\
                    .filter(func.date(Order.created_at) <= end_date)\
                    .group_by(User.user_id)\
                    .order_by(func.count(Order.order_id).desc())\
                    .limit(10)\
                    .all()
    
    # Orders by status (filtered by company)
    orders_by_status = db.session.query(Order.order_status, func.count(Order.order_id))\
                                 .join(User, Order.user_id == User.user_id)\
                                 .filter(User.company_name == current_user.company_name)\
                                 .filter(func.date(Order.created_at) >= start_date)\
                                 .filter(func.date(Order.created_at) <= end_date)\
                                 .group_by(Order.order_status)\
                                 .all()
    
    # Category-wise orders (filtered by company)
    category_stats = db.session.query(
                        MenuItem.category,
                        func.sum(OrderDetail.quantity).label('total_quantity'),
                        func.sum(OrderDetail.subtotal).label('total_revenue')
                    )\
                    .join(OrderDetail)\
                    .join(Order)\
                    .join(User, Order.user_id == User.user_id)\
                    .filter(User.company_name == current_user.company_name)\
                    .filter(Order.order_status != 'Cancelled')\
                    .filter(func.date(Order.created_at) >= start_date)\
                    .filter(func.date(Order.created_at) <= end_date)\
                    .group_by(MenuItem.category)\
                    .order_by(func.sum(OrderDetail.subtotal).desc())\
                    .all()
    
    return render_template('admin/reports.html',
                         total_orders=total_orders,
                         completed_orders=completed_orders,
                         cancelled_orders=cancelled_orders,
                         total_revenue=total_revenue,
                         top_providers=top_providers,
                         top_customers=top_customers,
                         orders_by_status=orders_by_status,
                         category_stats=category_stats,
                         start_date=start_date,
                         end_date=end_date,
                         current_range=range_type)


@admin_bp.route('/system-logs')
@admin_only
def system_logs():
    """View system activity logs (placeholder for future implementation)"""
    flash('System logs feature coming soon.', 'info')
    return redirect(url_for('admin.dashboard'))