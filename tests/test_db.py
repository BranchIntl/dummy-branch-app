from app import create_app, db
import pytest

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = "your_test_db_uri"  # Use test DB
    with app.app_context():
        yield app

@pytest.fixture
def test_client(app):
    return app.test_client()

def test_db_connection(app):
    """Simple test ensuring the DB connection works."""
    with app.app_context():
        result = db.engine.execute('SELECT 1').scalar()
        assert result == 1

def test_create_loan(app):
    """Test inserting a loan record and querying it."""
    with app.app_context():
        # Replace Loan with your actual model class
        loan = Loan(amount=1000, borrower="test")
        db.session.add(loan)
        db.session.commit()

        fetched_loan = Loan.query.filter_by(borrower="test").first()
        assert fetched_loan is not None
        assert fetched_loan.amount == 1000
