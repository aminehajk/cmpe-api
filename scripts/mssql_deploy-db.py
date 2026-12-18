#!/usr/bin/env python3.12
import os
import subprocess
import sys
import time
import getpass
import base64
import shutil
from dotenv import set_key

IMAGE_NAME = "external-docker-mssql-server.repos.cm-cic.fr/mssql/server:2022-latest"
SQL_PASSWORD = "Password123*"
SQL_SCRIPT_PATH = "./scripts/SQL/CMPE_Main_NI_UserSetup_20260224.sql"
CONTAINER_SCRIPT_PATH = "/tmp/script.sql"
ENV_FILE_PATH = ".env"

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

def ask_confirmation(question, default="yes"):
    while True:
        ans = input(f"{question} (yes/no) [{default}]: ").strip().lower()
        if not ans:
            ans = default
        if ans in ['yes', 'y']:
            return True
        elif ans in ['no', 'n']:
            return False
        else:
            print("Please respond with 'yes' or 'no'.")

def check_command(cmd, success_msg, error_msg):
    try:
        result = subprocess.run(cmd, shell=False, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print_success(success_msg)
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"{error_msg}: {e.stderr.decode('utf-8')}")
        sys.exit(1)
    except FileNotFoundError as e:
        print_error(f"Command not found: {e}")
        sys.exit(1)

def stop_container_gracefully(container_name):
    try:
        result = subprocess.run(["podman", "ps", "-aq", "--filter", f"name={container_name}"], capture_output=True, text=True)
        if not result.stdout.strip():
            print_status(f"Container {container_name} does not exist")
            return

        result = subprocess.run(["podman", "ps", "--filter", f"name={container_name}"], capture_output=True, text=True)
        if result.stdout.strip():
            print_status(f"Stopping container {container_name}...")

            try:
                subprocess.run(["podman", "stop", container_name, "--time", "15"], check=True, capture_output=True)
                print_success("Container stopped successfully")
                return
            except subprocess.CalledProcessError:
                print_warning("Failed to stop container gracefully, checking if it's already stopped...")

            result = subprocess.run(["podman", "ps", "--filter", f"name={container_name}"], capture_output=True, text=True)
            if result.stdout.strip():
                print_warning("Container still running, attempting force stop...")
                try:
                    subprocess.run(["podman", "kill", container_name], check=True, capture_output=True)
                    print_success("Container killed successfully")
                except subprocess.CalledProcessError as e:
                    if "container state improper" in str(e) or "can only kill running containers" in str(e):
                        print_warning("Container already stopped or in improper state")
                    else:
                        raise e
            else:
                print_success("Container stopped successfully")
        else:
            print_status(f"Container {container_name} already stopped")
    except Exception as e:
        print_error(f"Error stopping container: {e}")
        sys.exit(1)

def step_1_environment_verification():
    print_status("=== Step 1: Environment Verification ===")
    try:
        result = subprocess.run(['which', 'podman'], capture_output=True, text=True)
        if result.returncode == 0:
            print_success("Podman is properly installed")
            print()
        else:
            print_error("Podman is not installed or not in PATH")
            sys.exit(1)
    except Exception as e:
        print_error(f"Error checking podman installation: {e}")
        sys.exit(1)

def step_2a_get_port():
    print_status("=== Step 2a: Get Port for New Container ===")
    try:
        result = subprocess.run(["podman", "ps", "-a", "--format", "{{.ID}} {{.Names}} {{.Ports}}"], capture_output=True, text=True)
        containers = result.stdout.strip().split("\n")
        used_ports = set()

        if containers and containers != ['']:
            print("Existing containers and their ports:")
            for container in containers:
                parts = container.strip().split()
                if len(parts) >= 3:
                    container_name = parts[1]
                    container_ports = parts[2]
                    print(f"Container Name: {container_name}, Ports: {container_ports}")
                    if container_ports != "N/A" and container_ports != "-":
                        for port_mapping in container_ports.split(','):
                            if ':' in port_mapping:
                                host_port = port_mapping.split(':')[1].split('->')[0]
                                used_ports.add(host_port)
                else:
                    print(f"Skipping malformed line: {container}")
        else:
            print("No existing containers found.")

        result = subprocess.run(["ss", "-tuln"], capture_output=True, text=True)
        system_ports = set()
        for line in result.stdout.split("\n"):
            if "LISTEN" in line:
                parts = line.split(":")
                if len(parts) > 1:
                    port = parts[1].split(" ")[0]
                    system_ports.add(port)

        while True:
            port = input("Please enter the port to use for the new container (default 1433): ").strip()
            if not port:
                port = "1433"
            if port in used_ports or port in system_ports:
                print_warning(f"Port {port} is already in use. Please choose another port.")
            else:
                print_success(f"Port {port} is available.")
                return port
    except Exception as e:
        print_error(f"Error getting port: {e}")
        sys.exit(1)

def step_2_cleanup_existing_containers():
    print_status("=== Step 2: Cleanup Existing Containers ===")
    try:
        result = subprocess.run(
            ["podman", "ps", "-aq", "--filter", f"name={CONTAINER_NAME}"], capture_output=True, text=True
        )
        if result.stdout.strip():
            print_warning(f"Existing container {CONTAINER_NAME} detected")

            if not ask_confirmation("Do you want to abort the script? (the container already exists and might contain data you don't want to overwrite)", "no"):
                if ask_confirmation("Do you want to delete and recreate the existing container?"):
                    stop_container_gracefully(CONTAINER_NAME)
                    print_status("Removing existing container...")
                    subprocess.run(["podman", "rm", CONTAINER_NAME], check=True)
                    print_success("Container removed successfully")
                else:
                    print_status("Using existing container")
                    print_warning("Make sure the database does not already exist")
                    if not ask_confirmation("Continue with existing container?"):
                        print_status("Operation cancelled by user")
                        sys.exit(0)
            else:
                print_status("Operation cancelled by user")
                sys.exit(0)
        else:
            print_success("No existing container to clean up")
        print()
    except Exception as e:
        print_error(f"Error during cleanup: {e}")
        sys.exit(1)

def step_3_start_sql_server():
    print_status("=== Step 3: Starting SQL Server Container ===")
    cmd = [
        "podman", "run", "--replace",
        "-e", "ACCEPT_EULA=Y",
        "-e", f"MSSQL_SA_PASSWORD={SQL_PASSWORD}",
        "-p", f"{PORT}:1433",
        "--name", CONTAINER_NAME,
        "-d", IMAGE_NAME
    ]
    check_command(cmd, "SQL Server container started successfully", "Failed to start SQL Server container")
    print_status("Waiting for container preparation...")
    time.sleep(10)
    result = subprocess.run(["podman", "ps", "--filter", f"name={CONTAINER_NAME}"], capture_output=True, text=True)
    if result.stdout.strip():
        print_success("SQL Server container is running")
        print()
    else:
        print_error("SQL Server container did not start correctly")
        sys.exit(1)

def step_4_copy_script_to_container():
    print_status("=== Step 4: Copying SQL Script to Container ===")
    if not os.path.exists(SQL_SCRIPT_PATH):
        print_error(f"SQL script file not found: {SQL_SCRIPT_PATH}")
        sys.exit(1)
    cmd = ["podman", "cp", SQL_SCRIPT_PATH, f"{CONTAINER_NAME}:{CONTAINER_SCRIPT_PATH}"]
    check_command(cmd, "SQL script copied successfully", "Failed to copy SQL script to container")
    print()

def step_5_execute_sql_script():
    print_status("=== Step 5: Executing SQL Script ===")
    cmd = [
        "podman", "exec", "-i", CONTAINER_NAME,
        "/opt/mssql-tools18/bin/sqlcmd",
        "-S", "localhost",
        "-U", "sa",
        "-P", SQL_PASSWORD,
        "-C",
        "-i", CONTAINER_SCRIPT_PATH
    ]
    try:
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print_success("SQL script executed successfully")
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to execute SQL script: {e.stderr.decode('utf-8')}")
        sys.exit(1)

    print()    

def step_6_verify_creations():
    print_status("=== Step 6: Verification of Creations ===")

    queries = [
        ("Verifying database...", f"SELECT name, create_date FROM sys.databases WHERE name = 'CMPE_MAIN_NI';"),
        ("Verifying server accounts (logins)...", f"SELECT name, type_desc, create_date FROM sys.sql_logins WHERE name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO');"),
        ("Verifying database users...", f"USE CMPE_MAIN_NI; SELECT name, type_desc, create_date FROM sys.database_principals WHERE name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO');"),
        ("Verifying assigned roles...", """
            USE CMPE_MAIN_NI;
            SELECT
                r.name AS RoleName,
                m.name AS MemberName,
                r.principal_id,
                m.principal_id
            FROM sys.database_role_members rm
            INNER JOIN sys.database_principals r ON rm.role_principal_id = r.principal_id
            INNER JOIN sys.database_principals m ON rm.member_principal_id = m.principal_id
            WHERE m.name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO')
            ORDER BY r.name, m.name;
            """),
        ("Complete verification of created elements...", """
            SELECT 'DATABASE' as Type, name FROM sys.databases WHERE name = 'CMPE_MAIN_NI'
            UNION ALL
            SELECT 'LOGIN', name FROM sys.sql_logins WHERE name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO')
            UNION ALL
            SELECT 'USER', name FROM CMPE_MAIN_NI.sys.database_principals WHERE name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO')
            ORDER BY Type, name;
        """)
    ]

    for desc, query in queries:
        print_status(desc)
        cmd = [
            "podman", "exec", "-i", CONTAINER_NAME,
            "/opt/mssql-tools18/bin/sqlcmd",
            "-S", "localhost",
            "-U", "sa",
            "-P", SQL_PASSWORD,
            "-C",
            "-Q", query
        ]
        try:
            result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(result.stdout.decode('utf-8'))
        except subprocess.CalledProcessError as e:
            print_error(f"Query failed: {e.stderr.decode('utf-8')}")
    print()

def step_7_final_summary():
    print_status("=== Step 7: Final Summary ===")
    print_success("SQL Server user creation test automation completed successfully!")
    print_status(f"Container: {CONTAINER_NAME}")
    print_status(f"Image used: {IMAGE_NAME}")
    print_status("Database created: CMPE_MAIN_NI")
    print_status("Accounts created: CMPE_MAIN_NI_IAC, CMPE_MAIN_NI_IAC_DBO")
    print_status("=== For Manual Inspection ===")
    print_status(f"To connect manually to the container:")
    print_status(f"podman exec -it {CONTAINER_NAME} /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P {SQL_PASSWORD}")
    print_status("To list containers:")
    print_status("podman ps")
    print_status("To stop the container:")
    print_status(f"podman stop {CONTAINER_NAME}")
    print_status("To remove the container:")
    print_status(f"podman rm {CONTAINER_NAME}")
    print()

def step_8_update_env_file():
    print_status("=== Step 8: Updating .env File ===")
    print("Generate your REPO_API_TOKEN (to connect to Artifactory)")
    username = input("Enter your username : ")
    password = getpass.getpass("Enter your password : ")
    auth_string = f"{username}:{password}"
    print("\nSetup of DEV_PERSOID & DEV_TEAM")
    perso_id = input("Enter your PERSOID : ")
    dev_team = input("Enter your DEV_TEAM : ")

    try:
        encoded_auth = base64.b64encode(auth_string.encode('utf-8')).decode('utf-8').strip()
        print_success("Authentication string encoded successfully")
    except Exception as e:
        print_error(f"Failed to encode authentication string: {e}")
        sys.exit(1)

    http_header = encoded_auth
    env_example_path = "./config/.env.local.example"
    env_file_path = "./config/.env.local"
    alembic_env_example = "./alembic/.env.local.example"
    alembic_env_path = "./alembic/.env.local"

    def copy_env_file(src, dest):
        if os.path.exists(src):
            try:
                shutil.copy2(src, dest)
                print_success(f"Created {os.path.basename(dest)} from {os.path.basename(src)}")
            except Exception as e:
                print_error(f"Failed to copy {src} to {dest}: {e}")
                sys.exit(1)
        else:
            print_error(f"Source file not found: {src}")
            sys.exit(1)

    copy_env_file(env_example_path, env_file_path)
    copy_env_file(alembic_env_example, alembic_env_path)

    try:
        set_key(env_file_path, "REPO_API_TOKEN", http_header)
        set_key(env_file_path, "DB_PORT", str(PORT))
        set_key(env_file_path, "DATABASE_PORT", str(PORT))
        set_key(env_file_path, "DEV_PERSOID", perso_id)
        set_key(env_file_path, "DEV_TEAM", dev_team)
        set_key(alembic_env_path, "DB_PORT", str(PORT))
        print_success(f".env file updated with REPO_API_TOKEN, DB_PORT, DATABASE_PORT, DEV_PERSOID and DEV_TEAM")
        print_success(f"alembic .env file updated with DB_PORT")

    except Exception as e:
        print_error(f"Error updating .env files: {e}")
        sys.exit(1)

if __name__ == "__main__":
    CONTAINER_NAME = input("Please enter the container name: ")
    PORT = step_2a_get_port()
    step_1_environment_verification()
    step_2_cleanup_existing_containers()
    step_3_start_sql_server()
    step_4_copy_script_to_container()
    step_5_execute_sql_script()
    step_6_verify_creations()
    step_7_final_summary()
    step_8_update_env_file()