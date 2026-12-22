FROM python:3.13-slim
WORKDIR /toolkit
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py providers.py models.json ./
COPY web web
ENV IN_CONTAINER=1 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8765
CMD ["python", "app.py"]
