from models import db


class OrderDetail(db.Model):
    """Order Detail model for individual items in an order"""
    
    __tablename__ = 'order_details'
    
    order_detail_id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.order_id'), nullable=False, index=True)
    item_id = db.Column(db.Integer, db.ForeignKey('menu_items.item_id'), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    subtotal = db.Column(db.Float, nullable=False)
    
    def __repr__(self):
        return f'<OrderDetail Order:{self.order_id} Item:{self.item_id} Qty:{self.quantity}>'
    
    @property
    def formatted_subtotal(self):
        """Return formatted subtotal"""
        return f"₹{self.subtotal:.2f}"
    
    @property
    def unit_price(self):
        """Calculate unit price from subtotal and quantity"""
        if self.quantity > 0:
            return self.subtotal / self.quantity
        return 0.0
    
    @property
    def formatted_unit_price(self):
        """Return formatted unit price"""
        return f"₹{self.unit_price:.2f}"
    
    def to_dict(self):
        """Convert order detail to dictionary"""
        return {
            'order_detail_id': self.order_detail_id,
            'order_id': self.order_id,
            'item_id': self.item_id,
            'item_name': self.menu_item.name if self.menu_item else None,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'subtotal': self.subtotal
        }