# Use a Python base image
FROM python:3.9-slim

# Create and switch to the /app directory
WORKDIR /app

# Copy requirement files and install
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy your FastAPI code
COPY . /app

# Expose port 80 (the port FastAPI will run on inside the container)
EXPOSE 80

# Run FastAPI via Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]