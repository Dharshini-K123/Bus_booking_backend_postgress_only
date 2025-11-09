# app/crud/payment_crud.py
from sqlalchemy.orm import Session
from datetime import date
from decimal import Decimal

from app.models.payment_models import Transaction
from app.models.booking_models import Refund, RescheduleRequest
from fastapi import HTTPException

def create_transaction(db: Session, transaction_data):
    # transaction_data: TransactionCreate Pydantic
    t = Transaction(
        booking_id=transaction_data.booking_id,
        payment_mode_id=transaction_data.payment_mode_id,
        date=date.today(),
        amount=Decimal(transaction_data.amount),
        status=transaction_data.status or "Success",
        purpose=transaction_data.purpose,
        reference_id=transaction_data.reference_id
    )
    db.add(t)
    db.commit()
    db.refresh(t)

    # Post-payment hooks:
    # If purpose == 'reschedule', mark corresponding reschedule as Paid (reference_id expected)
    if transaction_data.purpose == "reschedule" and transaction_data.reference_id:
        rr = db.query(RescheduleRequest).filter(RescheduleRequest.id == transaction_data.reference_id).first()
        if rr:
            rr.status = "Paid"
            db.commit()
    # If purpose == 'refund', we likely create a transaction representing refund processed — update refund status
    if transaction_data.purpose == "refund" and transaction_data.reference_id:
        rf = db.query(Refund).filter(Refund.refund_id == transaction_data.reference_id).first()
        if rf:
            rf.status = "Processed" if (transaction_data.status == "Success") else "Failed"
            db.commit()

    return t

def update_transaction_status(db: Session, transaction_id: int, new_status: str):
    transaction = db.query(Transaction).filter(Transaction.transaction_id == transaction_id).first()
    if not transaction:
        return None
    transaction.status = new_status
    db.commit()
    db.refresh(transaction)
    return transaction
