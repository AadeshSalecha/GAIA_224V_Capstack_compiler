FROM postgres:16-bookworm
RUN apt-get update -qq && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY demo/requirements.txt /app/demo/requirements.txt
RUN --mount=type=secret,id=proxy_ca,target=/run/build-ca.pem python3 -m venv /opt/venv && if [ -f /run/build-ca.pem ]; then export PIP_CERT=/run/build-ca.pem; fi; /opt/venv/bin/pip install --no-cache-dir -r /app/demo/requirements.txt
ENV PATH="/opt/venv/bin:$PATH" POSTGRES_USER=gaia POSTGRES_PASSWORD=demo-local-only POSTGRES_DB=gaia_demo LOCAL_DB_URL=postgresql://gaia:demo-local-only@127.0.0.1:5432/gaia_demo PGDATA=/opt/gaia-postgres
COPY capstack /app/capstack
COPY db/schema.sql /app/db/schema.sql
COPY demo /app/demo
RUN bash /app/demo/start.sh --prepare
EXPOSE 8080
ENTRYPOINT ["bash", "/app/demo/start.sh"]
