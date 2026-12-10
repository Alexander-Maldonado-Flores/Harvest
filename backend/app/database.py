# Harvest Database Initialization and Demo Data

from pathlib import Path
from datetime import date, timedelta

import click

from flask import current_app
from flask.cli import with_appcontext

from app.extensions import db
from app import models

from app.models import (
    User,
    Account,
    Bucket,
    Goal,
    Transaction,
    Allocation,
    ScheduledTransaction
)


DEMO_DISPLAY_NAME = "Harvest Demo"

# Registers a Flask command that initializes missing database
# tables using the application's SQLAlchemy models.

@click.command("init-db")
@with_appcontext
def init_db():
    """Create missing Harvest database tables."""

    db.create_all()

    click.echo(
        "Harvest database initialized successfully."
    )

# Registers a command for generating synthetic financial records
# for testing and demonstration purposes.

@click.command("seed-demo")
@with_appcontext
def seed_demo():
    """Populate an empty local database with synthetic data."""

    # Determines the expected database location to prevent demonstration
    # data from being inserted into another database.

    expected_path = (
        Path(current_app.instance_path) / "harvest.db"
    ).resolve()

    # Verifies that the configured database is persistent rather than a
    # temporary in-memory database.

    database = db.engine.url.database

    if not database or database == ":memory:":

        raise click.ClickException(
            "A persistent local database is required."
        )

    # Stops seeding if the configured database does not match the expected
    # local Harvest database.

    if Path(database).resolve() != expected_path:

        raise click.ClickException(
            "Unexpected database location. Seeding stopped."
        )

    database_models = (
        User,
        Account,
        Bucket,
        Goal,
        Transaction,
        Allocation,
        ScheduledTransaction
    )

    # Checks every database table before inserting demo data.
    # Stops the operation if any existing records are found.

    for model in database_models:

        if model.query.first() is not None:

            raise click.ClickException(
                "Database is not empty. No records were changed."
            )

    today = date.today()

    try:

        # Create synthetic demonstration identity.

        user = User(
            display_name=DEMO_DISPLAY_NAME
        )


        db.session.add(user)

        # Flushes the session to obtain the generated user ID without
        # committing the demonstration data.

        db.session.flush()

        user_id = user.id

        # Create demonstration financial accounts with opening balances
        # stored as integer cents to maintain money precision.

        checking = Account(
            user_id=user_id,
            name="Checking",
            account_type="checking",
            opening_balance_cents=200000
        )

        savings = Account(
            user_id=user_id,
            name="Savings",
            account_type="savings",
            opening_balance_cents=25000
        )

        db.session.add_all([
            checking,
            savings
        ])

        db.session.flush()

        # Create savings buckets.

        emergency = Bucket(
            user_id=user_id,
            name="Emergency Fund"
        )

        vacation = Bucket(
            user_id=user_id,
            name="Vacation Fund"
        )

        laptop = Bucket(
            user_id=user_id,
            name="New Laptop"
        )

        db.session.add_all([
            emergency,
            vacation,
            laptop
        ])

        db.session.flush()

        # Creates historical deposits and withdrawals representing
        # completed financial activity for the demonstration accounts.

        paycheck = Transaction(
            user_id=user_id,
            account_id=checking.id,
            transaction_type="deposit",
            amount_cents=150000,
            transaction_date=today - timedelta(days=7),
            description="Paycheck"
        )

        rent = Transaction(
            user_id=user_id,
            account_id=checking.id,
            transaction_type="withdrawal",
            amount_cents=80000,
            transaction_date=today - timedelta(days=5),
            description="Rent"
        )

        groceries = Transaction(
            user_id=user_id,
            account_id=checking.id,
            transaction_type="withdrawal",
            amount_cents=45000,
            transaction_date=today - timedelta(days=2),
            description="Groceries and expenses"
        )

        savings_deposit = Transaction(
            user_id=user_id,
            account_id=savings.id,
            transaction_type="deposit",
            amount_cents=275000,
            transaction_date=today - timedelta(days=3),
            description="Savings contributions"
        )

        db.session.add_all([
            paycheck,
            rent,
            groceries,
            savings_deposit
        ])

        db.session.flush()

        # Distributes funds from an existing savings transaction into
        # seperate buckets without increasing total account balances.

        allocations = [
            Allocation(
                user_id=user_id,
                transaction_id=savings_deposit.id,
                bucket_id=emergency.id,
                amount_cents=150000
            ),
            Allocation(
                user_id=user_id,
                transaction_id=savings_deposit.id,
                bucket_id=vacation.id,
                amount_cents=75000
            ),
            Allocation(
                user_id=user_id,
                transaction_id=savings_deposit.id,
                bucket_id=laptop.id,
                amount_cents=50000
            )
        ]

        db.session.add_all(allocations)

        # Creates financial targets associated with savings buckets,
        # including target amounts and expected completion dates.

        goals = [
            Goal(
                user_id=user_id,
                bucket_id=emergency.id,
                name="Emergency Fund",
                target_amount_cents=500000,
                target_date=today + timedelta(days=365)
            ),
            Goal(
                user_id=user_id,
                bucket_id=vacation.id,
                name="Vacation Fund",
                target_amount_cents=150000,
                target_date=today + timedelta(days=180)
            ),
            Goal(
                user_id=user_id,
                bucket_id=laptop.id,
                name="New Laptop",
                target_amount_cents=100000,
                target_date=today + timedelta(days=90)
            )
        ]

        db.session.add_all(goals)

        # Create recurring future deposits and withdrawals
        # for financial scheduling and projection calculations.

        schedules = [
            ScheduledTransaction(
                user_id=user_id,
                account_id=checking.id,
                transaction_type="deposit",
                amount_cents=150000,
                frequency="biweekly",
                start_date=today + timedelta(days=4),
                description="Recurring paycheck"
            ),
            ScheduledTransaction(
                user_id=user_id,
                account_id=checking.id,
                transaction_type="withdrawal",
                amount_cents=80000,
                frequency="monthly",
                start_date=today + timedelta(days=1),
                description="Monthly rent"
            ),
            ScheduledTransaction(
                user_id=user_id,
                account_id=checking.id,
                transaction_type="withdrawal",
                amount_cents=15000,
                frequency="monthly",
                start_date=today + timedelta(days=15),
                description="Monthly insurance"
            ),
            ScheduledTransaction(
                user_id=user_id,
                account_id=savings.id,
                transaction_type="deposit",
                amount_cents=20000,
                frequency="monthly",
                start_date=today + timedelta(days=7),
                description="Additional savings contribution"
            )
        ]

        db.session.add_all(schedules)

        # Commits the demonstration records after all required database
        # objects have been created successfully.

        db.session.commit()

    # Rolls back uncommitted changes if an error occurs, preventing
    # partially saved demonstration data.

    except Exception:

        db.session.rollback()
        raise

    click.echo(
        "Harvest synthetic demonstration data created."
    )

    click.echo(f"DEMO_USER_ID={user_id}")
    click.echo("Users: 1")
    click.echo("Accounts: 2")
    click.echo("Buckets: 3")
    click.echo("Goals: 3")
    click.echo("Transactions: 4")
    click.echo("Allocations: 3")
    click.echo("Scheduled transactions: 4")

# Registers database management commands with the Flask application
# so devs can execute them from the command line.

def init_app(app):

    app.cli.add_command(init_db)
    app.cli.add_command(seed_demo)