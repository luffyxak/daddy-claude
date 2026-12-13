# Deploy patterns

Pick the simplest target that fits the project and the team. Prefer what the project already uses; these are starting points, adapted with the `luffy` profile.

## Choosing a target

| Project | Simplest good target |
|---|---|
| Static site or SPA | the host's static hosting (Netlify, Vercel, Cloudflare Pages, GitHub Pages) |
| Next.js, Nuxt, SvelteKit, Remix | the framework's own adapter for the chosen host, or a Node container |
| API or web app with a database | a container on a managed platform (Fly.io, Render, Railway, Cloud Run, App Runner) plus a managed database |
| Background workers | the same container image with a different start command |
| CLI or library | a package registry release from CI on a version tag |
| Several services | containers with compose for local, the platform's multi-service config for production |

## Container baseline

Multi-stage, pinned slim base, dependencies before source for layer caching, non-root user, no build tools in the final image.

```dockerfile
# Node example; pin the exact version the project uses
FROM node:22.11-slim AS build
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable && pnpm install --frozen-lockfile
COPY . .
RUN pnpm build && pnpm prune --prod

FROM node:22.11-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

```dockerfile
# Python example with uv
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY . .
RUN uv sync --frozen --no-dev

FROM python:3.12-slim
WORKDIR /app
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"
RUN useradd --create-home app
USER app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`.dockerignore` at minimum: `.git`, `.env*`, `node_modules`, `.venv`, `dist`, `build`, test output and caches.

## Health checks

- `/health`: returns 200 when the process is up. No dependency calls, so a slow database does not get the container killed.
- `/ready`: returns 200 only when the app can serve (database reachable, migrations applied). Load balancers route on this one.

## CI deploy shape

1. On pull request: lint, test, build.
2. On merge to the main branch: build the image once, tag it with the commit SHA, deploy to staging, run smoke checks.
3. Promote the same image to production (manually approved or on a tag). Never rebuild between staging and production.
4. Keep the previous image tag; rolling back is deploying it again.

## Migrations

Make each migration safe to run while the previous version is still serving: add columns as nullable or with defaults, backfill separately, remove old columns in a later release. Run migrations as a separate step before the new version takes traffic.
