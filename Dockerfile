FROM python:3.9-slim AS build

WORKDIR /app
COPY requirements.txt ./
RUN pip install --user --no-cache-dir -r requirements.txt


FROM python:3.9-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV PATH=/root/.local/bin:$PATH

COPY --from=build /root/.local /root/.local
COPY src ./src
COPY examples ./examples

CMD ["python", "-m", "src"]
