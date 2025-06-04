# ML-AssetSelection

ML-AssetSelection is a full-stack application that simplifies the discovery and management of Machine Learning repositories for specific software engineering tasks. Its Python-based FastAPI backend uses SQLModel for data modeling and serves repository data via RESTful endpoints, while the Angular frontend delivers a user-friendly interface for browsing and interacting with repositories. Containerized using Docker Compose, ML-AssetSelection ensures consistency across development and production environments.

## Overview

This repository contains:

- **Backend:**  
  A Python service built with [FastAPI](https://fastapi.tiangolo.com/) and [SQLModel](https://sqlmodel.tiangolo.com/). It handles core business logic, data persistence, and exposes REST endpoints.

- **Frontend:**  
  An Angular web application serving as the user interface. All frontend code resides in the `frontend/` folder.

- **Database:**
  A PostgreSQL database defined in the Docker compose.

- **Docker Compose:**  
  A `docker-compose.yml` file is provided to spin up both backend and frontend containers (along with a database) in one command.

## Prerequisites

Ensure you have the following installed on your machine:

- [Git](https://git-scm.com/)
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/)
- **For local development without Docker:**
  - [Python 3.9+](https://www.python.org/downloads/)  
    - It’s recommended to use a virtual environment (e.g., `venv` or `conda`)
  - [Node.js 14+](https://nodejs.org/) and [npm](https://www.npmjs.com/) (or [Yarn](https://yarnpkg.com/))
  - [Angular CLI](https://angular.io/cli) (`npm install -g @angular/cli`)

## Getting Started

Now you will see how to deploy locally the project.
---

### Run with Docker Compose

1. **Clone the repository**  
   ```bash
   git clone https://github.com/your-username/ML-AssetSelection.git
   cd ML-AssetSelection
   ```

2. **Build and start all services**  
   ```bash
   docker compose up -f docker-compose-local.yml -d --build
   ```

  This command will:

    - Build the backend image (FastAPI + SQLModel)

    - Build the frontend image (Angular)

    - Spin up a PostgreSQL database (or your configured database)

    - Start all three containers in detached mode

3. **Access the application**

    - Frontend: http://localhost:4200

    - Backend OpenAPI docs: http://localhost:8000/docs

4. **Stop the services**

   ```bash
   docker compose down
   ```

### Configuration needed

- Create a .env.local file in the root directory and pasthe the following:
   ```bash
    POSTGRES_USER=mlasset
    POSTGRES_PASSWORD=mlasset
    DB_HOST=db
    DB_PORT=5432
    POSTGRES_DB=mlasset

    DATABASE_URL=postgresql+asyncpg://mlasset:mlasset@db:5432/mlasset

    API_URL=http://localhost:8000

    HF_ACCESS_TOKEN=your_hf_access_token
    GEMINI_TOKEN=your_gemini_token
   ```

   Adjust the DATABASE_URL to match your PostgreSQL credentials and host. When running with Docker Compose, the service name db resolves to the PostgreSQL container.

- Angular Environment (frontend/src/environments/environment.ts)
   
   ```bash
    export const environment = {
      production: false,
      apiUrl: 'http://localhost:8000'
    };
   ```

---

_Last updated: June 2025_