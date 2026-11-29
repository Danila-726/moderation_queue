FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY main.py priority.py sample_complaints.csv ./

USER 10001:10001

ENTRYPOINT ["python", "main.py"]
CMD ["sample_complaints.csv"]