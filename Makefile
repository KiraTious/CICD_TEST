.PHONY: install test lint run docker-build docker-run

install:        ## поставить зависимости для разработки
	pip install -r requirements-dev.txt

test:           ## запустить тесты с отчётом о покрытии
	pytest --cov=app --cov-report=term-missing

lint:           ## проверить стиль и очевидные ошибки
	ruff check .

run:            ## запустить приложение локально на :8000
	python -c "from wsgi import app; app.run(port=8000)"

docker-build:   ## собрать образ
	docker build -t taskboard:local --build-arg GIT_SHA=local .

docker-run:     ## запустить образ, база в томе
	docker run --rm -p 8000:8000 -v taskboard-data:/data taskboard:local
