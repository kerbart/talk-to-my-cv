# Stage 1: build Vue frontend
FROM node:20-alpine AS build
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

# Stage 2: nginx with static files
FROM nginx:alpine

# Admin frontend
COPY --from=build /app/dist /usr/share/nginx/html/admin

# Public CV
COPY nginx/public /usr/share/nginx/html/public

COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
