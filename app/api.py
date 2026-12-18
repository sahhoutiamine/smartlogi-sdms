from fastapi import APIRouter

from app.modules.client_expediteur.router import router as client_router
from app.modules.destinataire.router import router as destinataire_router
from app.modules.zone.router import router as zone_router
from app.modules.livreur.router import router as livreur_router
from app.modules.colis.router import router as colis_router
from app.modules.historique_livraison.router import router as historique_router
from app.modules.chatbot.router import router as chatbot_router


api_router = APIRouter()

api_router.include_router(client_router)
api_router.include_router(destinataire_router)
api_router.include_router(zone_router)
api_router.include_router(livreur_router)
api_router.include_router(colis_router)
api_router.include_router(historique_router)
api_router.include_router(chatbot_router)