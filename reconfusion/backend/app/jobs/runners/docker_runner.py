"""Docker container runner for reconnaissance tools."""
import docker
from docker.errors import DockerException, ContainerError, ImageNotFound
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class DockerRunner:
    """Service for running tools in Docker containers."""
    
    def __init__(self):
        """Initialize Docker client."""
        try:
            self.client = docker.from_env()
            self.client.ping()
            logger.info("Docker client initialized successfully")
        except DockerException as e:
            logger.error(f"Failed to initialize Docker client: {e}")
            raise
    
    def run_tool(
        self,
        image: str,
        command: Optional[str] = None,
        volumes: Optional[Dict[str, dict]] = None,
        environment: Optional[Dict[str, str]] = None,
        network_mode: str = "bridge",
        remove: bool = True,
        detach: bool = False
    ) -> Dict:
        """
        Run a tool in a Docker container.
        
        Args:
            image: Docker image name (e.g., "instrumentisto/nmap:latest")
            command: Command to run in container
            volumes: Volume mappings {host_path: {"bind": container_path, "mode": "rw"}}
            environment: Environment variables
            network_mode: Docker network mode
            remove: Remove container after execution
            detach: Run container in detached mode
            
        Returns:
            Dictionary with exit_code, stdout, stderr, and container info
        """
        try:
            logger.info(f"Running container: {image}")
            logger.info(f"Command: {command}")
            
            # Pull image if not present
            try:
                self.client.images.get(image)
            except ImageNotFound:
                logger.info(f"Pulling image: {image}")
                self.client.images.pull(image)
            
            # Run container
            container = self.client.containers.run(
                image=image,
                command=command,
                volumes=volumes or {},
                environment=environment or {},
                network_mode=network_mode,
                remove=remove,
                detach=detach,
                stdout=True,
                stderr=True
            )
            
            if detach:
                # For detached containers, wait for completion
                result = container.wait()
                logs = container.logs()
                stdout = logs.decode('utf-8', errors='replace')
                stderr = ""
                exit_code = result['StatusCode']
            else:
                # For non-detached, container is already complete
                stdout = container.decode('utf-8', errors='replace') if isinstance(container, bytes) else ""
                stderr = ""
                exit_code = 0
            
            logger.info(f"Container completed with exit code: {exit_code}")
            
            return {
                "exit_code": exit_code,
                "stdout": stdout,
                "stderr": stderr,
                "success": exit_code == 0
            }
            
        except ContainerError as e:
            logger.error(f"Container error: {e}")
            return {
                "exit_code": e.exit_status,
                "stdout": e.stdout.decode('utf-8', errors='replace') if e.stdout else "",
                "stderr": e.stderr.decode('utf-8', errors='replace') if e.stderr else str(e),
                "success": False
            }
            
        except DockerException as e:
            logger.error(f"Docker exception: {e}")
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "success": False
            }
    
    def build_volume_mapping(self, host_path: str, container_path: str, mode: str = "rw") -> Dict:
        """
        Build a volume mapping dictionary.
        
        Args:
            host_path: Path on host
            container_path: Path in container
            mode: Access mode ("rw" for read-write, "ro" for read-only)
            
        Returns:
            Volume mapping dictionary
        """
        return {
            host_path: {
                "bind": container_path,
                "mode": mode
            }
        }
    
    def cleanup_containers(self, filters: Optional[Dict] = None):
        """
        Clean up stopped containers.
        
        Args:
            filters: Container filters (e.g., {"status": "exited"})
        """
        try:
            containers = self.client.containers.list(all=True, filters=filters or {})
            for container in containers:
                try:
                    container.remove(force=True)
                    logger.info(f"Removed container: {container.id[:12]}")
                except Exception as e:
                    logger.error(f"Failed to remove container {container.id[:12]}: {e}")
        except Exception as e:
            logger.error(f"Failed to cleanup containers: {e}")
