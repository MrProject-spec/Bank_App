from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base


class TransactionDB(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint(
            """
            (transaction_type = 'deposit'    AND from_account IS NULL     AND to_account IS NOT NULL) OR
            (transaction_type = 'withdrawal' AND from_account IS NOT NULL AND to_account IS NULL) OR
            (transaction_type = 'transfer'   AND from_account IS NOT NULL AND to_account IS NOT NULL
                                             AND from_account <> to_account)
            """,
            name="check_transaction_type_accounts",
        ),
        CheckConstraint("amount > 0", name="positive_amount"),
    )
    transaction_id: Mapped[int] = mapped_column(
        BigInteger, Identity(), primary_key=True
    )  # Identity is for not specifying Id yourself for new users
    from_account: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("accounts.account_id")
    )
    to_account: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("accounts.account_id")
    )
    transaction_type: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )  # func call function of date inside sqlalchemy
