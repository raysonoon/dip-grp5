# Build context must be the repository root (see apps/api/Dockerfile).
FROM node:20-alpine AS build

WORKDIR /app

COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci

COPY apps/web ./

# Vite inlines VITE_* variables at build time. Railway passes service
# variables as Docker build args, so declare them here.
ARG VITE_API_BASE_URL
ARG VITE_SUPABASE_URL
ARG VITE_SUPABASE_PUBLISHABLE_KEY
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL \
    VITE_SUPABASE_URL=$VITE_SUPABASE_URL \
    VITE_SUPABASE_PUBLISHABLE_KEY=$VITE_SUPABASE_PUBLISHABLE_KEY

RUN npm run build

FROM node:20-alpine
RUN npm install -g serve
COPY --from=build /app/dist /app
EXPOSE 3000
# `-s` provides the SPA history fallback for client routes like /vendors/:id.
CMD ["sh", "-c", "serve -s /app -l ${PORT:-3000}"]
