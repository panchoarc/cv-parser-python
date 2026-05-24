up:
	docker compose up --build

gpu:
	docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build

down:
	docker compose down

logs:
	docker compose logs -f