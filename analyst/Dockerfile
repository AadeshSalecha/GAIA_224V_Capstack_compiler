# The runtime is pinned; no private knowledge snapshot or sample room is copied.
FROM registry.cloudflare.com/901763c0a6f9e041084fd13ce3dacf69/gaia-224v-demo@sha256:94890a3db8a766eab4234fe23a76b36caef88976df282f2430f9d1c6b0eda53e
ENV POSTGRES_DB=gaia_analyst_scratch \
    POSTGRES_USER=gaia \
    POSTGRES_PASSWORD=analyst-local-only \
    LOCAL_SCRATCH_DB_URL=postgresql://gaia:analyst-local-only@127.0.0.1:5432/gaia_analyst_scratch \
    ANALYST_REQUIRE_COMPUTE_AUTH=1
# A single build step also keeps small VFS-based cloud builders within disk limits.
RUN --mount=type=bind,source=.,target=/tmp/source \
    --mount=type=secret,id=proxy_ca,target=/run/build-ca.pem \
    apt-get update -qq && apt-get install -y --no-install-recommends tesseract-ocr && rm -rf /var/lib/apt/lists/* \
    && if [ -f /run/build-ca.pem ]; then export PIP_CERT=/run/build-ca.pem; fi \
    && pip install --no-cache-dir -r /tmp/source/analyst/requirements.txt \
    && rm -rf /app/demo /app/capstack /opt/gaia-postgres \
    && mkdir -p /app/analyst /app/db /opt/gaia-postgres \
    && cp /tmp/source/analyst/*.py /tmp/source/analyst/vocabulary.json /tmp/source/analyst/start.sh /app/analyst/ \
    && cp -r /tmp/source/capstack /app/capstack \
    && find /app/capstack -type d -name __pycache__ -exec rm -rf {} + \
    && cp /tmp/source/db/schema.sql /app/db/schema.sql \
    && chown postgres:postgres /opt/gaia-postgres && chmod 700 /opt/gaia-postgres
EXPOSE 8080
ENTRYPOINT ["bash", "/app/analyst/start.sh"]
