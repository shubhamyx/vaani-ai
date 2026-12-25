# ---- Stage 1: build the static site ----
FROM node:24-alpine AS build
WORKDIR /app

# Install exactly what package-lock.json says (cached until it changes)
COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build          # type-checks, then outputs dist/

# ---- Stage 2: serve it with nginx ----
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80

