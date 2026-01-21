# Обзор архиетктуры

```
repo-root/
│
├── apps/
│   ├── frontend/                 # Next.js
│   │   ├── app/                  # app router
│   │   ├── components/
│   │   ├── lib/
│   │   ├── public/
│   │   ├── styles/
│   │   ├── next.config.js
│   │   ├── package.json
│   │   └── Dockerfile
│   │
│   ├── backend/                  # NestJS API
│   │   ├── src/
│   │   │   ├── modules/
│   │   │   ├── common/
│   │   │   ├── main.ts
│   │   │   └── app.module.ts
│   │   ├── test/
│   │   ├── nest-cli.json
│   │   ├── package.json
│   │   └── Dockerfile
│   │
│   └── ai-service/               # Python AI Service
│       ├── src/
│       │   ├── api/               # FastAPI routers
│       │   ├── core/              # бизнес-логика / inference
│       │   ├── models/            # веса / артефакты
│       │   ├── pipelines/         # preprocessing / postprocessing
│       │   └── main.py
│       ├── tests/
│       ├── requirements.txt
│       ├── pyproject.toml
│       ├── .env.example
│       └── Dockerfile
│
├── packages/
│   ├── shared-types/              # DTO / OpenAPI / Zod
│   │   ├── src/
│   │   └── package.json
│   │
│   ├── ai-client/                 # SDK для вызова AI сервиса
│   │   ├── src/
│   │   └── package.json
│   │
│   └── eslint-config/             # общие линтеры
│
├── infra/
│   ├── docker/
│   │   ├── docker-compose.yml     # dev
│   │   ├── docker-compose.prod.yml
│   │   └── nginx/
│   │       └── default.conf
│   │
│   ├── k8s/
│   │   ├── frontend.yaml
│   │   ├── backend.yaml
│   │   ├── ai-service.yaml
│   │   └── ingress.yaml
│   │
│   ├── terraform/                 # если нужен облачный деплой
│   │   └── main.tf
│   │
│   └── scripts/
│       ├── migrate.sh
│       └── deploy.sh
│
├── docs/
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── c4.md
│   │   └── sequence.md
│   │
│   ├── api/
│   │   ├── backend.openapi.yaml
│   │   └── ai.openapi.yaml
│   │
│   ├── onboarding.md
│   ├── runbook.md
│   └── README.md
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── .env.example
├── pnpm-workspace.yaml
├── package.json                  # workspace root
├── Makefile
└── README.md
```