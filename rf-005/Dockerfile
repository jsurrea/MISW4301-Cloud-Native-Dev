FROM python:3.9-alpine

#Basic config (Setting the work directory and copying the app)
RUN mkdir /app
WORKDIR /app
COPY . .

#Installing dependencies
RUN pip install pipenv
RUN pipenv install --system

#Setting the environment variables
ENV USERS_PATH=http://localhost:3000
ENV POSTS_PATH=http://localhost:3001
ENV ROUTES_PATH=http://localhost:3002
ENV OFFERS_PATH=http://localhost:3003
ENV SCORES_PATH=http://localhost:3004
ENV FLASK_APP=./src/main

#App will run in 3005
EXPOSE 3005

#Run the app
CMD ["flask", "run", "-h", "0.0.0.0", "-p", "3005"]