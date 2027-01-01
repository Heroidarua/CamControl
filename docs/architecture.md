# Arquitetura inicial

## Fluxo de vídeo pretendido
Câmera IP → RTSP na LAN → MediaMTX → WebRTC/HLS → cliente Android/Web.

O backend gerencia cadastro e permissões; não deve atuar como proxy de vídeo em produção sem dimensionamento.

## Descoberta ONVIF
A API envia WS-Discovery Probe por multicast UDP para 239.255.255.250:3702. Execute o serviço na mesma LAN/VLAN da câmera. Redes isoladas, VLANs, Wi-Fi guest e firewalls podem bloquear multicast. Docker bridge pode não encaminhar multicast; para testes de descoberta, execute a API no host ou use host networking no Linux.

A descoberta retorna endereços anunciados pelo dispositivo. Isso não significa que o stream esteja acessível, nem que a câmera aceite credenciais ou ofereça RTSP.

## Acesso remoto
Preferir gateway que inicia conexão TLS de saída para o serviço central. Não publicar RTSP diretamente na internet. Exigir autenticação, autorização por câmera, rotação de segredos e auditoria.

## Segredos
Defina CAMCONTROL_ENCRYPTION_KEY com uma chave Fernet persistente. Perder ou trocar a chave impede recuperar as URLs RTSP salvas. Nunca envie .env ao Git.

Gere uma chave:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## Limites
ONVIF/RTSP dependem do modelo, firmware e configuração. Câmeras iCSee podem usar P2P proprietário sem interface padrão. Integrações P2P somente por SDK/API oficial autorizada.
