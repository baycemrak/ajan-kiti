FROM python:3.12-slim
WORKDIR /uygulama
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --system uygulama
USER uygulama
CMD ["python", "sunucu.py"]
