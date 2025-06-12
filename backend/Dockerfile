FROM python:3.9-slim AS base

# create non-root user
RUN groupadd --gid 1000 appgroup \
 && useradd --uid 1000 --gid appgroup --shell /bin/sh --create-home appuser

WORKDIR /app
RUN chown appuser:appgroup /app

# install deps
COPY requirements.txt /app/
RUN pip install --upgrade pip \
 && pip install -r requirements.txt

USER appuser

# Copy only your application code (after .dockerignore has pruned everything else)
COPY --chown=appuser:appgroup app/ /app/app/

USER appuser

EXPOSE 80
ENTRYPOINT ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]
