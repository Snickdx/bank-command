# Banking Transaction System

A Flask application implementing a banking transaction system using the **Command Pattern** design pattern. Users can deposit and withdraw funds with full transaction tracking and audit trail.

## Overview

This system demonstrates the Command Pattern by encapsulating banking operations (deposit, withdraw) as command objects. Each transaction is validated, executed, and logged in the database with complete before/after balance tracking.

## Class Diagram

The system architecture clearly separates **SQLAlchemy Models** (database-coupled) from **Pure Python Classes** (business logic). This separation enables better testability, maintainability, and adherence to the Single Responsibility Principle.

![Class Diagram](class.png)

**Key Components:**
- **🟣 db.Model**: SQLAlchemy base class provided by Flask-SQLAlchemy
- **🔵 User & Transaction**: Database models that inherit from db.Model
- **🟠 BankingCommand**: Abstract base class (ABC) defining the command interface
- **🟢 DepositCommand & WithdrawCommand**: Concrete command implementations
- **🟢 TransactionInvoker**: Optional command executor for advanced patterns

## Dependencies

* Python3/pip3
* Flask & Flask-SQLAlchemy
* All packages listed in requirements.txt

## Installation

```bash
$ pip install -r requirements.txt
```

## Quick Start

```bash
# Initialize the database
$ flask init

# Create a user
$ flask user create john johnpass

# Perform banking operations
$ flask bank deposit john 1000.00 --description "Initial deposit"
$ flask bank withdraw john 250.00 --description "Rent payment"
$ flask bank balance john
$ flask bank transactions john

# Run a complete demonstration
$ flask bank demo
```

## Running the Application

**Development:**
```bash
$ flask run
```

**Production:**
```bash
$ gunicorn wsgi:app
```

## Key Features

- **Transaction Tracking**: All deposits and withdrawals are logged with timestamps, amounts, and balance changes
- **Command Pattern Implementation**: Banking operations use the Command design pattern for flexibility and extensibility
- **Balance Management**: Users have account balances that are updated atomically with each transaction
- **Transaction History**: Complete audit trail of all banking operations
- **Built-in Validation**: Prevents negative amounts and overdrafts with descriptive error messages
- **CLI Interface**: Easy-to-use Flask commands for testing and operations

## Architecture

### Command Pattern Structure

```
User (Receiver)
  └── has balance
  └── has transactions
  └── provides deposit() and withdraw() convenience methods

BankingCommand (Abstract Command)
  ├── DepositCommand (Concrete Command)
  └── WithdrawCommand (Concrete Command)

TransactionInvoker (Optional Invoker)
  └── executes commands
  └── maintains history

Transaction (Database Model)
  └── records all operations
```

### Models

**User Model** - Extended with banking capabilities:
- `balance`: Current account balance (Float, default 0.0)
- `transactions`: Relationship to all user transactions
- Methods: `deposit()`, `withdraw()`, `get_balance()`, `get_transactions()`

**Transaction Model** - Stores all banking transactions:
- `id`, `user_id`, `transaction_type`, `amount`
- `balance_before`, `balance_after`, `timestamp`, `description`

**Command Classes:**
- `BankingCommand` - Abstract base class defining the command interface
- `DepositCommand` - Handles deposits with validation
- `WithdrawCommand` - Handles withdrawals with overdraft protection
- `TransactionInvoker` - Optional invoker for command history tracking

## Command Pattern: Detailed Explanation

### What is the Command Pattern?

The **Command Pattern** is a behavioral design pattern that encapsulates a request as an object. This allows you to:
- Parameterize clients with different requests
- Queue or log requests
- Support undoable operations

### How It Works in This System

Our implementation follows the classic Command Pattern structure:

#### 1. **Command Interface** (`BankingCommand`)
Abstract base class that defines the contract all commands must follow:
```python
class BankingCommand(ABC):
    def __init__(self, user, amount, description=None):
        self.user = user
        self.amount = amount
        self.description = description
    
    @abstractmethod
    def execute(self):
        """Execute the command"""
        pass
    
    @abstractmethod
    def can_execute(self):
        """Validate before execution"""
        pass
```

#### 2. **Concrete Commands** (`DepositCommand`, `WithdrawCommand`)
Each command encapsulates a specific operation:
```python
class DepositCommand(BankingCommand):
    def can_execute(self):
        # Validation: amount must be positive
        if self.amount <= 0:
            return False, "Deposit amount must be positive"
        return True, "Valid deposit"
    
    def execute(self):
        # Check validation
        can_exec, message = self.can_execute()
        if not can_exec:
            return False, message
        
        # Execute the operation
        balance_before = self.user.balance
        self.user.balance += self.amount
        
        # Create audit record
        self.transaction = Transaction(...)
        db.session.add(self.transaction)
        db.session.commit()
        
        return True, "Success message"
```

#### 3. **Receiver** (`User`)
The object that performs the actual work:
```python
class User(db.Model):
    # ... database fields ...
    
    def deposit(self, amount, description=None):
        """Convenience method that uses command internally"""
        command = DepositCommand(self, amount, description)
        return command.execute()
```

#### 4. **Invoker** (`TransactionInvoker`) - Optional
Executes commands and maintains history:
```python
class TransactionInvoker:
    def __init__(self):
        self.history = []
    
    def execute_command(self, command):
        success, message = command.execute()
        if success:
            self.history.append(command)
        return success, message
```

### Why Use the Command Pattern Here?

#### **1. Separation of Concerns**
- **Business Logic** (Commands): Pure Python, no database coupling
- **Data Persistence** (Models): SQLAlchemy models handle database operations
- Commands can be tested without a database

#### **2. Validation Before Execution**
```python
# Commands validate before executing
command = WithdrawCommand(user, 1000.00)
can_execute, message = command.can_execute()
if can_execute:
    success, result = command.execute()
```

#### **3. Audit Trail**
Every command execution creates a `Transaction` record:
- Who performed the action (user_id)
- What action was performed (transaction_type)
- When it happened (timestamp)
- Balance before and after
- Optional description

#### **4. Extensibility**
Adding new transaction types is easy:
```python
class TransferCommand(BankingCommand):
    def __init__(self, from_user, to_user, amount, description=None):
        # New command type without modifying existing code
        ...
```

#### **5. Undo/Redo Capability** (Foundation)
The pattern lays groundwork for reversible operations:
```python
class DepositCommand(BankingCommand):
    def undo(self):
        # Reverse the deposit
        self.user.balance -= self.amount
        # Create reversal transaction
        ...
```

#### **6. Command Queuing**
Commands can be queued and executed later:
```python
invoker = TransactionInvoker()
commands = [
    DepositCommand(user, 1000.00, "Salary"),
    WithdrawCommand(user, 500.00, "Rent"),
    WithdrawCommand(user, 100.00, "Utilities")
]

for cmd in commands:
    invoker.execute_command(cmd)
```

### Real-World Benefits

#### **Testability**
Commands can be unit tested without a database:
```python
def test_deposit_validation():
    user = MockUser(balance=100.0)
    cmd = DepositCommand(user, -50.00)
    can_exec, msg = cmd.can_execute()
    assert can_exec == False
    assert "positive" in msg.lower()
```

#### **Maintainability**
Each command is a single, focused class:
- Easy to understand
- Easy to modify
- Doesn't affect other commands

#### **Flexibility**
Switch between direct execution or invoker-based execution:
```python
# Direct execution
user.deposit(100.00)

# Or via invoker for history tracking
invoker = TransactionInvoker()
invoker.execute_command(DepositCommand(user, 100.00))
```

### Pattern Usage Summary

| Component | Type | Responsibility |
|-----------|------|---------------|
| `BankingCommand` | Abstract Command | Defines command interface |
| `DepositCommand` | Concrete Command | Encapsulates deposit logic |
| `WithdrawCommand` | Concrete Command | Encapsulates withdrawal logic |
| `User` | Receiver | Performs actual balance updates |
| `TransactionInvoker` | Invoker (Optional) | Executes and tracks commands |
| `Transaction` | Database Model | Persists transaction history |

## Programmatic Usage

### Basic Usage

```python
from App.models import User

# Get user
user = User.query.filter_by(username='john').first()

# Deposit money
success, message = user.deposit(100.00, "Initial deposit")
print(message)  # "Successfully deposited $100.00. New balance: $100.00"

# Withdraw money
success, message = user.withdraw(25.50, "ATM withdrawal")
print(message)  # "Successfully withdrew $25.50. New balance: $74.50"

# Check balance
balance = user.get_balance()
print(f"Balance: ${balance:.2f}")

# Get transaction history
transactions = user.get_transactions()
for trans in transactions:
    print(trans)
```

### Advanced: Using Command Pattern Directly

```python
from App.models import DepositCommand, WithdrawCommand, TransactionInvoker

# Create commands
deposit_cmd = DepositCommand(user, 500.00, "Paycheck")
withdraw_cmd = WithdrawCommand(user, 150.00, "Rent")

# Check if command can execute
can_execute, message = withdraw_cmd.can_execute()
if can_execute:
    success, message = withdraw_cmd.execute()
    print(message)

# Using invoker for command history
invoker = TransactionInvoker()
success, message = invoker.execute_command(deposit_cmd)
print(f"Commands executed: {len(invoker.get_history())}")
```

### Error Handling

Built-in validation prevents common errors:

```python
# Insufficient funds
success, message = user.withdraw(10000.00)
# Returns: (False, "Insufficient funds. Current balance: $100.00")

# Negative amounts
success, message = user.deposit(-50.00)
# Returns: (False, "Deposit amount must be positive")
```

## CLI Commands Reference

### User Management
```bash
$ flask user create <username> <password>   # Create a new user
$ flask user list                           # List all users
```

### Banking Operations
```bash
$ flask bank deposit <username> <amount> [--description "text"]
$ flask bank withdraw <username> <amount> [--description "text"]
$ flask bank balance <username>
$ flask bank transactions <username> [--limit 10]
$ flask bank demo [username]
```

### Examples
```bash
# Setup
$ flask init
$ flask user create alice alicepass

# Banking operations
$ flask bank deposit alice 1000.00 --description "Salary"
$ flask bank withdraw alice 250.00 --description "Rent"
$ flask bank balance alice
$ flask bank transactions alice --limit 5

# Run demonstration
$ flask bank demo
```

## Database Management

### Initial Setup
```bash
$ flask init  # Initialize database with tables
```

### Migrations (when models change)
```bash
$ flask db init      # First time only
$ flask db migrate   # Create migration
$ flask db upgrade   # Apply migration
```

## Testing

Run tests with pytest:
```bash
$ pytest
$ flask test user    # Run user-specific tests
```

## Future Enhancements

Potential extensions to the banking system:

1. **Transfer Command**: Transfer money between users
2. **Undo/Redo Operations**: Implement reversible transactions
3. **Transaction Limits**: Daily/monthly spending limits
4. **Interest Calculation**: Automated interest payments
5. **Transaction Fees**: Configurable fee structures
6. **Account Types**: Checking, savings, credit accounts
7. **REST API**: HTTP endpoints for banking operations
8. **Admin Dashboard**: Web interface for monitoring

## Project Structure

```
App/
  models/
    user.py          # User model with banking methods
    transaction.py   # Transaction history model
    commands.py      # Command pattern implementation
  controllers/       # Business logic
  views/            # Web routes
  templates/        # HTML templates
wsgi.py            # CLI commands and app entry point
```