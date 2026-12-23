# FastAPI pgvector Search

A FastAPI application with a webpage for searching the PostgreSQL `items` table using pgvector's L2 (Euclidean) distance.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or another Docker installation) installed and running.
- A PostgreSQL database with the [pgvector](https://github.com/pgvector/pgvector) extension installed and enabled.
- An `items` table with `id`, `content`, and a three-dimensional `embedding` column:

  ```sql
  CREATE EXTENSION IF NOT EXISTS vector;

  CREATE TABLE items (
      id bigserial PRIMARY KEY,
      content text,
      embedding vector(3)
  );
  ```

  For a quick test, add the sample rows:

  ```sql
  INSERT INTO items (content, embedding) VALUES
      ('Apple', '[1, 2, 3]'),
      ('Banana', '[4, 5, 6]'),
      ('Cherry', '[1, 2, 4]');
  ```

## Build and run the application with Docker

The process has four steps:

```mermaid
flowchart TD
    A["1. Configure Dockerfile and DATABASE_URL"] --> B["2. Build image<br/>docker build -t fastapi-hello ."]
    B --> C["3. Run container with database URL"]
    C --> D["4. Open search page<br/>http://localhost:8000"]
    D --> E["Enter X, Y, Z query vector"]
    E --> F["FastAPI queries items by L2 distance"]
    F --> G["Show nearest items"]
```

### 1. Configure the Dockerfile and database connection

The project already contains a `Dockerfile` based on `python:3.12-slim`. It installs FastAPI, Uvicorn, and the PostgreSQL driver. The database connection is supplied at container startup through `DATABASE_URL`; do not put database passwords in the Dockerfile or commit them to source control.

### 2. Build the Docker image

Start Docker Desktop and wait for it to finish starting. Then open a terminal and change to the project directory:

```bash
cd /path/to/fastapi
```

Replace `/path/to/fastapi` with the location where you saved this project. Build the image:

```bash
docker build -t fastapi-hello .
```

### 3. Run the container

Pass the PostgreSQL connection URL when starting the container. Replace the example values with your database's username, password, host, port, and database name:

```bash
docker run --rm -p 8000:8000 \
  -e DATABASE_URL='postgresql://USER:PASSWORD@HOST:5432/DBNAME' \
  fastapi-hello
```

If PostgreSQL is running directly on your Mac, use `host.docker.internal` for `HOST` instead of `localhost`. Keep the terminal open while the app runs.

### 4. Access the API

Open [http://localhost:8000](http://localhost:8000) and enter three numeric coordinates for the query vector. The app searches `items.embedding` with pgvector's `<->` operator (L2 distance) and shows the 10 nearest rows. With the sample rows above, searching for `(1, 2, 3)` returns Apple first with distance `0`. To stop the app, return to the terminal running the container and press **Ctrl+C**.

## Project files

- `main.py` serves the search form and queries the `items` table.
- `requirements.txt` lists FastAPI, Uvicorn, and psycopg.
- `Dockerfile` builds and starts the application on port `8000`.