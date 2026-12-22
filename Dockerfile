
FROM python:3.13-slim

WORKDIR /app

# Install application dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && rm -f /usr/local/lib/python3.13/site-packages/pip/_vendor/bom.cdx.json

# Copy application source code
COPY ./app ./app

# Create a non-root user
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

# Run the application without root privileges
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
