FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Les PDF et l'index sont montes en volumes (voir README.txt)
ENTRYPOINT ["python", "main.py"]
CMD ["chat"]
