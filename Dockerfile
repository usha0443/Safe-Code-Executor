# Use official Python image
FROM python:3.11-slim

# Create app directory
WORKDIR /app

# Copy only requirements first for faster builds
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy rest of the application
COPY . .

# Expose port (your API uses 5050)
EXPOSE 5050

# Run the API
CMD ["python", "app.py"]
