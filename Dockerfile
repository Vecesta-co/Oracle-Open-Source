# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

# Multi-stage build for ORACLE-OS
FROM python:3.12-slim as builder

WORKDIR /app
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_VIRTUALENVS_CREATE=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN pip install poetry

COPY pyproject.toml ./
RUN poetry install --no-dev --no-root

# Runtime stage
FROM python:3.12-slim as runtime

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"

COPY oracle/ ./oracle/

# Create non-root user
RUN useradd -m oracle && chown -R oracle:oracle /app
USER oracle

EXPOSE 8000

CMD ["uvicorn", "oracle.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Constructed and Owned by Vecêstá.co
