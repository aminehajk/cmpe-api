#!/usr/bin/env python3.12
import subprocess
import sys
import time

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

def run_command(cmd, success_msg, error_msg):
    try:
        print_status(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=isinstance(cmd, str), text=True)
        print_success(success_msg)
        return True
    except subprocess.CalledProcessError as e:
        stderr_output = e.stderr.strip() if e.stderr else str(e)
        print_error(f"{error_msg}: {stderr_output}")
        return False

def get_existing_topics(container_name):
    try:
        if not ensure_container_running(container_name):
            return []

        list_topics_cmd = ["podman", "exec", container_name, "kafka-topics", "--list", "--bootstrap-server", "localhost:9092"]
        result = subprocess.run(list_topics_cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            topics = result.stdout.strip().split('\n')
            return [topic for topic in topics if topic.strip()]
        else:
            print_warning(f"Could not retrieve topics list: {result.stderr}")
            return []
    except Exception as e:
        print_error(f"Error retrieving topics: {e}")
        return []

def ensure_container_running(container_name, quiet=False):
    """Vérifie si le conteneur est running, sinon tente de le démarrer."""
    try:
        check_exists_cmd = ["podman", "ps", "-a", "--filter", f"name={container_name}", "--format", "{{.Names}}"]
        result = subprocess.run(check_exists_cmd, capture_output=True, text=True)
        
        if result.returncode != 0 or not result.stdout.strip():
            print_warning(f"Container '{container_name}' does not appear to exist at all.")
            return False

        check_running_cmd = ["podman", "ps", "--filter", f"name={container_name}", "--format", "{{.Status}}"]
        result = subprocess.run(check_running_cmd, capture_output=True, text=True)
        
        if result.returncode != 0 or not result.stdout.strip() or "Up" not in result.stdout.strip():
            print_warning(f"Container '{container_name}' is not running. Attempting to start...")
            start_cmd = ["podman", "start", container_name]
            if run_command(start_cmd, "Container started successfully", "Failed to start container"):
                print_status("Waiting for Kafka to stabilize...")
                time.sleep(5)
                if quiet:
                    return True
                print_success(f"Container '{container_name}' is running")
                return True
            return False
        else:
            if not quiet:
                print_status(f"Container '{container_name}' is running")
            return True
            
    except Exception as e:
        print_error(f"Error checking container status: {e}")
        return False

def check_and_remove_existing_container(container_name):
    try:
        check_cmd = ["podman", "ps", "-aq", "--filter", f"name={container_name}"]
        result = subprocess.run(check_cmd, capture_output=True, text=True)
        
        if result.stdout.strip():
            container_id = result.stdout.strip().split('\n')[0]
            print_warning(f"Container '{container_name}' already exists (ID: {container_id})")
            
            if ask_confirmation("Do you want to remove it and continue?", "yes"):
                print_status("Removing existing container...")
                remove_cmd = ["podman", "rm", "-f", container_id]
                if not run_command(remove_cmd, "Existing container removed successfully", "Failed to remove existing container"):
                    print_error("Unable to remove existing container")
                    return False
                print_status("Container removed, continuing...")
                return True
            else:
                print_status("Operation cancelled by user")
                return False
        return True
    except Exception as e:
        print_error(f"Error checking existing container: {e}")
        return False

def wait_for_kafka_ready(container_name, max_retries=30, retry_delay=5):
    print_status("Waiting for Kafka to be ready...")
    
    for attempt in range(max_retries):
        try:
            ensure_container_running(container_name, quiet=True)
            
            cmd = ["podman", "exec", container_name, "kafka-topics", "--list", "--bootstrap-server", "localhost:9092"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                print_success("Kafka is ready!")
                return True
            else:
                print_status(f"Kafka not ready yet (attempt {attempt + 1}/{max_retries})")
        except (subprocess.TimeoutExpired, subprocess.SubprocessError):
            print_status(f"Kafka not ready yet (attempt {attempt + 1}/{max_retries})")
        
        if attempt < max_retries - 1:
            time.sleep(retry_delay)
    
    print_error("Kafka did not become ready within the expected time")
    return False

def create_topic(container_name):
    while True:
        try:
            if not ensure_container_running(container_name, quiet=True):
                print_error("Cannot create topic: Container is not running.")
                return False

            existing_topics = get_existing_topics(container_name)
            
            while True:
                topic_name = input("Enter the name of the new topic: ").strip()
                if not topic_name:
                    print_warning("Topic name cannot be empty. Please try again.")
                    continue
                if topic_name in existing_topics:
                    print_warning(f"Topic '{topic_name}' already exists. Please choose a different name.")
                    if not ask_confirmation("Do you want to try again?", "yes"):
                        return False
                    continue
                else:
                    break
            
            partitions = input("Enter number of partitions (default 1): ").strip()
            if not partitions:
                partitions = "1"
            else:
                try:
                    int(partitions)
                except ValueError:
                    print_warning("Invalid partition count. Using default value 1.")
                    partitions = "1"
            
            replication_factor = input("Enter replication factor (default 1): ").strip()
            if not replication_factor:
                replication_factor = "1"
            else:
                try:
                    int(replication_factor)
                except ValueError:
                    print_warning("Invalid replication factor. Using default value 1.")
                    replication_factor = "1"
            
            print_status(f"Creating topic '{topic_name}' with {partitions} partitions and replication factor {replication_factor}...")
            create_cmd = [
                "podman", "exec", container_name,
                "kafka-topics", "--create",
                "--topic", topic_name,
                "--bootstrap-server", "localhost:9092",
                "--partitions", partitions,
                "--replication-factor", replication_factor
            ]
            
            if run_command(create_cmd, f"Topic '{topic_name}' created successfully", "Failed to create topic"):
                return True
            else:
                if ask_confirmation("Do you want to try again?", "yes"):
                    continue
                else:
                    return False
        except KeyboardInterrupt:
            print_status("Topic creation cancelled by user")
            return False
        except Exception as e:
            print_error(f"Unexpected error during topic creation: {e}")
            if ask_confirmation("Do you want to try again?", "yes"):
                continue
            else:
                return False

def main():
    image_name = "internal-docker-sit.repos.cm-cic.fr/kfka-kafka-dev-local:1.0.0"
    container_name = "kafka-kraft"
    
    try:
        print_status(f"Setting up Kafka container named '{container_name}'")
        run_command(["podman", "pull", image_name], "Kafka image pulled successfully", "Failed to pull Kafka image")
        
        container_exists = False
        try:
            check_cmd = ["podman", "ps", "-aq", "--filter", f"name={container_name}"]
            result = subprocess.run(check_cmd, capture_output=True, text=True)
            if result.stdout.strip():
                container_exists = True
        except Exception:
            pass
        
        if container_exists:
            print_warning(f"Container '{container_name}' already exists")

            if not ensure_container_running(container_name):
                print_error("Failed to start container. Please check podman logs.")
                sys.exit(1)

            print_status("Listing existing topics...")
            topics = get_existing_topics(container_name)
            
            if topics:
                print_status("Existing topics:")
                for topic in topics:
                    print(f"  - {topic}")
            else:
                print_status("No topics found in this Kafka container")

            if ask_confirmation("Do you want to create a new topic?", "yes"):
                if not create_topic(container_name):
                    print_error("Failed to create topic")
                    sys.exit(1)
            else:
                print_status("Skipping topic creation")
            print_success(f"Kafka setup completed successfully! Container '{container_name}' was used.")
            return
            
        else:
            if not check_and_remove_existing_container(container_name):
                sys.exit(1)

            run_command([
                "podman", "run", "-d",
                "--name=" + container_name,
                "-h", container_name,
                "-p", "127.0.0.1:9101:9101",
                "-p", "127.0.0.1:9092:9092",
                image_name
            ], f"Kafka container '{container_name}' started successfully", "Failed to start Kafka container")

            if not wait_for_kafka_ready(container_name):
                sys.exit(1)
            if ask_confirmation("Do you want to create a topic now?", "yes"):
                if not create_topic(container_name):
                    print_error("Failed to create topic")
                    sys.exit(1)
            else:
                print_status("Skipping topic creation")
            
            print_success(f"Kafka setup completed successfully! Container '{container_name}' was used.")
    except KeyboardInterrupt:
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()