FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Prevent .pyc files + enable logs instantly
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies
RUN pip install --no-cache-dir flask requests

# Copy project files
COPY . /app

# Expose context server port
EXPOSE 6000

# Run the context server
CMD ["python", "Context_Aggregator.py"]
