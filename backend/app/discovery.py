"""ONVIF discovery placeholder.

WS-Discovery uses multicast and normally only works on the same LAN/VLAN as cameras.
The first MVP exposes an explicit endpoint that explains this limitation; active
discovery will be added with a tested WS-Discovery implementation and timeouts.
"""
from fastapi import APIRouter

router = APIRouter(prefix="/api/discovery", tags=["discovery"])

@router.get("/status")
def discovery_status():
    return {
        "available": False,
        "method": "ONVIF WS-Discovery",
        "message": "A descoberta automática será habilitada na próxima etapa. Execute o agente na mesma rede da câmera."
    }
