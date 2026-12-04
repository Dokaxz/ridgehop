# Used by Smithery and Glama to build and inspect the server. Terrain tiles are downloaded at runtime.
FROM python:3.12-slim
# rasterio's manylinux wheel bundles GDAL but links the system libexpat.
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE NOTICE ./
COPY src ./src
RUN uv pip install --system --no-cache .
ENV LORASCOPE_CACHE=/tmp/lorascope
ENTRYPOINT ["lorascope"]
