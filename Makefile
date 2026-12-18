COMPOSE ?= docker compose

.PHONY: up down build logs logs-backend logs-bullmq restart deploy clean

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f

logs-backend:
	$(COMPOSE) logs -f backend

logs-bullmq:
	$(COMPOSE) logs -f bullmq

restart:
	$(COMPOSE) restart

deploy:
	$(COMPOSE) build
	$(COMPOSE) up -d

clean:
	-$(COMPOSE) down
