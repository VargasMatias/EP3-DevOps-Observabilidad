# Microservicios en Amazon EKS con Observabilidad Kiali

Este proyecto implementa una arquitectura de microservicios desplegada en Amazon EKS (Elastic Kubernetes Service) con monitoreo y observabilidad usando Kiali e Istio Service Mesh.

## 🏗️ Arquitectura del Sistema

El proyecto consiste en **3 microservicios** desarrollados en Python con Flask:

### 📱 Frontend Service
- **Puerto**: 5000
- **Función**: Interfaz web que permite visualizar datos de posts y usuarios
- **Tipo de Servicio**: LoadBalancer (accesible desde internet)
- **Comunicación**: Se conecta con los servicios backend usando DNS interno de Kubernetes

### 🔧 Backend1 Service  
- **Puerto**: 5001
- **Función**: API que consume datos de posts desde JSONPlaceholder
- **Endpoint**: `/posts`
- **Tipo de Servicio**: ClusterIP (solo accesible dentro del clúster)

### 🔧 Backend2 Service
- **Puerto**: 5002
- **Función**: API que consume datos de usuarios desde JSONPlaceholder
- **Endpoint**: `/users`
- **Tipo de Servicio**: ClusterIP (solo accesible dentro del clúster)

### 📊 Kiali Service
- **Puerto**: 20001
- **Función**: Dashboard de observabilidad para monitorear el tráfico y la salud del service mesh
- **Tipo de Servicio**: LoadBalancer (accesible desde internet)

## 🚀 Tecnologías Utilizadas

- **Python 3.9**: Lenguaje de programación principal
- **Flask**: Framework web para los microservicios
- **Docker**: Containerización de aplicaciones
- **Kubernetes**: Orquestación de contenedores
- **Amazon EKS**: Servicio administrado de Kubernetes
- **Istio**: Service Mesh para observabilidad y gestión de tráfico
- **Kiali**: Dashboard de observabilidad para Istio
- **JSONPlaceholder**: API externa para datos de prueba

## 📁 Estructura del Proyecto

```
pythonMS/
├── backend1/
│   ├── app.py              # Servicio de posts
│   ├── dockerfile          # Imagen Docker
│   └── kubernetes/
│       ├── deployment.yaml # Despliegue K8s
│       └── service.yaml    # Servicio ClusterIP
├── backend2/
│   ├── app.py              # Servicio de usuarios
│   ├── dockerfile          # Imagen Docker
│   └── kubernetes/
│       ├── deployment.yaml # Despliegue K8s
│       └── service.yaml    # Servicio ClusterIP
├── frontend/
│   ├── app.py              # Interfaz web
│   ├── dockerfile          # Imagen Docker
│   └── kubernetes/
│       ├── deployment.yaml # Despliegue K8s
│       └── service.yaml    # Servicio LoadBalancer
└── istios-files/
    └── kubernetes/
        └── kiali-service.yaml # Configuración Kiali
```

## 🔄 Flujo de Funcionamiento

1. **Usuario accede al Frontend**: A través del LoadBalancer del frontend
2. **Frontend renderiza la interfaz**: Muestra botones para "Show Posts" y "Show Users"
3. **Solicitud de datos**: 
   - Al hacer clic en "Show Posts" → Frontend llama a `backend1-service:5001/posts`
   - Al hacer clic en "Show Users" → Frontend llama a `backend2-service:5002/users`
4. **Backends procesan**: Cada backend hace una llamada a JSONPlaceholder API
5. **Respuesta**: Los datos se muestran en formato JSON en la interfaz web

## 🐳 Configuración de Contenedores

### Imágenes Docker
- **Frontend**: `profegabogrobier/frontend-service:latest`
- **Backend1**: `profegabogrobier/backend1-service:latest`
- **Backend2**: `profegabogrobier/backend2-service:latest`

### Puertos Expuestos
- Frontend: 5000
- Backend1: 5001
- Backend2: 5002
- Kiali: 20001

## ⚙️ Configuración de Kubernetes

### Deployments
- **Réplicas**: 1 por servicio (configurable)
- **Estrategia**: Rolling update por defecto
- **Recursos**: Sin límites específicos definidos

### Services
- **Frontend**: LoadBalancer para acceso externo
- **Backends**: ClusterIP para comunicación interna
- **Kiali**: LoadBalancer para acceso al dashboard

## 📈 Observabilidad con Kiali

Kiali proporciona:
- **Visualización del Service Mesh**: Gráfico de servicios y sus comunicaciones
- **Métricas de tráfico**: Latencia, throughput, tasas de error
- **Monitoreo de salud**: Estado de los servicios y pods
- **Distributed tracing**: Seguimiento de requests entre servicios

## 🚀 Despliegue

### Prerrequisitos
1. Cluster EKS configurado
2. kubectl configurado para acceder al cluster
3. Istio instalado en el cluster
4. Kiali instalado en el namespace istio-system

### Pasos de Despliegue

1. **Aplicar configuraciones de Backend1**:
```bash
kubectl apply -f backend1/kubernetes/
```

2. **Aplicar configuraciones de Backend2**:
```bash
kubectl apply -f backend2/kubernetes/
```

3. **Aplicar configuraciones de Frontend**:
```bash
kubectl apply -f frontend/kubernetes/
```

4. **Configurar Kiali LoadBalancer**:
```bash
kubectl apply -f istios-files/kubernetes/kiali-service.yaml
```

### Verificación del Despliegue

```bash
# Verificar pods
kubectl get pods

# Verificar servicios
kubectl get services

# Verificar el estado de Kiali
kubectl get service kiali-lb -n istio-system
```

## 🔍 Acceso a los Servicios

Una vez desplegado, puedes acceder a:

- **Frontend**: `http://<frontend-loadbalancer-ip>`
- **Kiali Dashboard**: `http://<kiali-loadbalancer-ip>:20001`

## 🛠️ Desarrollo Local

Para desarrollo local de cada servicio:

```bash
# Instalar dependencias
pip install Flask requests

# Ejecutar servicio
python app.py
```

## 📊 APIs Disponibles

### Backend1 Service
- **GET /posts**: Retorna lista de posts desde JSONPlaceholder

### Backend2 Service  
- **GET /users**: Retorna lista de usuarios desde JSONPlaceholder

### Frontend Service
- **GET /**: Interfaz web principal
- **POST /show_posts**: Muestra posts en la interfaz
- **POST /show_users**: Muestra usuarios en la interfaz

## 🔧 Configuración de Red

### Comunicación Interna
Los servicios se comunican usando DNS interno de Kubernetes:
- `backend1-service:5001`
- `backend2-service:5002`

### Resolución de DNS
Kubernetes resuelve automáticamente los nombres de servicio dentro del mismo namespace.

## 🎯 Casos de Uso

Este proyecto es ideal para:
- **Aprendizaje de microservicios**: Arquitectura simple y clara
- **Práctica con Kubernetes**: Despliegue y gestión de servicios
- **Observabilidad**: Monitoreo de comunicación entre servicios
- **Service Mesh**: Implementación práctica de Istio
- **DevOps**: Pipeline de CI/CD para múltiples servicios

## 🚨 Consideraciones de Producción

Para un entorno de producción, considera:
- Configurar límites de recursos (CPU/memoria)
- Implementar health checks
- Configurar autoscaling horizontal
- Usar secrets para datos sensibles
- Implementar políticas de red
- Configurar SSL/TLS
- Implementar logging centralizado

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la licencia MIT.
