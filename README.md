# Comments SPA

Django + Vue comments board. Local stack runs in Docker.

## Start

```bash
cp .env.example .env
docker compose up --build
```

- App: http://localhost
- API health: http://localhost/api/health/
- Django: http://localhost:8000/api/health/
- Vue: http://localhost:5173
- RabbitMQ UI: http://localhost:15672 (`comments` / `comments`)
- MinIO console: http://localhost:9001 (`minio` / `minio12345`)
- Elasticsearch: http://localhost:9200

Run the stack in Docker. Django 5 needs Python 3.10 or newer if the backend is started outside containers.
