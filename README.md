# CamControl

Aplicativo para visualizar e administrar câmeras IP, começando por dispositivos compatíveis com ONVIF e RTSP. O projeto terá cliente Android, painel web e backend de gerenciamento.

> **Estado:** MVP em desenvolvimento. Compatibilidade com câmeras iCSee varia por modelo e firmware. O CamControl não contorna nuvem/P2P proprietário nem autenticação do fabricante.

## Hospedagem gratuita na Cloudflare (painel + API)

A implantação Cloudflare publica o painel estático e uma API de gerenciamento usando Workers + D1. As URLs RTSP são armazenadas criptografadas com AES-GCM. Siga o guia completo em [docs/cloudflare-deploy.md](docs/cloudflare-deploy.md).

Resumo:
1. Criar o banco D1 `camcontrol-db` com `wrangler d1 create camcontrol-db`.
2. Colocar o ID retornado em `wrangler.toml`.
3. Aplicar `migrations/0001_create_cameras.sql` com `wrangler d1 migrations apply camcontrol-db --remote`.
4. Gerar uma chave com `openssl rand -base64 32` e cadastrá-la usando `wrangler secret put CAMCONTROL_ENCRYPTION_KEY`.
5. Configurar Cloudflare Access para proteger o hostname e publicar com `wrangler deploy`.

**Importante:** configure o hostname e a política Cloudflare Access antes de disponibilizar o painel. Mantenha `ALLOW_UNAUTHENTICATED=false` e `workers_dev=false`.

### O que a versão Cloudflare faz

- Serve o painel Web.
- Mantém cadastro e remoção de câmeras no banco D1.
- Criptografa as URLs RTSP antes de armazená-las.
- Protege o acesso por Cloudflare Access.

### O que ainda exige um servidor/agente na rede local

- Descoberta ONVIF multicast.
- Conexão contínua às fontes RTSP.
- MediaMTX e retransmissão de vídeo HLS/WebRTC.
- Acesso remoto ao vídeo por uma conexão de saída segura.

Cloudflare Workers não é um VPS e não executa Docker/MediaMTX como serviço contínuo. O endpoint de descoberta informa essa limitação em vez de simular uma busca bem-sucedida.

## Execução local da arquitetura completa

A arquitetura original com FastAPI e MediaMTX permanece disponível para desenvolvimento local:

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

## Compatibilidade ONVIF/iCSee

A descoberta WS-Discovery exige que o agente/API esteja na mesma rede local/VLAN das câmeras. Wi-Fi guest, VLANs, firewalls e Docker bridge podem bloquear multicast. A descoberta identifica dispositivos ONVIF, mas não confirma RTSP nem credenciais. Algumas câmeras iCSee dependem de P2P proprietário; compatibilidade deve ser verificada por modelo e firmware. Integrações P2P somente por SDK/API oficial autorizada.

## Segurança

- Não exponha portas RTSP diretamente à internet.
- Nunca publique URLs RTSP com credenciais.
- Proteja o painel com Cloudflare Access.
- Faça backup do D1 e da chave de criptografia.
- A versão atual ainda não tem isolamento multiusuário nem reprodução de vídeo; não a ofereça como serviço público multiusuário.

## Estrutura

```
backend/       API FastAPI local
cloudflare/    Worker API
migrations/    SQL do banco D1
web/           painel web
android/       estrutura Android inicial
docs/          arquitetura e implantação
mediamtx.yml   gateway de vídeo local
wrangler.toml  configuração Cloudflare
```

## Próximas etapas

1. Implementar agente local com conexão TLS de saída.
2. Integrar RTSP ao MediaMTX e reproduzir vídeo no painel.
3. Implementar usuários, autorização e isolamento de dados.
4. Integrar o cliente Android e testar com modelos reais.

## Licença

A definir antes da distribuição pública.
