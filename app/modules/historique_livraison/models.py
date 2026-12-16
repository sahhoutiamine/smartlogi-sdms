from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import StatutColis


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id: Mapped[int] = mapped_column(primary_key=True)

    colis_id: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="RESTRICT"),
        index=True
    )

    ancien_statut: Mapped[StatutColis | None] = mapped_column(
        SQLEnum(StatutColis, name="statut_colis")
    )

    nouveau_statut: Mapped[StatutColis] = mapped_column(
        SQLEnum(StatutColis, name="statut_colis")
    )

    commentaire: Mapped[str | None] = mapped_column(Text)

    localisation: Mapped[str | None] = mapped_column(
        String(255)
    )

    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    colis: Mapped["Colis"] = relationship(
        "Colis",
        back_populates="historiques"
    )