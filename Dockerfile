FROM python:3.12.10-slim
WORKDIR /app
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "pytest", "--cov=opencarbridge", "--cov-branch", "--cov-fail-under=100"]
