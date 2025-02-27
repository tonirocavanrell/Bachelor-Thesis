# Use OpenJDK base image
FROM openjdk:17-jdk-slim

# Install Python (needed for Hugging Face API)
RUN apt-get update && apt-get install -y python3 python3-pip

# Set working directory inside the container
WORKDIR /app

# Copy build artifact from target folder (Assuming your JAR is built there)
COPY target/iarepofinder-0.0.1-SNAPSHOT.jar backend.jar

# Copy Hugging Face scripts
COPY scripts/ /app/scripts/

# Install Python dependencies
RUN pip3 install huggingface_hub psycopg2-binary

# Expose application port
EXPOSE 8080

# Run Hugging Face script first, then start the backend
ENTRYPOINT ["sh", "-c", "python3 scripts/fetch_hf_data.py && java -jar backend.jar"]