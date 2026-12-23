# FastAPI Hello World

A minimal FastAPI application that responds with a greeting and can be run in Docker.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or another Docker installation) installed and running.

## Build and run the application with Docker

The process has four steps:

```mermaid
flowchart TD
    A["1. Create Dockerfile<br/>Choose base image and define app setup"] --> B["2. Build image<br/>docker build -t fastapi-hello ."]
    B --> C["3. Run container<br/>docker run --rm -p 8000:8000 fastapi-hello"]
    C --> D["4. Access API<br/>http://localhost:8000"]
    D --> E["Optional: API docs<br/>http://localhost:8000/docs"]
```

### 1. Create and configure the Dockerfile

Create a file named `Dockerfile` in the project directory. Choose a base image that includes the runtime you need. This app uses `python:3.12-slim`, a small Python base image. The remaining instructions customize the image by installing the app's dependencies, copying in the application, and setting the command Docker runs when the container starts:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Make sure `main.py` and `requirements.txt` are in the same project directory. Start Docker Desktop and wait for it to finish starting.

### 2. Build the Docker image

Open a terminal and change to the project directory. Replace the example path with the location where you saved this project:

```bash
cd /path/to/fastapi
```

Build the image:

```bash
docker build -t fastapi-hello .
```

The `-t fastapi-hello` option gives the image a name. The final `.` tells Docker to use the current directory as the build context. You can find the built image in Docker Desktop under **Images**, or list it with:

```bash
docker images
```

### 3. Run the container

Start the application from the built image and publish port `8000` from the container on your computer:

```bash
docker run --rm -p 8000:8000 fastapi-hello
```

Keep the terminal open while it runs. The `--rm` option removes the stopped container when you stop it.

### 4. Access the API

Open [http://localhost:8000](http://localhost:8000) in a browser. The API responds:

```json
{"message":"Hello, World!"}
```

You can also try the endpoint from another terminal:

```bash
curl http://localhost:8000
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API documentation. To stop the app, go back to the terminal running the container and press **Ctrl+C**.

## Project files

- `main.py` defines the FastAPI application and its `/` endpoint.
- `requirements.txt` lists FastAPI and Uvicorn, the ASGI server.
- `Dockerfile` installs the requirements and starts the app with Uvicorn on port `8000`.