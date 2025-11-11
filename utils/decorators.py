from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user


def login_required(f):
    """
    Decorator to require login for a route
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*roles):
    """
    Decorator to require specific role(s) for a route
    Usage: @role_required('admin', 'provider')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            
            if current_user.role not in roles:
                flash('You do not have permission to access this page.', 'danger')
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def user_only(f):
    """
    Decorator to allow only users (employees)
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        
        if current_user.role != 'user':
            flash('This page is only accessible to employees.', 'danger')
            return redirect(url_for('provider.dashboard' if current_user.role == 'provider' else 'admin.dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function


def provider_only(f):
    """
    Decorator to allow only providers (canteen staff)
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        
        if current_user.role != 'provider':
            flash('This page is only accessible to canteen providers.', 'danger')
            return redirect(url_for('user.dashboard' if current_user.role == 'user' else 'admin.dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function


def admin_only(f):
    """
    Decorator to allow only admin users
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        
        if current_user.role != 'admin':
            flash('This page is only accessible to administrators.', 'danger')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function


def anonymous_required(f):
    """
    Decorator to require user to be logged out (for login/register pages)
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated:
            # Redirect based on role
            if current_user.role == 'user':
                return redirect(url_for('user.dashboard'))
            elif current_user.role == 'provider':
                return redirect(url_for('provider.dashboard'))
            elif current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function