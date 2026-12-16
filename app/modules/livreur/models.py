from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func,
    true
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreur"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str] = mapped_column(String(20))

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zone.id", ondelete="RESTRICT"),
        index=True
    )

    disponible: Mapped[bool] = mapped_column(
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

    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="livreurs"
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="livreur",
        passive_deletes="all"
    )