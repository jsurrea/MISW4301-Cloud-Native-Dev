FROM python:3.9-alpine

COPY ./requirements.txt /app/requirements.txt

WORKDIR /app

RUN pip install --upgrade pip
RUN pip install requests
RUN pip install resend
RUN pip install -r requirements.txt

COPY . /app

# Configurar el contenedor para correr en una manera ejectuble
ENTRYPOINT [ "python" ]

# Archivo principal donde corre el API
CMD ["app.py" ]