# Arquitetura inicial

## Fluxo de vídeo pretendido
Câmera IP → RTSP na LAN → MediaMTX → WebRTC/HLS → cliente Android/Web.

O backend gerencia cadastro e permissões; não deve atuar como proxy de vídeo em produção sem dimensionamento.

## Descoberta ONVIF
A descoberta WS-Discovery ocorre na mesma rede local/VLAN da câmera. Redes isoladas e roteadores podem bloquear multicast. Descoberta remota exige agente/gateway instalado na rede.

## Acesso remoto
Preferir gateway que inicia conexão TLS de saída para o serviço central. Não publicar RTSP diretamente na internet. Exigir autenticação, autorização por câmera, rotação de segredos e auditoria.

## Limites
ONVIF/RTSP dependem do modelo, firmware e configuração. Câmeras iCSee podem usar P2P proprietário sem interface padrão. Integrações P2P somente por SDK/API oficial autorizada.
