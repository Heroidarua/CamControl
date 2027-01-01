# Implantação gratuita na Cloudflare

Esta implantação publica o painel estático e uma API de gerenciamento no Cloudflare Workers + D1. Não hospeda Docker, FastAPI, MediaMTX, RTSP contínuo nem descoberta ONVIF multicast.

## 1. Criar o banco D1

No terminal com Node.js e Wrangler:
```bash
npm install -g wrangler
wrangler login
wrangler d1 create camcontrol-db
```
Copie o `database_id` retornado e substitua `SUBSTITUA_PELO_ID_DO_D1` em `wrangler.toml`.

Aplique a tabela:
```bash
wrangler d1 migrations apply camcontrol-db --remote
```
O SQL está em `migrations/0001_create_cameras.sql`.

## 2. Configurar criptografia

Gere uma chave AES-256 aleatória (32 bytes):
```bash
openssl rand -base64 32
```
Cadastre-a como secret:
```bash
wrangler secret put CAMCONTROL_ENCRYPTION_KEY
```
Cole a chave gerada quando solicitado. Guarde uma cópia segura: sem ela, as URLs RTSP cadastradas não poderão ser recuperadas. Nunca coloque a chave no Git.

## 3. Proteger o painel com Cloudflare Access

Antes de disponibilizar o endereço publicamente:
1. No painel Cloudflare Zero Trust, crie uma aplicação Access do tipo Self-hosted para o hostname que será usado pelo CamControl.
2. Crie uma política Allow apenas para seu e-mail/identidade.
3. Associe o hostname ao Worker como Custom Domain/route e mantenha `workers_dev = false`.
4. Não defina `ALLOW_UNAUTHENTICATED=true`. A API exige o cabeçalho de identidade injetado pelo Access.

## 4. Publicar

Depois de configurar o D1 ID e o secret:
```bash
wrangler deploy
```
O painel estático é servido pelo binding ASSETS; as rotas /api/* e /health são tratadas pelo Worker.

## Limitações importantes

- A API guarda nomes e URLs RTSP criptografadas com AES-GCM. Ela nunca devolve a URL de stream.
- A descoberta ONVIF não funciona na nuvem: multicast WS-Discovery só alcança a rede local. O endpoint informa explicitamente essa limitação; não simula resultados.
- O Worker não recebe nem retransmite vídeo RTSP e não executa MediaMTX.
- Para vídeo e descoberta remotos será necessário um agente CamControl dentro da rede da câmera, que abra uma conexão TLS de saída, ou um servidor de vídeo separado. Não exponha RTSP diretamente à internet.
- Ainda não existe autenticação própria por usuário nem separação multiusuário no banco. Cloudflare Access protege o painel como um todo para a identidade/política configurada.
- Faça backup do D1 e da chave de criptografia. Não use este MVP como serviço multiusuário público sem implementar autorização por conta e testes adicionais.

## Desenvolvimento local

```bash
wrangler dev
```
Para teste local isolado, crie um banco D1 local e aplique as migrations. Não habilite acesso anônimo em produção.
