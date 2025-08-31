FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy server file
COPY server.py .

# Environment variables
ENV PYTHONUNBUFFERED=1

# Run the server in stdio mode
CMD ["python", "server.py"]
