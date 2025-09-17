# Use the official Python 3.11 slim image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install required Python packages
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application files
COPY shorten_urls.py .
COPY urls.txt .

# Make the script executable
RUN chmod +x shorten_urls.py

# Command to run the application
CMD ["python", "shorten_urls.py"]
