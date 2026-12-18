#!/usr/bin/env python3.12

import subprocess
import sys

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_status(msg):
    print(f"{Colors.OKBLUE}{Colors.BOLD}[INFO]{Colors.ENDC} {msg}")

def print_success(msg):
    print(f"{Colors.OKGREEN}{Colors.BOLD}[SUCCESS]{Colors.ENDC} {msg}")

def print_error(msg):
    print(f"{Colors.FAIL}{Colors.BOLD}[ERROR]{Colors.ENDC} {msg}")

def main():
    print_status("=== Podman authentication and image pull script ===")

    REGISTRY_URL = "external-docker-mssql-server.repos.cm-cic.fr"
    USERNAME = "cmpe_podmssql_ni"
    IMAGE_NAME = "mssql/server:2022-latest"

    print_status("Step 1: Registry authentication")
    
    try:
        login_cmd = ["podman", "login", "-u", USERNAME, REGISTRY_URL]
        print_status(f"Executing: {' '.join(login_cmd)}")
        result = subprocess.run(login_cmd, check=True)
        print_success("Authentication successful")
        
    except subprocess.CalledProcessError as e:
        print_error(f"Authentication failed: {e}")
        sys.exit(1)
    
    print_status("Step 2: Image download")
    pull_cmd = ["podman", "pull", f"{REGISTRY_URL}/{IMAGE_NAME}"]
    
    try:
        print_status(f"Executing: {' '.join(pull_cmd)}")
        result = subprocess.run(pull_cmd, check=True)
        print_success("Image downloaded successfully")
        print_success("Process completed successfully!")
        print_status(f"Downloaded image: {REGISTRY_URL}/{IMAGE_NAME}")
        
    except subprocess.CalledProcessError as e:
        print_error(f"Image download failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()