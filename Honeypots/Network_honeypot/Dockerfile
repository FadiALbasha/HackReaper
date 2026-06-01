FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpcap0.8 \
    tcpdump \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir requests scapy

WORKDIR /app

# تأكد من وجود النقطة في نهاية السطر التالي
COPY Network_honeypot.py .

CMD ["python", "Network_honeypot.py"]
