FROM python
ARG API_TOKEN
COPY . .
RUN apt-get update
RUN pip install -r requirements.txt
ADD https://example.com/arac.tar.gz /opt/
CMD ["python", "sunucu.py"]
