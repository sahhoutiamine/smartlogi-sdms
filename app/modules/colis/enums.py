from enum import Enum


class StatutColis(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    STOCKE = "STOCKE"
    EN_TRANSIT = "EN_TRANSIT"
    EN_LIVRAISON = "EN_LIVRAISON"
    LIVRE = "LIVRE"
    ANNULE = "ANNULE"
    ECHEC_LIVRAISON = "ECHEC_LIVRAISON"
    
    
ALLOWED_TRANSITIONS = {
    StatutColis.CREE: {
        StatutColis.COLLECTE,
        StatutColis.ANNULE
    },

    StatutColis.COLLECTE: {
        StatutColis.STOCKE
    },

    StatutColis.STOCKE: {
        StatutColis.EN_TRANSIT
    },

    StatutColis.EN_TRANSIT: {
        StatutColis.EN_LIVRAISON
    },

    StatutColis.EN_LIVRAISON: {
        StatutColis.LIVRE,
        StatutColis.ECHEC_LIVRAISON
    },

    StatutColis.ECHEC_LIVRAISON: {
        StatutColis.EN_LIVRAISON
    },

    StatutColis.LIVRE: set(),

    StatutColis.ANNULE: set()
}


TERMINAL_STATUSES = {
    StatutColis.LIVRE,
    StatutColis.ANNULE
}