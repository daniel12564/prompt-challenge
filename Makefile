up:
	docker-compose up -d --build
down:
	docker-compose down
logs:
	docker-compose logs -f
test:
	docker-compose run --rm web python manage.py test
setup:
	docker-compose exec web python manage.py makemigrations
	docker-compose run --rm web python manage.py migrate
	docker-compose run --rm web python manage.py base_setup
