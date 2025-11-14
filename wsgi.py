import click, pytest, sys
from flask.cli import with_appcontext, AppGroup

from App.database import db, get_migrate
from App.models import User, Transaction, DepositCommand, WithdrawCommand, TransactionInvoker
from App.main import create_app
from App.controllers import ( create_user, get_all_users_json, get_all_users, initialize )


# This commands file allow you to create convenient CLI commands for testing controllers

app = create_app()
migrate = get_migrate(app)

# This command creates and initializes the database
@app.cli.command("init", help="Creates and initializes the database")
def init():
    initialize()
    print('database intialized')

'''
User Commands
'''

# Commands can be organized using groups

# create a group, it would be the first argument of the comand
# eg : flask user <command>
user_cli = AppGroup('user', help='User object commands') 

# Then define the command and any parameters and annotate it with the group (@)
@user_cli.command("create", help="Creates a user")
@click.argument("username", default="rob")
@click.argument("password", default="robpass")
def create_user_command(username, password):
    create_user(username, password)
    print(f'{username} created!')

# this command will be : flask user create bob bobpass

@user_cli.command("list", help="Lists users in the database")
@click.argument("format", default="string")
def list_user_command(format):
    if format == 'string':
        print(get_all_users())
    else:
        print(get_all_users_json())

app.cli.add_command(user_cli) # add the group to the cli

'''
Test Commands
'''

test = AppGroup('test', help='Testing commands') 

@test.command("user", help="Run User tests")
@click.argument("type", default="all")
def user_tests_command(type):
    if type == "unit":
        sys.exit(pytest.main(["-k", "UserUnitTests"]))
    elif type == "int":
        sys.exit(pytest.main(["-k", "UserIntegrationTests"]))
    else:
        sys.exit(pytest.main(["-k", "App"]))
    

app.cli.add_command(test)

'''
Banking Commands
'''

bank_cli = AppGroup('bank', help='Banking transaction commands')

@bank_cli.command("deposit", help="Deposit money to a user's account")
@click.argument("username")
@click.argument("amount", type=float)
@click.option("--description", "-d", default=None, help="Transaction description")
def deposit_command(username, amount, description):
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f'Error: User "{username}" not found!')
            return
        
        success, message = user.deposit(amount, description)
        if success:
            print(f'✓ {message}')
        else:
            print(f'✗ {message}')

@bank_cli.command("withdraw", help="Withdraw money from a user's account")
@click.argument("username")
@click.argument("amount", type=float)
@click.option("--description", "-d", default=None, help="Transaction description")
def withdraw_command(username, amount, description):
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f'Error: User "{username}" not found!')
            return
        
        success, message = user.withdraw(amount, description)
        if success:
            print(f'✓ {message}')
        else:
            print(f'✗ {message}')

@bank_cli.command("balance", help="Check a user's account balance")
@click.argument("username")
def balance_command(username):
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f'Error: User "{username}" not found!')
            return
        
        balance = user.get_balance()
        print(f'Balance for {username}: ${balance:.2f}')

@bank_cli.command("transactions", help="View transaction history for a user")
@click.argument("username")
@click.option("--limit", "-l", default=None, type=int, help="Limit number of transactions shown")
def transactions_command(username, limit):
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f'Error: User "{username}" not found!')
            return
        
        transactions = user.get_transactions()
        
        if not transactions:
            print(f'No transactions found for {username}')
            return
        
        print(f'\nTransaction History for {username}')
        print('=' * 100)
        
        if limit:
            transactions = transactions[-limit:]
        
        for trans in transactions:
            print(f"ID: {trans['id']:4} | {trans['timestamp'][:19]} | "
                  f"Type: {trans['transaction_type']:8} | "
                  f"Amount: ${trans['amount']:8.2f} | "
                  f"Balance: ${trans['balance_before']:8.2f} → ${trans['balance_after']:8.2f}")
            if trans['description']:
                print(f"         Description: {trans['description']}")
        
        print('=' * 100)
        print(f'Total transactions: {len(transactions)}')
        print(f'Current balance: ${user.get_balance():.2f}')

@bank_cli.command("demo", help="Run a demonstration of the banking system")
@click.argument("username", default="demo_user")
def demo_command(username):
    with app.app_context():
        # Create or get demo user
        user = User.query.filter_by(username=username).first()
        if not user:
            user = User(username=username, password="demo123", balance=0.0)
            db.session.add(user)
            db.session.commit()
            print(f'Created demo user: {username}')
        else:
            print(f'Using existing user: {username}')
        
        print(f'\n{"="*80}')
        print('Banking Transaction System - Command Pattern Demo')
        print(f'{"="*80}\n')
        
        # Initial balance
        print(f'Initial balance: ${user.get_balance():.2f}\n')
        
        # Demo 1: Basic deposit
        print('--- Demo 1: Basic Deposit ---')
        success, message = user.deposit(1000.00, "Initial deposit")
        print(f'{"✓" if success else "✗"} {message}\n')
        
        # Demo 2: Basic withdrawal
        print('--- Demo 2: Basic Withdrawal ---')
        success, message = user.withdraw(150.00, "Groceries")
        print(f'{"✓" if success else "✗"} {message}\n')
        
        # Demo 3: Command Pattern with Invoker
        print('--- Demo 3: Using Command Pattern with Invoker ---')
        invoker = TransactionInvoker()
        
        commands = [
            DepositCommand(user, 500.00, "Paycheck"),
            WithdrawCommand(user, 200.00, "Rent"),
            WithdrawCommand(user, 75.00, "Utilities"),
            DepositCommand(user, 50.00, "Refund")
        ]
        
        for cmd in commands:
            success, message = invoker.execute_command(cmd)
            print(f'{"✓" if success else "✗"} {message}')
        
        print(f'\nTotal commands executed: {len(invoker.get_history())}')
        
        # Demo 4: Try insufficient funds
        print('\n--- Demo 4: Testing Insufficient Funds Protection ---')
        success, message = user.withdraw(10000.00, "Large withdrawal")
        print(f'{"✓" if success else "✗"} {message}')
        
        # Demo 5: Try negative amount
        print('\n--- Demo 5: Testing Negative Amount Validation ---')
        success, message = user.deposit(-50.00, "Invalid deposit")
        print(f'{"✓" if success else "✗"} {message}')
        
        # Final summary
        print(f'\n{"="*80}')
        print('Demo Complete!')
        print(f'{"="*80}')
        print(f'Final balance: ${user.get_balance():.2f}')
        transactions = user.get_transactions()
        print(f'Total transactions: {len(transactions)}')
        print(f'\nView full transaction history with: flask bank transactions {username}')

app.cli.add_command(bank_cli)