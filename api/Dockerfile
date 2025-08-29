FROM --platform=linux/arm64 python:3.13.4
# FROM --platform=linux/amd64 python:3.12
# FROM python:3.12

# Download the latest installer
ADD https://astral.sh/uv/install.sh /uv-installer.sh

# Run the installer then remove it
RUN sh /uv-installer.sh && rm /uv-installer.sh

# Ensure the installed binary is on the `PATH`
ENV PATH="/root/.local/bin/:$PATH"

# 
WORKDIR /fastapi

# 
COPY pyproject.toml uv.lock ./

RUN uv sync

COPY src/ src/

ENV PATH="/fastapi/.venv/bin:$PATH"

# 
CMD ["uv", "run", "python", "src/main.py"]