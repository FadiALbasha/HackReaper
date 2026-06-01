FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
#COPY GeoLite2-City.mmdb /app/GeoLite2-City.mmdb

EXPOSE 80

CMD ["python", "web_honeypot.py"]
