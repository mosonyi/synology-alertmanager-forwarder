FROM python:3.11-slim
WORKDIR /app
RUN pip install flask requests
COPY forwarder.py /app/forwarder.py
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "/app/forwarder.py"]