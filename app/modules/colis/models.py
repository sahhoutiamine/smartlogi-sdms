from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Enum as SQLEnum,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import StatutColis


class Colis(Base):
    __tablename__ = "colis"

    __table_args__ = (
        CheckConstraint(
            "poids > 0",
            name="ck_colis_poids_positive"
        ),
        CheckConstraint(
            "prix_livraison >= 0",
            name="ck_colis_prix_positive"
        ),
        CheckConstraint(
            "statut != 'LIVRE' OR "
            "(preuve_livraison IS NOT NULL "
            "AND length(trim(preuve_livraison)) > 0)",
            name="ck_colis_preuve_livraison"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    numero_suivi: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True
    )

    description: Mapped[str] = mapped_column(Text)

    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    prix_livraison: Mapped[Decimal] = mapped_column(
        Numeric(10, 2)
    )

    statut: Mapped[StatutColis] = mapped_column(
        SQLEnum(StatutColis, name="statut_colis"),
        default=StatutColis.CREE,
        server_default="CREE",
        index=True
    )

    # Foreign keys
    client_expediteur_id: Mapped[int] = mapped_column(
        ForeignKey("client_expediteur.id", ondelete="RESTRICT"),
        index=True
    )

    destinataire_id: Mapped[int] = mapped_column(
        ForeignKey("destinataire.id", ondelete="RESTRICT"),
        index=True
    )

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zone.id", ondelete="RESTRICT"),
        index=True
    )

    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreur.id", ondelete="RESTRICT"),
        index=True
    )

    preuve_livraison: Mapped[str | None] = mapped_column(
        String(500)
    )

    # Dates
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    date_collecte: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    date_livraison: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # Relationships
    client_expediteur: Mapped["ClientExpediteur"] = relationship(
        "ClientExpediteur",
        back_populates="colis"
    )

    destinataire: Mapped["Destinataire"] = relationship(
        "Destinataire",
        back_populates="colis"
    )

    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="colis"
    )

    livreur: Mapped["Livreur | None"] = relationship(
        "Livreur",
        back_populates="colis"
    )

    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        passive_deletes="all"
    )