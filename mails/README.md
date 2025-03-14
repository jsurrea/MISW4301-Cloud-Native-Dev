# Mail Manager

Esta carpeta contiene los componentes encargados de la gestión del envío asíncrono de correos electrónicos de confirmación para los microservicios de Tarjeta de Crédito y Usuario. Estos siguen una arquitectura de Productor-Consumidor mediada a través de una cola de Google Tasks. El productor consiste en un servicio de Flask que ejecuta un endpoint de recepción de solicitudes de correo. Cuando le llega una solicitud, el servicio crea una tarea y la encola en Google Tasks. Posteriormente, la función de consumo es lanzada y se encarga de desencolar la(s) petición(es) y generar un objeto de tipo Correo Electrónico que es enviado aprovechando el API de Resend, el cual permite enviar hasta 1000 correos mensuales de manera gratuita. El contenido del correo electrónico no es modificado en ningún momento por lo que depende del microservicio que originalmente haya invocado al presente. 


## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Otras caracteristicas](#otras-Características)
5. [Autor](#autor)

## Estructura

```plaintext
├── consumer # Función como servicio de envío de correo
│   ├── main.py # Implementación de la función
│   ├── requirements.txt # Archivo de dependencias
├── producer # Servidor de encolamiento que actúa como productor
│   ├── app.py # Implementación del servidor que lanza el endpoint
│   ├── Dockerfile # Para la creación de la imagen a desplegar
│   ├── requirements.txt # Archivo de dependencias
└── README.md
```
## Ejecución

### Despliegue de la Función como Servicio

Inicialmente, es necesario cargar la función de consumo a Cloud Run:

```bash
cd consumer
gcloud functions deploy consumidor-correo --entry-point process_email_task --runtime python39 --trigger-http --allow-unauthenticated --memory 128Mi --region us-central1 --timeout 60 --min-instances 0 --max-instances 1 --service-account "clouddevs-mail-producer@s202511-proyecto-grupo2.iam.gserviceaccount.com" --set-env-vars MAILJET_API_KEY=<llave válida de MailJet>, MAILJET_SECRET_KEY=<llave secreta válida de MailJet>
```

Cabe resaltar que se debe tener ya configurada una *service account* de Google Cloud y se le deben haber asignado los permisos correspondientes de edición de colas y conexión IAM. Así mismo, debe existir una cola en Cloud Tasks ya creada, a donde puedan llegar las tareas generadas por el productor.

A continuación, configure las variables de entorno en un archivo `mail_secrets_template.yaml`

- `LOCATION_ID`: "us-central1"
- `PROJECT_ID`: "s202511-proyecto-grupo2"
- `QUEUE_ID`: "cola-clouddevs-correo"
- `MAILJET_API_KEY`: Una llave pública válida generada desde el perfil de MailJet
- `MAILJET_SECRET_KEY`: Una llave pública válida generada desde el perfil de MailJet

Finalmente, ejecute los siguientes comandos para realizar el despliegue en GCP:

```bash
kubectl apply -f mail_secrets_template.yaml
cd deployments
kubectl apply -f k8s-mail-serviceaccount.yaml
kubectl apply -f k8s-componentes-entrega3.yaml
```

Es necesario, realizar algunas anotaciones para que los *service accounts* de GCP y de Kubernetes se relacionen sin inconveniente:

```bash
gcloud iam service-accounts add-iam-policy-binding clouddevs-mail-producer@s202511-proyecto-grupo2.iam.gserviceaccount.com --role roles/iam.workloadIdentityUser --member "serviceAccount:s202511-proyecto-grupo2.svc.id.goog[default/clouddevs-mail-producer]"

kubectl annotate serviceaccount clouddevs-mail-producer --namespace default iam.gke.io/gcp-service-account=clouddevs-mail-producer@s202511-proyecto-grupo2.iam.gserviceaccount.com 

kubectl rollout restart deployment mail
```

Seguidos estos pasos, el productor estará desplegado en Kubernetes escuchando peticiones en el endpoint. Cualquier petición que le llegue, será encolada en la cola de Cloud Tasks para posteriormente ser procesada por la función consumidora. El resultado final será el envío del email a la dirección de correo indicada como receptor en la petición original.


### Localmente con Docker

El servicio productor se puede correr localmente por medio de Docker. Como prerrequisito, se requiere tener Docker instalado y corriendo (por ejemplo, mediante Docker Desktop en Windows). Ubique en el Dockerfile las siguientes variables de entorno:

- `LOCATION_ID`: "us-central1"
- `PROJECT_ID`: "s202511-proyecto-grupo2"
- `QUEUE_ID`: "cola-clouddevs-correo"
- `RESEND_API_KEY`: Una llave válida generada desde el perfil de Resend

Ejecutar los siguientes comandos para construir la imagen y lanzar el contenedor:

```bash
cd producer
docker build . -t mail_enqueuer
docker run -p 4001:4001 mail_enqueuer
```

Si ya se ha cargado previamente la función como servicio a Cloud Run, una petición POST enviada mediante Postman podría perfectamente realizar el envío de un correo electrónico.

## Uso

### **1. Encolamiento de tareas de envío de correo electrónico**

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/mail/send-email</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<tr>
<td> Encabezados </td>
<td> N/A </td>
</tr>
<tr>
<td> Cuerpo </td>
<td>

```json

```
</td>
</tr>
</table>

#### **Respuestas**

<table>
<tr>
<td> Código </td> <td> Descripción </td> <td> Cuerpo </td>
</tr>
<tr>
<td> 400 </td>
<td> Si hacen falta campos en la petición de encolamiento del correo electrónico.</td>
<td>

```json
{
    "error": "Faltan campos requeridos"
}
```
</td>
</tr>
<tr>
<td> 200 </td>
<td> Si el encolamiento de la tarea es exitoso.</td>
<td>

```json
{
    "message": "Tarea encolada",
    "task_id": "projects/s202511-proyecto-grupo2/locations/us-central1/queues/cola-clouddevs-correo/tasks/<id de la tarea generada>"
}
```
</td>
</tr>
</table>

### 2. Consulta de salud del servicio

Usado para verificar el estado del servicio.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/mail/ping</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<tr>
<td> Encabezados </td>
<td>N/A</td>
</tr>
<tr>
<td> Cuerpo </td>
<td> N/A </td>
</tr>
</table>

#### Respuestas

<table>
<tr>
<th> Código </th>
<th> Descripción </th>
<th> Cuerpo </th>
</tr>
<tbody>
<tr>
<td> 200 </td>
<td> Solo para confirmar que el servicio está arriba.</td>
<td>

```pong```
</td>
</tr>
</tbody>
</table>


## Otras Características

La función y el servicio son genéricos, por lo cual se podrían reutilizar para hacer encolamiento y envío de correos electrónicos por parte de cualquier microservicio que haga el llamado al endpoint con una petición con todos los campos completos y correctos. 

La función en el contexto de la aplicación recibe tareas de una cola configurada en GCP, pero también cuenta con un endpoint propio que puede ser invocado directamente para hacer envío directo de correos sin encolarlos antes, por ejemplo, con Postman.

## Autor

[Nicolás Rincón Sánchez](https://github.com/nrincon2302) - <n.rincon4@uniandes.edu.co>

