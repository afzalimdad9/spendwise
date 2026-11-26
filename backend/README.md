
# Backend container

The production image installs Python dependencies, copies the FastAPI
application and Alembic migration environment, applies migrations, and
starts Uvicorn. Database connectivity is supplied through environment
variables by Docker Compose.
