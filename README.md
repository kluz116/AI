# Flask AI Application with Docker

This repository contains a Flask application with Docker configuration for easy deployment.

## Features

- Flask web application with AI capabilities
- Vector database for semantic search using ChromaDB
- Docker and Docker Compose configuration
- Nginx as a reverse proxy
- Gunicorn as a production WSGI server

## Docker Setup

### Prerequisites

- Docker and Docker Compose installed on your system

### Running the Application

1. Clone this repository:
   ```
   git clone <repository-url>
   cd <repository-directory>
   ```

2. Start the application with Docker Compose:
   ```
   docker-compose up -d
   ```

3. Access the application:
   - Web interface: http://localhost:3096
   - API endpoint: http://localhost:3096/api

### Development Mode

For development, you can modify the `docker-compose.yml` file to use Flask's built-in server instead of Gunicorn:

```yaml
command: python app.py  # Replace the gunicorn command with this
```

### SSL Configuration

To enable HTTPS:

1. Place your SSL certificates in the `nginx/ssl` directory:
   - Certificate file: `cert.pem`
   - Key file: `key.pem`

2. Uncomment the HTTPS server block in `nginx/conf.d/app.conf` (port 3096)

3. Restart the containers:
   ```
   docker-compose down
   docker-compose up -d
   ```

4. Access the application via HTTPS:
   - https://localhost:3096

## Project Structure

- `app.py`: Main Flask application
- `Dockerfile`: Docker image configuration
- `docker-compose.yml`: Multi-container Docker configuration
- `nginx/`: Nginx configuration files
  - `conf.d/app.conf`: Nginx server configuration
  - `ssl/`: Directory for SSL certificates
- `static/`: Static files served by Nginx
- `models/vector_db/`: Persistent storage for vector database

## Environment Variables

The following environment variables can be configured in the `docker-compose.yml` file:

- `FLASK_DEBUG`: Set to `True` for development mode
- `FLASK_SECRET_KEY`: Secret key for session security

## Maintenance

### Viewing Logs

```
docker-compose logs -f
```

### Rebuilding the Containers

```
docker-compose up -d --build
```

### Stopping the Application

```
docker-compose down
```