FROM python:3.9-alpine

WORKDIR /app
COPY . .

RUN pip install pipenv
RUN pip install importlib_metadata
RUN pip install requests
RUN pipenv install --system

ENV USERS_PATH=http://localhost:3000
ENV POSTS_PATH=http://localhost:3001
ENV ROUTES_PATH=http://localhost:3002
ENV OFFERS_PATH=http://localhost:3003
ENV SCORES_PATH=http://localhost:3004
ENV FLASK_APP=./src/main

EXPOSE 3006

CMD ["flask", "run", "-h", "0.0.0.0", "-p", "3006"]