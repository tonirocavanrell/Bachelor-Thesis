# ML-AssetSelection

ML-AssetSelection is a full-stack application that simplifies the discovery and management of Machine Learning repositories for specific software engineering tasks. Its robust Spring Boot backend processes and serves repository data, while the integrated frontend delivers a user-friendly interface for browsing and interacting with repositories. Containerized using Docker Compose, ML-AssetSelection ensures consistency across development and production environments.

## Overview

This repository contains a full-stack application with the following components:

- **Backend:**  
  A Java-based service built with [Spring Boot](https://spring.io/projects/spring-boot) and Maven. It handles core business logic and API endpoints.
  
- **Frontend:**  
  A web application that serves as the user interface. The code for this component resides in the `frontend` folder.

- **Docker Compose:**  
  A `docker-compose.yml` file is provided to simplify running the application in a containerized environment.

## Prerequisites

Before you begin, ensure you have the following installed:

- [Git](https://git-scm.com/)
- [Java JDK 11+](https://www.oracle.com/java/technologies/javase-jdk11-downloads.html) (or the version your project requires)
- [Maven](https://maven.apache.org/) for building the backend
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) for containerized deployment

## Getting Started

### Clone the Repository

Clone this repository to your local machine, enter to the root project directory and run:

```bash
docker compose up -d --build