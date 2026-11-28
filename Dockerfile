FROM python:3.12-alpine@sha256:4c47124a8391cb7a9f571164147d154777cf012a4ece5f86097130d7a4478111 AS builder
WORKDIR /build
RUN apk add --no-cache build-base
COPY app/requirements.txt .
RUN pip install --no-cache-dir --no-compile --prefix=/install -r requirements.txt

FROM python:3.12-alpine@sha256:4c47124a8391cb7a9f571164147d154777cf012a4ece5f86097130d7a4478111
WORKDIR /app

COPY --from=builder /install /usr/local
COPY app/ ./app/

LABEL org.bstu.student.id="230226" \
      org.bstu.variant="25" \
      org.bstu.course="RSIOT" \
      org.bstu.slug="230226-v25"

RUN chown -R 10001:10001 /app
USER 10001

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8105

HEALTHCHECK --interval=15s --timeout=3s --retries=3 --start-period=5s \
  CMD ["python", "-c", "import urllib.request as u,sys; sys.exit(0) if u.urlopen('http://127.0.0.1:8105/ready', timeout=2).status==200 else sys.exit(1)"]

CMD ["python", "-m", "app.server"]
