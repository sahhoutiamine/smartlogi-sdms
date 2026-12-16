from datetime import datetime

from sqlalchemy import String, Text, Boolean, DateTime, func, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zone"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[str] = mapped_column(String(100))
    ville: Mapped[str] = mapped_column(String(100))

    code_postal: Mapped[str | None] = mapped_column(String(10))

    description: Mapped[str | None] = mapped_column(Text)

    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true()
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    livreurs: Mapped[list["Livreur"]] = relationship(
        "Livreur",
        back_populates="zone",
        passive_deletes="all"
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="zone",
        passive_deletes="all"
    )