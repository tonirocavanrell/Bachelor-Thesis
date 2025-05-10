FROM node:18 AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# 2) serve with Nginx + SPA fallback
FROM nginx:alpine
# Replace default config
COPY nginx.default.conf /etc/nginx/conf.d/default.conf
# Your compiled files
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]