"""
Process Monitor Module
Handles process discovery, metric collection, and process management.
"""

import psutil
import time
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ProcessInfo:
    """Data class to hold process information."""
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    memory_mb: float
    status: str


class ProcessMonitor:
    """Core class for monitoring and managing system processes."""
    
    def __init__(self):
        self.processes_cache = {}
        self.last_cpu_times = {}
    
    def get_all_processes(self) -> List[ProcessInfo]:
        """
        Retrieve all running processes with their metrics.
        Returns a list of ProcessInfo objects.
        """
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'status']):
            try:
                pid = proc.info['pid']
                name = proc.info['name'] or 'Unknown'
                status = proc.info['status'] or 'Unknown'
                
                # Get CPU percentage (requires interval for accuracy)
                cpu_percent = proc.cpu_percent(interval=0.1)
                
                # Get memory information
                memory_info = proc.memory_info()
                memory_mb = memory_info.rss / (1024 * 1024)  # Convert to MB
                memory_percent = proc.memory_percent()
                
                process_info = ProcessInfo(
                    pid=pid,
                    name=name,
                    cpu_percent=cpu_percent,
                    memory_percent=memory_percent,
                    memory_mb=memory_mb,
                    status=status
                )
                
                processes.append(process_info)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Process may have terminated or requires admin privileges
                continue
            except Exception as e:
                # Handle any other unexpected errors
                continue
        
        return processes
    
    def get_system_metrics(self) -> Dict[str, float]:
        """
        Get overall system CPU and memory usage.
        Returns a dictionary with cpu_percent and memory_percent.
        """
        return {
            'cpu_percent': psutil.cpu_percent(interval=0.1),
            'memory_percent': psutil.virtual_memory().percent,
            'memory_total_gb': psutil.virtual_memory().total / (1024 ** 3),
            'memory_used_gb': psutil.virtual_memory().used / (1024 ** 3),
            'memory_available_gb': psutil.virtual_memory().available / (1024 ** 3)
        }
    
    def kill_process(self, pid: int, force: bool = False) -> bool:
        """
        Terminate or kill a process by PID.
        
        Args:
            pid: Process ID to terminate
            force: If True, use kill() instead of terminate()
        
        Returns:
            True if successful, False otherwise
        """
        try:
            proc = psutil.Process(pid)
            if force:
                proc.kill()
            else:
                proc.terminate()
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            return False
        except Exception:
            return False
    
    def filter_processes(self, processes: List[ProcessInfo], search_term: str) -> List[ProcessInfo]:
        """
        Filter processes by name based on search term.
        
        Args:
            processes: List of ProcessInfo objects
            search_term: Search string (case-insensitive)
        
        Returns:
            Filtered list of ProcessInfo objects
        """
        if not search_term:
            return processes
        
        search_term = search_term.lower()
        return [
            proc for proc in processes
            if search_term in proc.name.lower()
        ]
