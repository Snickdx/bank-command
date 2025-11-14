from abc import ABC, abstractmethod
from App.database import db
from App.models.transaction import Transaction


class BankingCommand(ABC):
    """Abstract base class for banking commands (Command Pattern)"""
    
    def __init__(self, user, amount, description=None):
        self.user = user
        self.amount = amount
        self.description = description
        self.transaction = None
    
    @abstractmethod
    def execute(self):
        """Execute the command"""
        pass
    
    @abstractmethod
    def can_execute(self):
        """Check if command can be executed"""
        pass
    
    def get_transaction(self):
        """Get the transaction record created by this command"""
        return self.transaction


class DepositCommand(BankingCommand):
    """Command for depositing money into an account"""
    
    def can_execute(self):
        """Check if deposit can be executed"""
        if self.amount <= 0:
            return False, "Deposit amount must be positive"
        return True, "Valid deposit"
    
    def execute(self):
        """Execute the deposit"""
        can_exec, message = self.can_execute()
        if not can_exec:
            return False, message
        
        # Record balance before transaction
        balance_before = self.user.balance
        
        # Perform deposit
        self.user.balance += self.amount
        
        # Create transaction record
        self.transaction = Transaction(
            user_id=self.user.id,
            transaction_type='deposit',
            amount=self.amount,
            balance_before=balance_before,
            balance_after=self.user.balance,
            description=self.description or f"Deposit of ${self.amount:.2f}"
        )
        
        db.session.add(self.transaction)
        db.session.commit()
        
        return True, f"Successfully deposited ${self.amount:.2f}. New balance: ${self.user.balance:.2f}"


class WithdrawCommand(BankingCommand):
    """Command for withdrawing money from an account"""
    
    def can_execute(self):
        """Check if withdrawal can be executed"""
        if self.amount <= 0:
            return False, "Withdrawal amount must be positive"
        if self.user.balance < self.amount:
            return False, f"Insufficient funds. Current balance: ${self.user.balance:.2f}"
        return True, "Valid withdrawal"
    
    def execute(self):
        """Execute the withdrawal"""
        can_exec, message = self.can_execute()
        if not can_exec:
            return False, message
        
        # Record balance before transaction
        balance_before = self.user.balance
        
        # Perform withdrawal
        self.user.balance -= self.amount
        
        # Create transaction record
        self.transaction = Transaction(
            user_id=self.user.id,
            transaction_type='withdraw',
            amount=self.amount,
            balance_before=balance_before,
            balance_after=self.user.balance,
            description=self.description or f"Withdrawal of ${self.amount:.2f}"
        )
        
        db.session.add(self.transaction)
        db.session.commit()
        
        return True, f"Successfully withdrew ${self.amount:.2f}. New balance: ${self.user.balance:.2f}"


class TransactionInvoker:
    """Invoker class to execute banking commands"""
    
    def __init__(self):
        self.history = []
    
    def execute_command(self, command):
        """Execute a banking command and store in history"""
        success, message = command.execute()
        if success:
            self.history.append(command)
        return success, message
    
    def get_history(self):
        """Get command execution history"""
        return self.history

