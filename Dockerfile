FROM python:3.11-slim

WORKDIR /app

# Copy all files
COPY . .

# No dependencies to install for this simple project

# Default to bash shell
CMD ["/bin/bash"]