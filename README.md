# EP3 - Observabilidad de microservicios

**Asignatura:** Ingeniería DevOps (DOY0101) · Duoc UC  
**Evaluación:** Parcial 3  
**Integrantes:** [Matias Vargas]  
**Fecha de implementación:** 1 y 2 de diciembre de 2026

## 1. Descripción

El proyecto consiste en desplegar una aplicación de microservicios en Amazon EKS, incorporar Istio como malla de servicios y observar su funcionamiento con Kiali, Prometheus y CloudWatch Container Insights. Se trabajó en AWS Academy Learner Lab con el rol existente `LabRole`, sin crear roles IAM nuevos.

La aplicación final utilizada fue Bookinfo, ejemplo contemplado en las instrucciones de la evaluación. Se desplegó en el namespace `microservices-demo` con inyección automática de sidecars. El entorno fue operado desde Git Bash en Visual Studio Code.

## 2. Arquitectura



Arquitectura lógica. Los seis pods de Bookinfo se distribuyen en dos nodos EC2 administrados por EKS. Los agentes de CloudWatch y Fluent Bit se ejecutan en ambos nodos. Las versiones de Reviews son destinos alternativos del servicio, no etapas sucesivas de una misma petición.

| Componente | Función |
|---|---|
| EKS | Orquestación de pods, servicios y nodos de Kubernetes. |
| Istio / Envoy | Malla, encaminamiento y telemetría de las comunicaciones. |
| Istiod | Plano de control y configuración de los proxies. |
| Prometheus | Recopilación de métricas de Istio. |
| Kiali | Visualización de topología, tráfico, latencia y errores. |
| CloudWatch Agent | Métricas de infraestructura, CPU y memoria. |
| Fluent Bit | Recolección y envío de logs de contenedores. |

## 3. Creación del clúster (IE1)

| Parámetro | Configuración utilizada |
|---|---|
| Nombre | ep3-devops |
| Región | us-east-1 (N. Virginia) |
| Kubernetes | 1.36 |
| Grupo de nodos | ep3-nodes |
| Instancias | 2 x t3.medium |
| AMI | Amazon Linux 2023 |
| Volumen | 20 GiB gp3 por nodo |
| IAM | LabRole existente |
| NAT gateway | Deshabilitado |
| OIDC | Deshabilitado |

El archivo `cluster.yaml` contiene la configuración reproducible. En la copia pública, reemplazar `ACCOUNT_ID` por el identificador de la cuenta del laboratorio autorizado antes de ejecutar eksctl. No se deben publicar las credenciales temporales de AWS.

```bash
aws sts get-caller-identity
# Validar configuración antes de crear recursos
eksctl create cluster -f cluster.yaml --dry-run
eksctl create cluster -f cluster.yaml
kubectl get nodes
```

La verificación del entorno mostró dos nodos `Ready` con versión `v1.36.5-eks-9adbfea`.

## 4. Istio y Bookinfo (IE2)

Se utilizó Istio 1.32.0 y el comando de instalación con solicitudes de recursos reducidas de la guía 3.2.2.

```bash
istioctl install \
 --set profile=demo \
 --set values.pilot.resources.requests.memory=256Mi \
 --set values.pilot.resources.requests.cpu=100m \
 --set values.global.proxy.resources.requests.cpu=50m \
 --set values.global.proxy.resources.requests.memory=128Mi -y

kubectl create namespace microservices-demo
kubectl label namespace microservices-demo istio-injection=enabled
kubectl get namespace microservices-demo --show-labels
kubectl get pods -n istio-system
```

Inicialmente se probó el repositorio de ejemplo del curso. Las imágenes de frontend y los dos backends devolvieron errores de descarga (`ImagePullBackOff`, `pull access denied`). Se retiraron esos deployments y servicios y se utilizó Bookinfo, que cuenta con imágenes públicas preconstruidas. No fue necesario instalar Docker Desktop ni Ubuntu para el despliegue final.

Los manifiestos de Bookinfo se obtuvieron del repositorio oficial de Istio, versión 1.32.0:

```bash
mkdir -p bookinfo
curl -fL https://raw.githubusercontent.com/istio/istio/1.32.0/samples/bookinfo/platform/kube/bookinfo.yaml -o bookinfo/bookinfo.yaml
curl -fL https://raw.githubusercontent.com/istio/istio/1.32.0/samples/bookinfo/networking/bookinfo-gateway.yaml -o bookinfo/bookinfo-gateway.yaml
kubectl apply -f bookinfo/bookinfo.yaml -n microservices-demo
kubectl apply -f bookinfo/bookinfo-gateway.yaml -n microservices-demo
kubectl get pods -n microservices-demo
kubectl get svc -n microservices-demo
kubectl get gateway,virtualservice -n microservices-demo
```

Se verificaron los seis pods `details-v1`, `productpage-v1`, `ratings-v1`, `reviews-v1`, `reviews-v2` y `reviews-v3` en `2/2 Running`, sin reinicios en la comprobación final. Cada pod contiene el contenedor de la aplicación y el proxy de Istio.

Acceso externo:

```bash
GATEWAY_URL=$(kubectl get svc istio-ingressgateway -n istio-system -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
echo "http://$GATEWAY_URL/productpage"
curl --max-time 15 -s -o /dev/null -w "HTTP %{http_code}\n" "http://$GATEWAY_URL/productpage"
```

Resultado observado: `HTTP 200`.

## 5. Kiali y Prometheus (IE3)

Se siguió la instalación de los complementos indicada en el PDF 3.2.2, con los manifiestos de ejemplo de la rama `release-1.20`. Esta rama es anterior a la versión de Istio instalada; se comprobó su funcionamiento en el laboratorio, sin afirmar que sea una combinación recomendada para producción.

```bash
kubectl apply -f https://raw.githubusercontent.com/istio/istio/release-1.20/samples/addons/prometheus.yaml
kubectl apply -f https://raw.githubusercontent.com/istio/istio/release-1.20/samples/addons/kiali.yaml
kubectl apply -f istios-files/kubernetes/kiali-service.yaml
kubectl get pods -n istio-system
kubectl get svc -n istio-system
```

El manifiesto `kiali-service.yaml` proviene del repositorio de ejemplo del curso. Kiali se expuso mediante un servicio `LoadBalancer` en el puerto 20001, con acceso anónimo para el ejercicio. Ese acceso no debe mantenerse en producción; el balanceador se elimina al terminar el laboratorio.

### Generación de tráfico

```bash
for i in $(seq 1 300); do
  echo -n "Solicitud $i: "
  curl --max-time 10 -s -o /dev/null -w "HTTP %{http_code} | Tiempo: %{time_total}s\n" "http://$GATEWAY_URL/productpage"
  sleep 1
done
```

En Kiali se seleccionó `microservices-demo`, `Versioned app graph`, intervalo de 10 minutos y actualización cada 15 segundos. Se observó la ruta desde el ingress gateway hacia Productpage, Details, Reviews y Ratings.

### Resultados registrados

| Métrica | Valor observado |
|---|---|
| Solicitudes entrantes (resumen del grafo) | 0,06 req/s |
| Éxito HTTP (resumen del grafo) | 100 % |
| Error HTTP (resumen del grafo) | 0 % |
| Aplicaciones en el grafo | 5, contando el ingress gateway |
| Servicios de Bookinfo | 4 |
| Conexiones del grafo | 11 |
| Request volume de Productpage | aprox. 0,5–0,7 ops/s durante tráfico activo |
| Latencia promedio de Productpage | aprox. 20–35 ms durante el tramo activo |
| Request throughput | aprox. 6 kbit/s |
| Response throughput | aprox. 60–80 kbit/s |

Los valores del resumen del grafo y los gráficos de Productpage corresponden a capturas y ventanas distintas. La latencia indicada es promedio, no P95. No se realizó una prueba de capacidad máxima ni se indujeron errores intencionalmente.

## 6. CloudWatch Container Insights (IE4)

La guía 3.1.1 presenta el monitoreo de infraestructura con CloudWatch. Para aplicar el requisito de Container Insights a EKS, se complementó con el add-on oficial de AWS, utilizando los permisos disponibles del rol del laboratorio.

```bash
aws eks create-addon \
 --cluster-name ep3-devops \
 --addon-name amazon-cloudwatch-observability \
 --addon-version v8.0.1-eksbuild.1 \
 --configuration-values '{"manager":{"applicationSignals":{"autoMonitor":{"monitorAllServices":false}}}}' \
 --region us-east-1

aws eks describe-addon --cluster-name ep3-devops \
 --addon-name amazon-cloudwatch-observability --region us-east-1 \
 --query 'addon.{Estado:status,Problemas:health.issues}'
kubectl get pods -n amazon-cloudwatch
```

Resultado: complemento `ACTIVE`, sin problemas reportados; cinco pods operativos (dos agentes CloudWatch, dos Fluent Bit y un controlador).

### Métricas de infraestructura

Desde la consola de CloudWatch → Monitorización de la infraestructura → Container Insights, se obtuvieron estos valores del resumen del clúster:

| Indicador | Valor observado |
|---|---|
| CPU del clúster | 8 % |
| Memoria del clúster | 39 % |
| Pods listos | 24 de 24 |
| Nodos disponibles | 2 de 2 |
| Nodos no disponibles | 0 |

Son valores de una captura puntual y no máximos de toda la prueba. El panel de rendimiento del último minuto mostraba adicionalmente 6 % de CPU y 38 % de memoria.

### Logs de contenedores

Se crearon los grupos `application`, `dataplane`, `host` y `performance` bajo `/aws/containerinsights/ep3-devops/`. El grupo `application` mostró flujos de registros con eventos recientes.

Consulta utilizada en CloudWatch Logs Insights, con el grupo `application` y una ventana de una hora:

```sql
fields @timestamp, kubernetes.pod_name, kubernetes.container_name, log
| filter kubernetes.namespace_name = "microservices-demo"
| sort @timestamp desc
| limit 50
```

La consulta devolvió seis registros de los contenedores `istio-proxy` de los pods de Bookinfo. Los mensajes mostraron conexiones del proxy xDS al servidor Istiod. Esta evidencia corresponde a logs de los sidecars, no a logs del código de negocio de la aplicación.

## 7. Incidentes durante la implementación

| Incidente observado | Acción realizada y resultado |
|---|---|
| Imágenes originales con `ImagePullBackOff` | Se sustituyó el ejemplo inicial por Bookinfo. Se verificaron los seis pods `2/2 Running`. |
| Nodos ausentes después de finalizar una sesión de Learner Lab | Se consultaron EC2, Auto Scaling y SSM. En una instancia se detectó `ec2:DescribeInstances` denegado explícitamente por una SCP, con `nodeadm` fallido y `kubelet` inactivo. Con la sesión activa se comprobó el permiso y se reiniciaron las instancias; ambas volvieron a registrarse como `Ready`. |
| Error del webhook de Istio: `no endpoints available for service istiod` | Tras recuperar Istiod se reiniciaron los deployments de Bookinfo mediante `kubectl rollout restart deployment -n microservices-demo`. Se recuperaron los pods y HTTP 200. |
| Grafo de Kiali sin tráfico inicialmente | Se generaron solicitudes HTTP y se ajustó la ventana de observación. El grafo mostró las conexiones y métricas reales. |
| Error `InvalidParameterException` al consultar grupos de logs desde Git Bash | Se deshabilitó la conversión automática de rutas para ese comando con `MSYS2_ARG_CONV_EXCL='*'`. La consulta devolvió los cuatro grupos. |

## 8. Resultados obtenidos

Durante el desarrollo del proyecto realicé distintas pruebas para comprobar el funcionamiento de los microservicios y las herramientas de observabilidad implementadas.

Mediante Kiali y Prometheus obtuve los siguientes resultados:

- 100% de solicitudes exitosas durante el intervalo observado.
- 0% de errores HTTP.
- Latencia promedio entre 20 y 35 milisegundos durante el tráfico activo.
- 11 conexiones entre los componentes visualizados en el grafo.
- Seis pods de Bookinfo funcionando con sus respectivos sidecars.

Por otra parte, mediante CloudWatch Container Insights obtuve los siguientes resultados:

- Utilización de CPU del 8%.
- Utilización de memoria RAM del 39%.
- Dos nodos disponibles.
- 24 de 24 pods operativos.
- Registros de los contenedores mediante CloudWatch Logs Insights.

Todas las pruebas realizadas fueron respaldadas mediante capturas de pantalla. Los resultados corresponden a las condiciones de tráfico generadas durante la evaluación y no a una prueba de capacidad máxima del sistema.

## 9. Limpieza de recursos y control de costos

Una vez finalizadas las pruebas y recopiladas las evidencias, procedí a eliminar los recursos utilizados en AWS para evitar gastos innecesarios.

Realicé la eliminación de los siguientes recursos:

- Clúster EKS.
- Grupo de nodos.
- Instancias EC2.
- Balanceadores de carga.

Posteriormente, utilicé comandos de AWS CLI para comprobar el estado de los recursos y verificar que no quedaran volúmenes EBS. También identifiqué cuatro grupos de registros residuales de CloudWatch para su eliminación.

### Control del presupuesto

| Concepto | Valor |
|---|---:|
| Presupuesto inicial | USD 50,00 |
| Presupuesto utilizado | USD 5,30 |
| Presupuesto disponible | USD 44,70 |
| Porcentaje utilizado | 10,6% |
| Porcentaje conservado | 89,4% |

El presupuesto informado corresponde a la última consulta realizada en AWS Academy Learner Lab.

Las evidencias de eliminación de recursos y del presupuesto quedaron almacenadas en la carpeta de evidencias del proyecto.

## 10. Evidencias

Las capturas se organizan en la carpeta `evidencias/`. Los nombres siguientes son una guía de ubicación; verificar que coincidan con los archivos realmente incluidos. Ocultar identificadores de cuenta, datos personales y credenciales antes de publicar.

| Evidencia | Contenido |
|---|---|
| 22–24 | Nodos Ready, Istio y componentes de Kubernetes |
| 25–28 | Manifiestos, despliegue, sidecars y servicios Bookinfo |
| 29–33 | Gateway, acceso externo, HTTP 200 y generación de tráfico |
| 34–38 | Grafo, RPS, latencia, distribución y métricas de Kiali |
| 39–42 | Instalación y estado de CloudWatch, pods y grupos de logs |
| 43–47 | CPU, memoria, resumen de clúster y Logs Insights |
| 48–55 | Limpieza, comprobaciones y presupuesto |

## 11. Conclusiones y reflexión individual

### Aprendizajes obtenidos



### Dificultades durante la implementación



### Reflexión personal



## 12. Referencias

- Duoc UC. *3.2.2 Métricas y políticas de cumplimiento en CI-CD con Istios y Kiali*. Material de Ingeniería DevOps. Guía de instalación, namespace, sidecars y exposición de Kiali.
- Duoc UC. *3.1.1 Monitoreo y Observabilidad en un entorno Cloud*. Material de Ingeniería DevOps. Fundamentos de CloudWatch y monitoreo de infraestructura.
- Duoc UC. *Evaluación Parcial N°3: Observabilidad de microservicios con Istio, Kiali y CloudWatch*. Instrucciones y pauta de evaluación.
- Gabriel Grobier. [Repositorio de ejemplo del curso](https://github.com/GabrielGrobier/deploy-microservice-eks-kiali).
- Istio. [Bookinfo Application](https://istio.io/latest/docs/examples/bookinfo/) y [manifiestos v1.32.0](https://github.com/istio/istio/tree/1.32.0/samples/bookinfo).
- Kiali. [Documentación oficial](https://kiali.io/docs/).
- AWS. [CloudWatch Container Insights en EKS](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/deploy-container-insights-EKS.html).
- AWS. [Eliminación de un clúster EKS](https://docs.aws.amazon.com/eks/latest/userguide/delete-cluster.html).
- eksctl. [Documentación](https://eksctl.io/).
- Duoc UC. [Orientaciones para citar IA](https://bibliotecas.duoc.cl/ia).

## 13. Declaración del uso de inteligencia artificial

Durante el desarrollo del proyecto utilicé ChatGPT como herramienta de apoyo para consultar documentación técnica, comprender comandos, solucionar errores,organizar la documentación.

La implementación, pruebas y recopilación de evidencias fueron realizadas directamente en AWS Academy Learner Lab.

Herramienta utilizada: ChatGPT, OpenAI.

Referencia: https://chatgpt.com/