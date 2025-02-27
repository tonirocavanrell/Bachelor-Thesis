# Use Node.js image to build the frontend
FROM node:18 AS build

# Set working directory
WORKDIR /app

# Copy package.json and install dependencies
COPY package.json package-lock.json ./
RUN npm install

# Copy the rest of the application code
COPY . .

# Build Angular app
RUN npm run build --prod

# Use Nginx to serve the Angular app
FROM nginx:latest
COPY --from=build /app/dist/iarepofinder-frontend /usr/share/nginx/html

# Expose port 80
EXPOSE 80

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
