from datetime import datetime
from App.database import db


class Transaction(db.Model):
    """Model to store all banking transactions"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # 'deposit' or 'withdraw'
    amount = db.Column(db.Float, nullable=False)
    balance_before = db.Column(db.Float, nullable=False)
    balance_after = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    description = db.Column(db.String(255))
    
    def __init__(self, user_id, transaction_type, amount, balance_before, balance_after, description=None):
        self.user_id = user_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.balance_before = balance_before
        self.balance_after = balance_after
        self.description = description
    
    def get_json(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'transaction_type': self.transaction_type,
            'amount': self.amount,
            'balance_before': self.balance_before,
            'balance_after': self.balance_after,
            'timestamp': self.timestamp.isoformat(),
            'description': self.description
        }
    
    def __repr__(self):
        return f'<Transaction {self.id}: {self.transaction_type} ${self.amount} for User {self.user_id}>'

