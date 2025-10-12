# Load .env file
include .env
export

shell:
	docker exec -it mqtt_consumer /bin/sh

run:
	docker-compose up -d

stop:
	docker-compose down

restart:
	docker-compose restart

hard-restart:
	docker-compose down -v --remove-orphans
	docker-compose build --no-cache
	docker-compose up -d

logs:
	docker-compose logs -f consumer

logs-all:
	docker-compose logs -f

status:
	docker-compose ps

db:
	docker exec -it postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

db-query:
	docker exec postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB) -c "SELECT device_id, message_type, latency_ms, timestamp FROM ping_pong ORDER BY timestamp DESC LIMIT 10;"
