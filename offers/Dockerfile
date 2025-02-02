FROM python:3.13-slim

WORKDIR /app

COPY Pipfile Pipfile.lock ./
RUN pip install pipenv && pipenv install --system

COPY . .

ENV VERSION=1.0 \
    DB_USER=postgres \
    DB_PASSWORD=password \
    DB_HOST=offers-db \
    DB_PORT=5432 \
    DB_NAME=offers \
    USERS_PATH=http://users:3000 \
    FLASK_APP=./src/main.py \
    FLASK_RUN_HOST=0.0.0.0 \
    FLASK_RUN_PORT=3003

EXPOSE 3003

CMD ["flask", "run"]
