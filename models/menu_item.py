from datetime import datetime
from models import db


class MenuItem(db.Model):
    """Menu Item model for food items"""
    
    __tablename__ = 'menu_items'
    
    item_id = db.Column(db.Integer, primary_key=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    availability_status = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)  # For future enhancement
    
    # Relationships
    order_details = db.relationship('OrderDetail', backref='menu_item', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<MenuItem {self.name} - ₹{self.price}>'
    
    @property
    def is_available(self):
        """Check if item is available"""
        return self.availability_status
    
    @property
    def formatted_price(self):
        """Return formatted price"""
        return f"₹{self.price:.2f}"
    
    @property
    def times_ordered(self):
        """Get number of times this item was ordered"""
        return self.order_details.count()
    
    def to_dict(self):
        """Convert menu item to dictionary"""
        return {
            'item_id': self.item_id,
            'provider_id': self.provider_id,
            'name': self.name,
            'category': self.category,
            'price': self.price,
            'description': self.description,
            'availability_status': self.availability_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'image_url': self.image_url
        }