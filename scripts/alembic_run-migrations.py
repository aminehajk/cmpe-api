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

def print_warning(msg):
    print(f"{Colors.WARNING}{Colors.BOLD}[WARNING]{Colors.ENDC} {msg}")

def main():
    print_status("=== Alembic migration script ===")

    try:
        # Exécution directe de la commande alembic upgrade head
        cmd = ["alembic", "upgrade", "head"]
        print_status(f"Executing: {' '.join(cmd)}")
        
        # Exécution interactive - laisse le terminal gérer l'entrée utilisateur
        result = subprocess.run(cmd, check=True)
        print_success("Alembic migrations applied successfully")
        print_success("Database schema updated successfully!")
        
    except subprocess.CalledProcessError as e:
        print_error(f"Alembic migration failed: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print_error("Alembic command not found. Please ensure alembic is installed and available in PATH.")
        sys.exit(1)

if __name__ == "__main__":
    main()