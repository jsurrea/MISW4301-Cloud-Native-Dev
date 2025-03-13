FROM python:3.13-slim

WORKDIR /app

COPY Pipfile Pipfile.lock ./
RUN pip install pipenv && pipenv install --system

COPY . .

ENV FLASK_APP=./src/main.py \
    FLASK_RUN_HOST=0.0.0.0 \
    FLASK_RUN_PORT=3007

ENV VERSION=1.0 \
    DB_USER=postgres \
    DB_PASSWORD=password \
    DB_HOST=localhost \
    DB_PORT=5432 \
    DB_NAME=credit_cards \
    USERS_PATH=http://users:3000 \
    CREDIT_CARDS_PATH=http://credit-cards:3007 \
    TRUE_NATIVE_PATH=http://native:3000 \
    EMAIL_PATH=http://email:6000 \
    SECRET_TOKEN=mysecrettoken

EXPOSE 3007

CMD ["flask", "run"]
