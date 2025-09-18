# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables to prevent generating .pyc files and to run in unbuffered mode
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set the working directory in the container
WORKDIR /app

# Create a non-root user and group to run the application
RUN addgroup --system app && adduser --system --group app

# Copy the requirements file and install dependencies
# Dependencies are installed as root before switching user
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Change the ownership of the application directory to the non-root user
RUN chown -R app:app /app

# Switch to the non-root user
USER app

# Expose the port the app runs on (as specified in deploy.sh)
EXPOSE 8080

# Define the command to run the application
CMD ["adk", "api_server", "--host", "0.0.0.0", "--port", "8080"]