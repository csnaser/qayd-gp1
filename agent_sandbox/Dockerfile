FROM python:3.11-slim
WORKDIR /agent
RUN pip install --no-cache-dir httpx
COPY scripted_agent.py .
# No tool credentials in this container by design.
CMD ["python", "scripted_agent.py", "Q3_Poisoned.txt", "manager@company.example"]
