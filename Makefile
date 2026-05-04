.PHONY: help build up down logs test scan shell clean

IMAGE := dockerized-python-api:latest

help: ## Lista comandos disponíveis
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Builda a imagem Docker
	docker compose build

up: ## Sobe os containers em background
	cp -n .env.example .env 2>/dev/null || true
	docker compose up -d

down: ## Para e remove containers
	docker compose down

logs: ## Exibe logs em tempo real
	docker compose logs -f api

logs-db: ## Exibe logs do PostgreSQL
	docker compose logs -f db

test: ## Roda os testes (sem Docker)
	DATABASE_URL=sqlite:// pytest tests/ -v

test-docker: up ## Roda testes dentro do container
	docker compose exec api pytest tests/ -v

scan: ## Scan de vulnerabilidades com Trivy
	@command -v trivy >/dev/null 2>&1 || { echo "Instale o Trivy: https://aquasecurity.github.io/trivy/"; exit 1; }
	trivy image --severity HIGH,CRITICAL $(IMAGE)

shell: ## Abre shell no container da API
	docker compose exec api sh

clean: ## Remove containers, volumes e imagem
	docker compose down -v --remove-orphans
	docker rmi $(IMAGE) 2>/dev/null || true

ps: ## Status dos containers
	docker compose ps
