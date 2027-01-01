"""LAN ONVIF discovery using WS-Discovery Probe over UDP multicast.

Run the API on the same LAN as the cameras. Container bridge networks often block
multicast; use host networking or run the discovery agent directly on the LAN.
"""
import asyncio
import socket
import uuid
import xml.etree.ElementTree as ET
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/discovery", tags=["discovery"])
WSD_NS = "http://schemas.xmlsoap.org/ws/2005/04/discovery"
SOAP_NS = "http://www.w3.org/2003/05/soap-envelope"
ONVIF_TYPE = "http://www.onvif.org/ver10/network/wsdl"

def _probe(timeout: float) -> list[dict]:
    message_id = f"urn:uuid:{uuid.uuid4()}"
    envelope = f"""<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="{SOAP_NS}" xmlns:a="http://schemas.xmlsoap.org/ws/2004/08/addressing" xmlns:d="{WSD_NS}" xmlns:dn="{ONVIF_TYPE}">
<s:Header><a:MessageID>{message_id}</a:MessageID><a:To>urn:schemas-xmlsoap-org:ws:2005:04:discovery</a:To><a:Action>{WSD_NS}/Probe</a:Action></s:Header>
<s:Body><d:Probe><d:Types>dn:NetworkVideoTransmitter</d:Types></d:Probe></s:Body></s:Envelope>""".encode()
    results: dict[str, dict] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        sock.settimeout(0.25)
        sock.sendto(envelope, ("239.255.255.250", 3702))
        loop = asyncio.get_event_loop()
        # Socket timeout is short; total deadline bounds the scan.
        deadline = loop.time() + timeout
        while loop.time() < deadline:
            try:
                data, addr = sock.recvfrom(65535)
            except socket.timeout:
                continue
            try:
                root = ET.fromstring(data)
            except ET.ParseError:
                continue
            xaddrs = []
            scopes = []
            types = []
            endpoint = ""
            for elem in root.iter():
                tag = elem.tag.rsplit("}", 1)[-1]
                value = (elem.text or "").strip()
                if tag == "XAddrs" and value:
                    xaddrs.extend(value.split())
                elif tag == "Scopes" and value:
                    scopes.extend(value.split())
                elif tag == "Types" and value:
                    types.extend(value.split())
                elif tag == "Address" and value.startswith("urn:uuid:"):
                    endpoint = value
            key = endpoint or (xaddrs[0] if xaddrs else addr[0])
            if key not in results:
                results[key] = {
                    "endpoint": endpoint or None,
                    "source_ip": addr[0],
                    "xaddrs": xaddrs,
                    "types": types,
                    "scopes": scopes,
                }
    finally:
        sock.close()
    return list(results.values())

@router.get("/status")
def discovery_status():
    return {"available": True, "method": "ONVIF WS-Discovery", "message": "A descoberta envia Probe multicast na rede local. Execute o serviço na mesma LAN/VLAN das câmeras."}

@router.post("/scan")
async def scan_cameras(timeout: float = Query(default=3.0, ge=1.0, le=8.0)):
    try:
        devices = await asyncio.to_thread(_probe, timeout)
    except OSError as exc:
        raise HTTPException(status_code=503, detail=f"Falha na descoberta multicast: {exc}") from exc
    return {"count": len(devices), "devices": devices, "note": "A descoberta não autentica nem valida o stream. Confirme o modelo e habilite ONVIF na câmera."}
