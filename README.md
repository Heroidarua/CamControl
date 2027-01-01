# CamControl

Aplicativo para visualizar e administrar câmeras IP, começando por dispositivos compatíveis com ONVIF e RTSP. O projeto terá cliente Android, painel web e backend de gerenciamento.

> **Estado:** MVP em desenvolvimento. Compatibilidade com câmeras iCSee varia por modelo e firmware. O CamControl não contorna nuvem/P2P proprietário nem autenticação do fabricante.

## MVP

- Cadastro de câmeras por endereço RTSP.
- Descoberta ONVIF WS-Discovery na rede local.
- Gateway MediaMTX preparado para RTSP, HLS e WebRTC.
- Preparação para acesso remoto seguro por gateway com conexão TLS de saída.
- URLs RTSP criptografadas no banco.

## Arquitetura

- Backend: Python 3.12 + FastAPI.
- Banco: SQLite em desenvolvimento; PostgreSQL recomendado em produção.
- Vídeo: MediaMTX.
- Descoberta: ONVIF WS-Discovery.
- Android: Kotlin + Jetpack Compose (estrutura inicial).
- Web: HTML/CSS/JavaScript com Nginx como proxy da API.

## Executar com Docker

```bash
cp .env.example .env
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Cole a chave gerada no campo `CAMCONTROL_ENCRYPTION_KEY` do arquivo `.env`, depois execute:

```bash
docker compose up --build
```

- Painel: http://localhost:8080
- API e documentação: http://localhost:8080/docs
- MediaMTX RTSP: localhost:8554
- MediaMTX HLS: http://localhost:8888
- MediaMTX WebRTC: http://localhost:8889

A chave Fernet precisa ser persistente. Se for perdida ou trocada, as URLs RTSP já armazenadas não poderão ser descriptografadas.

## Descoberta ONVIF

O botão **Procurar câmeras ONVIF** envia um WS-Discovery Probe multicast. O servidor precisa estar na mesma rede local/VLAN das câmeras. Redes Wi-Fi guest, VLANs, firewalls e Docker bridge podem bloquear multicast. Para o primeiro teste, rode o agente/API diretamente no host da mesma LAN.

A descoberta identifica dispositivos que anunciam ONVIF, mas não confirma que o RTSP esteja habilitado nem que as credenciais estejam corretas.

## Segurança e compatibilidade

- Não exponha portas RTSP diretamente à internet.
- Use HTTPS, autenticação forte e autorização antes de liberar acesso remoto.
- Nunca publique URLs RTSP com credenciais.
- Algumas câmeras iCSee oferecem ONVIF/RTSP; outras dependem de P2P proprietário. A compatibilidade deve ser verificada por modelo e firmware.
- Integrações P2P somente por SDK/API oficial autorizada.
- Este MVP ainda não deve ser usado como serviço público ou de produção.

## Estrutura

```
backend/       API FastAPI
web/           painel web e proxy Nginx
android/       estrutura Android
docs/          arquitetura
mediamtx.yml   configuração inicial do gateway de vídeo
```

## Próximas etapas

1. Integração dinâmica de cada câmera RTSP com um path do MediaMTX.
2. Reprodução de vídeo no painel e no Android.
3. Autenticação e permissões por usuário/câmera.
4. Agente local para descoberta e acesso remoto seguro.
5. Testes com modelos reais, incluindo a câmera iCSee de referência.

## Licença

A definir antes da distribuição pública.
