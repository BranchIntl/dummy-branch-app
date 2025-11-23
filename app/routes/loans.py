from flask import Blueprint, jsonify, request, abort, current_app
from sqlalchemy import select
from uuid import UUID
from decimal import Decimal

from ..db import SessionContext
from ..models import Loan
from ..schemas import CreateLoanRequest, LoanOut

bp = Blueprint("loans", __name__)

@bp.route("/loans", methods=["GET"])
def list_loans():
    current_app.logger.info("List loans endpoint called")
    with SessionContext() as session:
        result = session.execute(select(Loan).order_by(Loan.created_at.desc()))
        loans = [
            LoanOut.model_validate(obj, from_attributes=True).model_dump()
            for obj in result.scalars().all()
        ]
    current_app.logger.info("Fetched %d loans from the database", len(loans))
    return jsonify(loans)

@bp.route("/loans/<id>", methods=["GET"])
def get_loan(id: str):
    current_app.logger.info("Get loan endpoint called with id=%s", id)
    try:
        loan_id = UUID(id)
    except Exception:
        current_app.logger.warning("Invalid loan id: %s", id)
        abort(400, description="Invalid loan id")

    with SessionContext() as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            current_app.logger.warning("Loan not found: %s", id)
            abort(404)
        current_app.logger.info("Loan retrieved: %s", id)
        return jsonify(LoanOut.model_validate(loan, from_attributes=True).model_dump())

@bp.route("/loans", methods=["POST"])
def create_loan():
    current_app.logger.info("Create loan endpoint called")
    payload = request.get_json(silent=True) or {}
    current_app.logger.debug("Payload received: %s", payload)
    try:
        data = CreateLoanRequest(**payload)
    except Exception as e:
        current_app.logger.warning("Invalid payload: %s", e)
        abort(400, description=str(e))

    with SessionContext() as session:
        loan = Loan(
            borrower_id=data.borrower_id,
            amount=Decimal(str(data.amount)),
            currency=data.currency.upper(),
            term_months=data.term_months,
            interest_rate_apr=(Decimal(str(data.interest_rate_apr)) if data.interest_rate_apr is not None else None),
            status="pending",
        )
        session.add(loan)
        session.flush()
        current_app.logger.info(
            "Loan created: id=%s, borrower_id=%s, amount=%s %s",
            loan.id, loan.borrower_id, loan.amount, loan.currency
        )
        return jsonify(LoanOut.model_validate(loan, from_attributes=True).model_dump()), 201
