# Quick Install

The original installer is unavailable. Follow the [manual setup guide](manual.md) for current JAR downloads and configuration, or see [Docker deployment](docker.md).

## Docker Compose

```yaml
version: "3.8"

services:
  # Ergo blockchain node
  node:
    image: ergoplatform/ergo
    container_name: mn-ergo-node
    command: --mainnet -c /etc/ergo.conf
    volumes:
      - ./.ergo:/home/ergo/.ergo
      - ./ergo.conf:/etc/ergo.conf:ro
    ports:
      - "127.0.0.1:9053:9053"
      - 9030:9030
    restart: unless-stopped
    # Increase or decrease the max heap value as required
    environment:
        - MAX_HEAP=4G
    logging:
      options:
        max-size: "10m"
        max-file: "3"
```

Run the node with

```bash
docker-compose up -d
```

Follow the logs with

```bash
docker logs -f mn-ergo-node -n 200
```
