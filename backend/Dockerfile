FROM python:3.9-slim

WORKDIR /app

# Install system dependencies (e.g. for mysql client)
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    build-essential \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install docker uvicorn[standard] pymysql cryptography python-multipart

COPY . .

# Command is overridden by docker-compose
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
