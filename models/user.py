from datetime import datetime
from models import db
from flask_login import UserMixin
from flask_bcrypt import generate_password_hash, check_password_hash


class User(db.Model, UserMixin):
    """User model for employees, providers, and admins"""
    
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # user, provider, admin
    company_name = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(100), nullable=True)  # City/Region
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    date_joined = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    menu_items = db.relationship('MenuItem', backref='provider', lazy='dynamic', 
                                foreign_keys='MenuItem.provider_id')
    orders_placed = db.relationship('Order', backref='customer', lazy='dynamic',
                                   foreign_keys='Order.user_id')
    orders_received = db.relationship('Order', backref='provider_user', lazy='dynamic',
                                     foreign_keys='Order.provider_id')
    
    def __repr__(self):
        return f'<User {self.email} - {self.role}>'
    
    def get_id(self):
        """Override get_id for Flask-Login"""
        return str(self.user_id)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if password matches"""
        return check_password_hash(self.password, password)
    
    def is_user(self):
        """Check if user is an employee"""
        return self.role == 'user'
    
    def is_provider(self):
        """Check if user is a provider"""
        return self.role == 'provider'
    
    def is_admin(self):
        """Check if user is an admin"""
        return self.role == 'admin'
    
    @property
    def total_orders_placed(self):
        """Get total number of orders placed by user"""
        return self.orders_placed.count()
    
    @property
    def total_orders_received(self):
        """Get total number of orders received by provider"""
        return self.orders_received.count()
    
    def get_nearby_providers(self, radius_km=10):
        """Get providers from same company-location (canteen providers)"""
        # Primary: Same company and location (office canteen)
        same_location_providers = User.query.filter_by(
            role='provider',
            company_name=self.company_name,
            location=self.location,
            is_active=True
        ).all()
        
        if same_location_providers:
            return same_location_providers
        
        # Fallback: Same company, any location
        return User.query.filter_by(
            role='provider',
            company_name=self.company_name,
            is_active=True
        ).all()
        
        # Calculate distance using Haversine formula (simplified)
        import math
        providers = User.query.filter_by(
            role='provider',
            company_name=self.company_name,
            is_active=True
        ).filter(
            User.latitude.isnot(None),
            User.longitude.isnot(None)
        ).all()
        
        nearby_providers = []
        for provider in providers:
            distance = self._calculate_distance(
                self.latitude, self.longitude,
                provider.latitude, provider.longitude
            )
            if distance <= radius_km:
                nearby_providers.append((provider, distance))
        
        # Sort by distance
        nearby_providers.sort(key=lambda x: x[1])
        return [provider for provider, _ in nearby_providers]
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        import math
        R = 6371  # Earth's radius in kilometers
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat/2) * math.sin(dlat/2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon/2) * math.sin(dlon/2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'company_name': self.company_name,
            'location': self.location,
            'date_joined': self.date_joined.isoformat() if self.date_joined else None,
            'is_active': self.is_active
        }