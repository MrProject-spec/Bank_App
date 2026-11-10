from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base


class AccountsDB(Base):
    __tablename__ = "accounts"

    __table_args__ = (
        CheckConstraint(
            "account_name IN ('Personal', 'Business','Savings')",
            name="check_account_name",
        ),
        CheckConstraint(
            "currency IN ('JPY', 'EUR','USD', 'GBP')", name="check_currency"
        ),
        CheckConstraint("balance >= 0", name="positive_balance"),
    )

    account_id: Mapped[int] = mapped_column(
        BigInteger, Identity(), primary_key=True
    )  # Identity is for not specifying Id yourself for new users
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.user_id"), nullable=False
    )
    account_name: Mapped[str] = mapped_column(String(30), nullable=False)
    currency: Mapped[CHAR] = mapped_column(CHAR(3), nullable=False)
    balance: Mapped[Decimal] = mapped_column(
        Numeric(19, 4), nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )  # func call function of date inside sqlalchemy
