FROM python:3.11-slim
WORKDIR /app
# Install dependencies first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy all source files
COPY . .
EXPOSE 5000

CMD ["python", "app.py"]