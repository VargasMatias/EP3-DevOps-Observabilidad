# Usa un tiempo de ejecución oficial de Python como imagen base
FROM python:3.9-slim-buster

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Instala cualquier paquete necesario
RUN pip install Flask requests

# Copia el contenido del directorio actual al contenedor en /app
COPY . /app

# Expone el puerto 5000 al exterior del contenedor
EXPOSE 5000

# Ejecuta la aplicación cuando el contenedor se inicie
CMD ["python", "app.py"]