# Task Manager Clone 2026

A comprehensive process monitoring and management tool built with Python, featuring real-time process tracking, system metrics visualization, and resource alerts.

## Features

### Core Functionality
- **Process Discovery**: List all active processes with their unique Process IDs (PIDs)
- **Real-time Metrics**: Display CPU percentage and memory usage (both percentage and MB) for each process
- **Process Management**: Terminate or force kill selected processes
- **Live Updates**: Automatic refresh every 2 seconds using background threading

### Advanced Features
- **Search & Filter**: Real-time search to filter processes by name
- **Visual Charts**: Live line graphs showing CPU and RAM usage trends over time
- **Resource Alerts**: Automatic notifications when processes exceed predefined thresholds (>80% CPU or Memory)
- **System Information**: Display overall system CPU and memory statistics
- **Color Coding**: High CPU/memory processes are highlighted in the process list

## Requirements

- Python 3.7 or higher
- Windows, Linux, or macOS (cross-platform support via psutil)

## Installation

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

This will install:
- `psutil` (>=5.9.0) - Process and system utilities
- `matplotlib` (>=3.7.0) - For visualization charts

## Usage

Run the application:
```bash
python task_manager.py
```

### Interface Overview

The application window is divided into several sections:

1. **Process List (Left Panel)**
   - Search bar to filter processes by name
   - Table displaying: PID, Name, CPU%, Memory%, Memory (MB), Status
   - Processes sorted by CPU usage (highest first)
   - Color-coded rows for high CPU (red) and high memory (blue) processes

2. **Controls**
   - **Refresh**: Manually refresh the process list
   - **End Task**: Gracefully terminate the selected process
   - **Force End**: Force kill the selected process (use with caution)

3. **System Information (Right Panel)**
   - Real-time CPU percentage
   - Memory usage statistics (total, used, available)
   - Live CPU usage trend chart
   - Live memory usage trend chart

4. **Resource Alerts (Bottom Panel)**
   - Displays warnings when processes exceed resource thresholds
   - Shows process name, PID, and resource percentage

### Operations

#### Viewing Processes
- The process list automatically updates every 2 seconds
- Use the search bar to filter processes by name (case-insensitive)
- Click column headers to sort (if implemented)

#### Terminating Processes
1. Select a process from the list
2. Click "End Task" for graceful termination or "Force End" for immediate kill
3. Confirm the action in the dialog box

**Note**: Some processes may require administrator/root privileges to terminate.

#### Monitoring System Resources
- System-wide CPU and memory metrics are displayed in the right panel
- Charts show the last 60 data points (approximately 2 minutes of history)
- Alerts appear automatically when thresholds are exceeded

## Architecture

The application follows a modular architecture:

- **`process_monitor.py`**: Core process monitoring module
  - `ProcessMonitor` class: Handles process discovery, metric collection, and termination
  - `ProcessInfo` dataclass: Data structure for process information

- **`task_manager.py`**: Main GUI application
  - `TaskManagerApp` class: Manages UI, threading, and user interactions
  - Uses Tkinter for GUI and Matplotlib for charts
  - Background thread for non-blocking updates

## Technical Details

### Threading
The application uses a background thread to fetch process information without freezing the GUI. Updates are scheduled using `root.after()` to ensure thread-safe GUI operations.

### Error Handling
The application gracefully handles:
- Processes that terminate during scanning (`NoSuchProcess`)
- Processes requiring elevated privileges (`AccessDenied`)
- Zombie processes (`ZombieProcess`)

### Performance
- CPU percentage calculation uses a 0.1-second interval for accuracy
- Process list updates every 2 seconds to balance responsiveness and system load
- Charts maintain a rolling window of 60 data points

## Customization

### Alert Thresholds
You can modify alert thresholds in `task_manager.py`:
```python
self.cpu_alert_threshold = 80.0  # CPU percentage threshold
self.memory_alert_threshold = 80.0  # Memory percentage threshold
```

### Update Interval
Change the update frequency in the `update_loop()` method:
```python
time.sleep(2)  # Change to desired seconds
```

### Chart History Length
Modify the `maxlen` parameter in `system_metrics_history`:
```python
'cpu': deque(maxlen=60)  # Store last 60 data points
```

## Troubleshooting

### Permission Errors
- Some processes require administrator/root privileges to terminate
- Run the application with elevated privileges if needed:
  - Windows: Right-click and "Run as administrator"
  - Linux/macOS: Use `sudo python task_manager.py`

### High CPU Usage
- The application itself uses minimal resources
- If you notice high CPU usage, increase the update interval in `update_loop()`

### Missing Processes
- Some system processes may not appear due to permission restrictions
- This is normal behavior and handled gracefully by the application

## License

This project is provided as-is for educational and personal use.

## Future Enhancements

Potential improvements for future versions:
- Process priority modification
- Process affinity settings (CPU core assignment)
- Network usage monitoring
- Disk I/O statistics
- Export process list to CSV/JSON
- Process tree view (parent-child relationships)
- Customizable alert thresholds via UI
- Dark mode theme

## Contributing

Feel free to fork this project and submit pull requests for improvements!
