"""
ADB Logcat Communication Thread
================================
Handles ADB logcat and dmesg capture for Android devices
"""

import sys
import subprocess
from PyQt6.QtCore import QThread, pyqtSignal
import logging

logger = logging.getLogger(__name__)


class ADBLogcatThread(QThread):
    """Background thread for ADB logcat/dmesg capture"""
    
    data_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    device_list_ready = pyqtSignal(list)
    
    def __init__(self, device_id: str = None, filters: list = None, log_type: str = "logcat"):
        """
        Initialize ADB thread
        
        Args:
            device_id: ADB device ID (optional)
            filters: Logcat filters (optional)
            log_type: "logcat" or "dmesg"
        """
        super().__init__()
        self.device_id = device_id
        self.filters = filters or []
        self.log_type = log_type
        self._running = True
        self.process = None
        logger.debug(f"ADBLogcatThread initialized: device={device_id}, type={log_type}")
    
    def run(self):
        """Main thread execution - captures ADB logcat or dmesg"""
        try:
            # Build adb command based on log type
            cmd = ["adb"]
            if self.device_id:
                cmd.extend(["-s", self.device_id])
            
            if self.log_type == "dmesg":
                # Dmesg: kernel ring buffer logs
                cmd.extend(["shell", "su", "-c", "dmesg", "-w"])
                logger.info(f"Starting dmesg capture on {self.device_id or 'default device'}")
            else:
                # Logcat: Android system logs
                cmd.extend(["logcat", "-v", "time"])
                if self.filters:
                    cmd.extend(self.filters)
                logger.info(f"Starting logcat capture on {self.device_id or 'default device'}")
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            
            while self._running:
                line = self.process.stdout.readline()
                if line and self._running:
                    self.data_received.emit(line)
                elif not line:
                    if self.log_type == "dmesg":
                        self.error_occurred.emit(
                            "Dmesg ended. Device may not be rooted or dmesg doesn't support -w flag."
                        )
                    break
                    
        except Exception as e:
            if self._running:
                error_msg = str(e)
                if self.log_type == "dmesg" and "su" in error_msg:
                    error_msg = "Dmesg requires root access. Device must be rooted for live dmesg monitoring."
                logger.error(f"ADB error: {error_msg}", exc_info=True)
                self.error_occurred.emit(error_msg)
    
    def stop(self):
        """Stop the thread and terminate ADB process"""
        logger.info(f"Stopping ADB thread ({self.log_type})")
        self._running = False
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.wait(2000)
    
    @staticmethod
    def get_devices():
        """
        Get list of connected ADB devices
        
        Returns:
            List of device IDs
        """
        try:
            logger.debug("Querying ADB devices")
            result = subprocess.run(
                ["adb", "devices"],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            devices = []
            for line in result.stdout.split('\n')[1:]:  # Skip header
                if '\t' in line:
                    device_id = line.split('\t')[0].strip()
                    if device_id:
                        devices.append(device_id)
            logger.info(f"Found {len(devices)} ADB device(s)")
            return devices
        except subprocess.TimeoutExpired:
            logger.warning("ADB devices query timed out")
            return []
        except Exception as e:
            logger.error(f"Failed to get ADB devices: {e}")
            return []
