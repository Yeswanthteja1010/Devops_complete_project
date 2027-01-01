FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/Yeswanthteja1010/Devops_complete_project"
WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

#COPY app.py .
COPY app.py database.py ./

EXPOSE 5000

CMD ["gunicorn","--workers", "2", "--bind", "0.0.0.0:5000", "app:app"]


