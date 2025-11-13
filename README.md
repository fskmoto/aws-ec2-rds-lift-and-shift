# Projeto 1 — Lift & Shift manual (mysqldump) → EC2 + RDS

**Objetivo:** Migrar uma aplicação Flask com MySQL local (simulando on-premises via Docker) para a AWS,
hospedando a aplicação em **EC2** e o banco em **Amazon RDS MySQL**.

## Arquitetura
```mermaid
flowchart LR
  A[Usuário] --> B[Nginx/Flask (on-prem)]
  B --> C[(MySQL on-prem)]

  A -.-> D[EC2 + Docker (Flask)]
  D -.-> E[(Amazon RDS MySQL)]
```
> Neste laboratório, o “on-premises” é simulado na sua própria máquina com Docker.

---

## 1) Subir app + MySQL local (on-prem simulado)
Requisitos: Docker + Docker Compose.

```bash
docker compose up -d --build
# aplicar schema/seed
docker exec -i proj1_db mysql -uappuser -papppass appdb < app/init.sql

# testar
curl http://localhost:8080/
curl http://localhost:8080/items
```

## 2) Criar o Amazon RDS MySQL (destino)
- Console AWS → **RDS** → Create database → MySQL 8.x (Dev/Test, t3.micro, sem Multi-AZ para laboratório)
- **Public access: No**
- Security Group do RDS deve permitir **3306** *apenas* a partir do **EC2** (SG do EC2 → SG do RDS)
- Anote o **endpoint** do RDS e crie o DB `appdb` se necessário

## 3) Migrar dados (mysqldump → RDS)
```bash
# dump do banco local
mysqldump -h 127.0.0.1 -P 3306 -u appuser -papppass appdb > dump.sql

# criar DB no RDS (se vazio)
# mysql -h <RDS_ENDPOINT> -u admin -p -e "CREATE DATABASE appdb;"

# importar para o RDS
mysql -h <RDS_ENDPOINT> -u admin -p appdb < dump.sql
```

## 4) Criar EC2 e subir a aplicação apontando para o RDS
1. **EC2**: Amazon Linux 2023, t3.micro. SG: permitir **22** do seu IP e **80** público.
2. Instalar Docker + Compose:
```bash
sudo dnf update -y
sudo dnf install -y docker
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user
# re-login
DOCKER_CONFIG=${DOCKER_CONFIG:-$HOME/.docker}
mkdir -p $DOCKER_CONFIG/cli-plugins
curl -SL https://github.com/docker/compose/releases/download/v2.29.2/docker-compose-linux-x86_64 -o $DOCKER_CONFIG/cli-plugins/docker-compose
chmod +x $DOCKER_CONFIG/cli-plugins/docker-compose
```
3. Copiar arquivos do app para o EC2 e criar `docker-compose.yml` (versão EC2) com `DATABASE_URL` apontando para o RDS.
4. Subir:
```bash
docker compose up -d --build
curl http://localhost/
```

## 5) Validação
- `GET /items` deve listar registros importados
- `POST /items` insere novos registros

## Boas práticas
- Usar **AWS Secrets Manager** para senhas
- SG do RDS restrito ao SG do EC2
- Ativar backups automáticos no RDS

---

## Estrutura
```
project-1-ec2-rds-lift-and-shift/
├─ docker-compose.yml        # on-prem (local)
├─ app/
│  ├─ Dockerfile
│  ├─ requirements.txt
│  ├─ app.py
│  └─ init.sql               # schema + seed
└─ ec2/
   └─ docker-compose.yml     # compose para rodar no EC2 (aponta para o RDS)
```
