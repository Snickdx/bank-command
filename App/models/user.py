from werkzeug.security import check_password_hash, generate_password_hash
from App.database import db

from App.models.commands import DepositCommand
from App.models.commands import WithdrawCommand

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username =  db.Column(db.String(20), nullable=False, unique=True)
    password = db.Column(db.String(256), nullable=False)
    balance = db.Column(db.Float, nullable=False, default=0.0)
    transactions = db.relationship('Transaction', backref='user', lazy=True)

    def __init__(self, username, password, balance=0.0):
        self.username = username
        self.set_password(password)
        self.balance = balance

    def get_json(self):
        return{
            'id': self.id,
            'username': self.username,
            'balance': self.balance
        }

    def set_password(self, password):
        """Create hashed password."""
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        """Check hashed password."""
        return check_password_hash(self.password, password)
    
    def deposit(self, amount, description=None):
        """Deposit money using command pattern"""
        command = DepositCommand(self, amount, description)
        return command.execute()
    
    def withdraw(self, amount, description=None):
        """Withdraw money using command pattern"""
        command = WithdrawCommand(self, amount, description)
        return command.execute()
    
    def get_transactions(self):
        """Get all transactions for this user"""
        return [t.get_json() for t in self.transactions]
    
    def get_balance(self):
        """Get current balance"""
        return self.balance

