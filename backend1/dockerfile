FROM python:3.9-slim-buster
WORKDIR /app
RUN pip install Flask requests
COPY . /app
EXPOSE 5001
CMD ["python", "app.py"]