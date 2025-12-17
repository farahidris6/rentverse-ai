# Use Python 3.10
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies (needed for compilation)
RUN apt-get update && apt-get install -y gcc

# Install Poetry (your python package manager)
RUN pip install poetry

# Copy project files
COPY . .

# Install dependencies (without creating a virtual env inside Docker)
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi

# Install uvicorn explicitly just in case
RUN pip install uvicorn

# Open port 8001
EXPOSE 8001

# Start the AI API
CMD ["uvicorn", "rentverse.main:app", "--host", "0.0.0.0", "--port", "8001"]