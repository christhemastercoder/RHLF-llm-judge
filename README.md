## Local / Development Deployment

### Docker Compose (Recommended for Local Deployment and Development)

Pre-Requisites:

- Install podman or docker
- Install docker compose (for your docker/podman installation)

Instructions:

- rename or copy example.env to .env and update values
- `docker compose up -d`
- Open http://localhost:8000 in your web browser for swagger docs

### Python + UV (Requires your own postgres instance or using postgres in docker)

- rename or copy example.env to .env and update values
- Run your own postgres instance (or run just the postgres service in docker with `docker compose up -d postgres`)
- Change the hostname part of the POSTGRES_DB_URI environment variable to point to your postgres instance (if using the docker compose service postgres, you would change `@postgres:5432` to `@localhost:5432`)
- cd into `api/`
- run `uv run --env-file ../.env src/main.py`
- Open http://localhost:8000 in your web browser for swagger docs

### Development Notes

- This uses watsonx.ai as a LLM provider, refer to example.env
- Running in docker will mount source code into the container. You do not need to rebuild and rerun the container for your changes to take effect.
- The application will automatically restart on every save.
- The database will be rebuilt and re-populated on every restart (including those caused by saving a file) if OVERWRITE_DB_ON_STARTUP is set to True. This is accomplished via the `lifecycle` function passed to the FastAPI app in `src/main.py` which calls `create_db_tables` in `src/repository.py`.
- I suggest using dbeaver to connect to and view data in postgres while developing.
- IDs for most(if not all) of the entites are auto-generated incremental integers. Therefore, most endpoints can be tested with the auto-loaded data using the ID `1` or `2` (for example).
- Install [ruff](https://docs.astral.sh/ruff/installation/) and use it to format and lint the code before pushing commits with `ruff check --fix`.
