from datetime import datetime
from models import db


class Order(db.Model):
    """Order model for user orders"""
    
    __tablename__ = 'orders'
    
    order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    token_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    total_amount = db.Column(db.Float, nullable=False)
    order_status = db.Column(db.String(20), default='Pending', nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    order_details = db.relationship('OrderDetail', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Order {self.token_number} - {self.order_status}>'
    
    @property
    def formatted_total(self):
        """Return formatted total amount"""
        return f"₹{self.total_amount:.2f}"
    
    @property
    def is_cancellable(self):
        """Check if order can be cancelled"""
        return self.order_status == 'Pending'
    
    @property
    def is_pending(self):
        """Check if order is pending"""
        return self.order_status == 'Pending'
    
    @property
    def is_preparing(self):
        """Check if order is being prepared"""
        return self.order_status == 'Preparing'
    
    @property
    def is_ready(self):
        """Check if order is ready for pickup"""
        return self.order_status == 'Ready'
    
    @property
    def is_completed(self):
        """Check if order is completed"""
        return self.order_status == 'Completed'
    
    @property
    def is_cancelled(self):
        """Check if order is cancelled"""
        return self.order_status == 'Cancelled'
    
    @property
    def item_count(self):
        """Get total number of items in order"""
        return sum(detail.quantity for detail in self.order_details)
    
    def get_items(self):
        """Get all order items with details"""
        return self.order_details.all()
    
    def to_dict(self):
        """Convert order to dictionary"""
        return {
            'order_id': self.order_id,
            'user_id': self.user_id,
            'provider_id': self.provider_id,
            'token_number': self.token_number,
            'total_amount': self.total_amount,
            'order_status': self.order_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'notes': self.notes,
            'items': [detail.to_dict() for detail in self.order_details]
        }