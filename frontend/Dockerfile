FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
# Django's collected static files. "backend" is the backend image, passed in by docker-compose.yml (additional_contexts).
COPY --from=backend /app/staticfiles /usr/share/nginx/static
EXPOSE 8080
