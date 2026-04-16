.PHONY: up down seed logs clean

up:
	docker compose up -d --build

down:
	docker compose down

seed:
	python3 seed_all.py

logs:
	docker compose logs -f

clean:
	docker compose down -v
