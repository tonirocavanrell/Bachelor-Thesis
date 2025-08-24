FROM node:20-slim

RUN apt-get update \
 && apt-get install -y python3 python3-pip python3-venv \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm install

COPY index.js ./

ENV PATH="/opt/venv/bin:$PATH"

COPY mcp_server mcp_server

EXPOSE 3001
CMD [ "node", "index.js" ]