# Video Download API

API REST em Flask para extração de links de download de vídeos utilizando **yt-dlp**.

## Funcionalidades

- `/api/health` — Health check
- `/api/info` — Extrai metadados do vídeo (título, duração, thumbnail, formatos)
- `/api/download` — Retorna URL direta de download do vídeo (sem baixar o arquivo)

A API aceita URLs HTTP(S) de qualquer domínio resolvido para endereços IP
públicos; não mantém uma lista fixa de plataformas. A extração depende dos
formatos suportados pelo yt-dlp e do conteúdo disponível no URL. Endereços
locais, privados ou que resolvam para redes não públicas são rejeitados.
O endpoint de download gera links apenas para formatos únicos que já incluem
áudio e vídeo; formatos separados ou inexistentes são rejeitados em vez de
devolver um link incorreto.

## Estrutura

```
├── app.py                # Inicialização da aplicação Flask
├── config.py             # Configuração por ambiente (dotenv)
├── routes/
│   └── api.py            # Blueprint com as rotas da API
├── services/
│   └── downloader.py     # Integração com yt-dlp
├── utils/
│   └── validators.py     # Validação de URLs e sanitização
├── requirements.txt
├── .env.example
└── README.md
```

## Instalação

```bash
# Clone o repositório
git clone <repo-url>
cd API_video_dawnload

# Crie e ative um ambiente virtual
python3 -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

# Instale as dependências
pip install -r requirements.txt

# Configure as variáveis de ambiente
cp .env.example .env
```

## Execução

```bash
python app.py
```

A API será iniciada em `http://0.0.0.0:5000`.

Swagger UI disponível em `http://localhost:5000/apidocs`.

## Endpoints

### GET /api/health

```bash
curl http://localhost:5000/api/health
```

Resposta:
```json
{ "status": "online" }
```

### POST /api/info

```bash
curl -X POST http://localhost:5000/api/info \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Resposta:
```json
{
  "success": true,
  "title": "Rick Astley - Never Gonna Give You Up (Official Music Video)",
  "duration": 212,
  "thumbnail": "https://i.ytimg.com/vi/dQw4w9WgXcQ/maxresdefault.jpg",
  "uploader": "Rick Astley",
  "channel": "Rick Astley",
  "view_count": 1500000000,
  "upload_date": "20091025",
  "resolution": "1920x1080",
  "formats": [{ "format_id": "18", "downloadable": true }, ...],
  "video_formats": [...],
  "audio_formats": [...]
}
```

Use apenas formatos com `downloadable: true` para solicitar links diretos.

### POST /api/download

```bash
curl -X POST http://localhost:5000/api/download \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "format_id": "18"}'
```

Resposta:
```json
{
  "success": true,
  "download_url": "https://rr4---sn-...googlevideo.com/...",
  "expires": "N/A",
  "format_id": "18"
}
```

### Erro (exemplo)

```json
{
  "success": false,
  "error": "Vídeo indisponível."
}
```

## Postman

Importe a collection diretamente pela Swagger UI (`/apidocs`) ou crie requisições manuais:

| Método | URL | Body |
|--------|-----|------|
| GET | `http://localhost:5000/api/health` | — |
| POST | `http://localhost:5000/api/info` | `{ "url": "..." }` |
| POST | `http://localhost:5000/api/download` | `{ "url": "...", "format_id": "18" }` |

O `Front_test` usa por padrão o host atual na porta `5000` (ou `localhost`
quando aberto como arquivo). Para outro endereço de API, defina
`window.API_BASE_URL` antes de carregar `Front_test/js/config.js`.

## Variáveis de Ambiente

Consulte `.env.example` para todas as variáveis disponíveis.

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `FLASK_ENV` | `development` | Ambiente (`development` / `production`) |
| `SECRET_KEY` | `change-me-in-production` | Chave secreta do Flask |
| `YT_DLP_TIMEOUT` | `30` | Timeout em segundos para requisições yt-dlp |
| `RATELIMIT_ENABLED` | `true` | Ativar/desativar rate limiting |
| `CORS_ORIGINS` | `*` | Origens permitidas no CORS |
| `SWAGGER_ENABLED` | `true` | Ativar/desativar Swagger UI |
| `LOG_LEVEL` | `INFO` | Nível de logging |

## Segurança

- Validação de URLs e entradas do usuário
- Limitação de tamanho de requisição (`MAX_CONTENT_LENGTH`)
- Rate limiting por IP
- Tratamento global de exceções (não expõe detalhes internos)
- Timeout configurável nas requisições ao yt-dlp
