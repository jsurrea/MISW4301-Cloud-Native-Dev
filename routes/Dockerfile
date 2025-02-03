FROM python:3.9-alpine

WORKDIR /app

COPY . .

RUN pip install pipenv
RUN pip install requests
RUN pipenv install --system

ENV DB_USER=postgres
ENV DB_PASSWORD=postgres
ENV DB_HOST=gateway.docker.internal
ENV DB_PORT=5432
ENV DB_NAME=routes_db
ENV USERS_PATH=http://localhost:3000
ENV FLASK_APP=./src/main.py

EXPOSE 3002

CMD ["flask", "run", "-h", "0.0.0.0", "-p", "3002"]