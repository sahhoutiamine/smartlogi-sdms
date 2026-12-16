from datetime import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClientExpediteur(Base):
    __tablename__ = "client_expediteur"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )

    telephone: Mapped[str] = mapped_column(String(20))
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
        back_populates="client_expediteur",
        passive_deletes="all"
    )