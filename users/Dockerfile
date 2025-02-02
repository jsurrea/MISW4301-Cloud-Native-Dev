FROM python:3.9-alpine

#Basic config (Setting the work directory and copying the app)
RUN mkdir /app
WORKDIR /app
COPY . .

#Installing dependencies
RUN pip install pipenv
RUN pipenv install --system
RUN apk --no-cache add curl

#Setting the environment variables
ENV DB_USER=postgres_docker
ENV DB_PASSWORD=postgres_docker
ENV DB_HOST=172.17.0.1
ENV DB_PORT=5432
ENV DB_NAME=postgres_docker
ENV USERS_PATH=http://localhost:3000
ENV FLASK_APP=./src/main

#App will run in 3000
EXPOSE 3000

#Run the app
CMD ["flask", "run", "-h", "0.0.0.0", "-p", "3000"]
