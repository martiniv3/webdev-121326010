FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 appuser
COPY app app
COPY migrations migrations
COPY public public
COPY mcp-server mcp-server
RUN chown appuser:appuser /app
USER appuser
EXPOSE 3000
CMD ["python", "-m", "app.http"]
