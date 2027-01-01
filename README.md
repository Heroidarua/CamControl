# CamControl

Aplicativo para visualizar e administrar câmeras IP, começando por dispositivos compatíveis com ONVIF e RTSP. O projeto terá cliente Android, painel web e backend de gerenciamento.

> **Estado:** MVP em desenvolvimento. Compatibilidade com câmeras iCSee varia por modelo e firmware. O CamControl não contorna nuvem/P2P proprietário nem autenticação do fabricante.

## MVP

- Cadastro de câmeras por endereço RTSP ou ONVIF.
- Descoberta ONVIF na rede local.
- Gateway de vídeo RTSP para WebRTC/HLS via MediaMTX.
- Preparação para acesso remoto seguro por gateway com conexão TLS de saída.
- Credenciais protegidas e fora dos logs.

## Arquitetura

- Backend: Python 3.12 + FastAPI.
- Banco: SQLite em desenvolvimento; PostgreSQL em produção.
- Vídeo: MediaMTX.
- Descoberta/controle: ONVIF.
- Android: Kotlin + Jetpack Compose.
- Web: HTML/CSS/JavaScript no protótipo inicial.

## Executar

Com Docker:

```bash
cp .env.example .env
docker compose up --build
```

API: http://localhost:8000  
Documentação: http://localhost:8000/docs  
Painel: http://localhost:8080

Sem Docker:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Segurança

- Use senhas exclusivas nas câmeras.
- Não exponha RTSP diretamente à internet.
- Use HTTPS, autenticação forte e autorização antes de liberar acesso remoto.
- Nunca publique URLs RTSP com credenciais.
- Este MVP não deve ser considerado pronto para produção.

## Compatibilidade iCSee

Algumas câmeras iCSee oferecem ONVIF e/ou RTSP; outras dependem de P2P proprietário. A compatibilidade deve ser verificada por modelo e firmware. Integrações P2P serão feitas somente por SDK/API oficial autorizada.

## Estrutura

```
backend/       API FastAPI
web/           painel web inicial
android/       projeto Android inicial
docs/          arquitetura
```

## Roadmap

1. API de cadastro e health check.
2. Descoberta ONVIF na LAN.
3. Gateway de vídeo MediaMTX.
4. Autenticação e armazenamento seguro de segredos.
5. App Android e acesso remoto.
6. Testes por modelo de câmera.

## Licença

A definir antes da distribuição pública.
