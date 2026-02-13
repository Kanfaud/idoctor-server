"""
UART Communication Thread
=========================
Handles serial port communication for hardware monitoring
"""

import sys
import serial
from PyQt6.QtCore import QThread, pyqtSignal
import logging

logger = logging.getLogger(__name__)


class UARTThread(QThread):
    """Background thread for UART serial communication"""
    
    data_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, port: str, baud: int):
        """
        Initialize UART thread
        
        Args:
            port: Serial port name (e.g., 'COM3')
            baud: Baud rate (e.g., 115200)
        """
        super().__init__()
        self.port = port
        self.baud = baud
        self._running = True
        logger.debug(f"UARTThread initialized: port={port}, baud={baud}")

    def run(self):
        """Main thread execution - reads from serial port and emits data"""
        try:
            logger.info(f"Opening serial port {self.port} at {self.baud} baud")
            with serial.Serial(self.port, self.baud, timeout=0.01) as ser:
                ser.set_buffer_size(rx_size=512000)
                logger.info(f"Serial port {self.port} opened successfully")
                
                while self._running:
                    if ser.in_waiting:
                        line = ser.readline().decode('utf-8', errors="ignore")
                        if line and self._running:
                            self.data_received.emit(line)
                    self.msleep(1)
                    
        except Exception as e:
            if self._running:
                error_msg = str(e)
                if "PermissionError" in error_msg or "Access is denied" in error_msg:
                    error_msg = f"Access Denied to {self.port}. Is another program (like Putty or another iDoctor window) using it?"
                
                logger.error(f"UART error on {self.port}: {error_msg}")
                self.error_occurred.emit(error_msg)

    def stop(self):
        """Stop the thread gracefully"""
        logger.info(f"Stopping UART thread on {self.port}")
        self._running = False
        self.wait(2000)
