from datetime import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Destinataire(Base):
    __tablename__ = "destinataire"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))

    telephone: Mapped[str] = mapped_column(String(20))

    email: Mapped[str | None] = mapped_column(String(255))

    adresse: Mapped[str] = mapped_column(String(255))
    ville: Mapped[str] = mapped_column(String(100))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="destinataire",
        passive_deletes="all"
    )