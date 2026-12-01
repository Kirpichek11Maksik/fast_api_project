FROM python:3.12-slim
WORKDIR /code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
WORKDIR /code/app
CMD ["gunicorn", "main:app", "-c", "infrastructure/gunicorn.conf.py"]