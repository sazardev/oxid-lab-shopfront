FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
RUN pip install --no-cache-dir this-package-does-not-exist-oxid-lab==9.9.9
EXPOSE 8000
CMD ["python", "-u", "app.py"]
