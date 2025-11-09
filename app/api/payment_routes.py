from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud import payment_crud
from app.dependencies import get_db
from app.schemas.payment import TransactionCreate, TransactionResponse
from app.schemas.payment import PaymentModeCreate


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/mode")
def create_payment_mode(payment_mode_data: PaymentModeCreate, db: Session = Depends(get_db)):
    return payment_crud.create_payment_mode(db, payment_mode_data)



@router.get("/modes")
def get_payment_modes(db: Session = Depends(get_db)):
    return payment_crud.get_all_payment_modes(db)

@router.post("/make", response_model=TransactionResponse)
def make_payment(transaction_data: TransactionCreate, db: Session = Depends(get_db)):
    transaction = payment_crud.create_transaction(db, transaction_data)
    return transaction


