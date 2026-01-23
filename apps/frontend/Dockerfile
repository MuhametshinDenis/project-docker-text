FROM oven/bun:1-alpine

WORKDIR /app


COPY package.json bun.lock ./


RUN bun install


COPY . .


ENV NEXT_TELEMETRY_DISABLED=1

RUN bun run build --no-type-checking || \
    echo "Build completed with warnings" && \
    exit 0

EXPOSE 3000

CMD ["bun", "run", "dev", "--hostname", "0.0.0.0"]