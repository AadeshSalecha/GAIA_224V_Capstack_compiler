# This image is PRIVATE and must only be bound to the JWT-gated internal Worker.
FROM registry.cloudflare.com/901763c0a6f9e041084fd13ce3dacf69/gaia-224v-demo@sha256:94890a3db8a766eab4234fe23a76b36caef88976df282f2430f9d1c6b0eda53e
ENV POSTGRES_DB=gaia_internal LOCAL_DB_URL=postgresql://gaia:demo-local-only@127.0.0.1:5432/gaia_internal GAIA_INTERNAL=1
# Bind mounts keep the compressed dump itself out of the final image layers.
RUN --mount=type=bind,source=data/db/gaia224v.sql.gz,target=/tmp/source.sql.gz \
    --mount=type=bind,source=demo/app.py,target=/tmp/app.py \
    --mount=type=bind,source=demo/internal,target=/tmp/setup \
    cp /tmp/app.py /app/demo/app.py && bash /tmp/setup/bootstrap.sh && cp /tmp/setup/start.sh /app/demo/start.sh
