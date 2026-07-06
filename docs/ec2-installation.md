# Installing Plane on AWS EC2

This guide deploys this repo (root `docker-compose.yml`, which builds every service from source) onto a single EC2 instance.

## 1. Launch the EC2 instance

- AMI: Ubuntu 22.04 LTS
- Instance type: `t3.large` minimum (2 vCPU / 8GB) — this compose file builds and runs web, admin, space, api, worker, beat-worker, live, postgres, redis, rabbitmq, minio, and a proxy on one box.
- Storage: 30GB+ EBS (gp3)
- Security group inbound rules:
  - 22 (SSH) — restrict to your IP
  - 80 (HTTP)
  - 443 (HTTPS)
- Allocate an Elastic IP so the address doesn't change on reboot.

## 2. Install Docker on the instance

```bash
sudo apt update && sudo apt install -y ca-certificates curl gnupg git
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt update && sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker $USER && newgrp docker
```

## 3. Clone the repo

```bash
git clone https://github.com/roshanvrio/plane-preview.git
cd plane-preview
```

## 4. Generate env files

```bash
bash setup.sh
```

This copies `.env.example` → `.env` at the root and inside `apps/web`, `apps/api`, `apps/space`, `apps/admin`, `apps/live`, and appends a generated Django `SECRET_KEY` to `apps/api/.env`.

## 5. Point the env files at your EC2 address

Every service ships pointed at `localhost`. Replace `localhost` with your EC2 public IP or domain (call it `PLANE_HOST` below) in:

**`apps/api/.env`**
```
CORS_ALLOWED_ORIGINS="http://PLANE_HOST,http://PLANE_HOST:3001,http://PLANE_HOST:3002"
WEB_URL="http://PLANE_HOST"
ADMIN_BASE_URL="http://PLANE_HOST"
SPACE_BASE_URL="http://PLANE_HOST"
APP_BASE_URL="http://PLANE_HOST"
LIVE_BASE_URL="http://PLANE_HOST"
```

**`apps/web/.env`**
```
VITE_API_BASE_URL="http://PLANE_HOST"
VITE_WEB_BASE_URL="http://PLANE_HOST"
VITE_ADMIN_BASE_URL="http://PLANE_HOST"
VITE_SPACE_BASE_URL="http://PLANE_HOST"
VITE_LIVE_BASE_URL="http://PLANE_HOST"
```

**Root `.env`** — also change the default passwords before going live:
```
POSTGRES_PASSWORD=<strong-password>
RABBITMQ_PASSWORD=<strong-password>
AWS_ACCESS_KEY_ID=<minio-access-key>
AWS_SECRET_ACCESS_KEY=<minio-secret-key>
SITE_ADDRESS=:80
CERT_EMAIL=you@example.com   # only if using a domain + automatic HTTPS
```

Use the same Postgres/RabbitMQ/MinIO credentials in `apps/api/.env` (`POSTGRES_PASSWORD`, `RABBITMQ_PASSWORD`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) — they must match the root `.env` values since both feed the same containers.

## 6. Build and start

```bash
docker compose -f docker-compose.yml up -d --build
```

First build takes a while (it compiles web/admin/space/api images from source). Watch progress:

```bash
docker compose -f docker-compose.yml logs -f
```

## 7. Verify

```bash
docker compose -f docker-compose.yml ps
```

All containers should show `Up`/`running`, except `plane-migrator` which runs once and exits (expected). Then visit `http://PLANE_HOST` in a browser — you should hit the Plane setup/login screen.

## 8. (Recommended) Put a domain in front with HTTPS

- Create an A record pointing your domain at the Elastic IP.
- Set `SITE_ADDRESS=your-domain.com` and `CERT_EMAIL=you@example.com` in the root `.env`.
- Restart: `docker compose -f docker-compose.yml up -d`
- The bundled `proxy` service (Caddy-based) will issue a Let's Encrypt certificate automatically.

## Common issues

- **Containers keep restarting**: check `docker compose logs api` — usually a mismatched credential between root `.env` and `apps/api/.env`.
- **Uploads/avatars fail**: `AWS_S3_ENDPOINT_URL` in `apps/api/.env` must reach the `plane-minio` container (`http://plane-minio:9000`), not `localhost`.
- **Out of memory during build**: use at least a `t3.large`, or build with `docker compose build --parallel 1` to build one image at a time.
