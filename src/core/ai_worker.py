"""
AI Worker Thread
================
Handles AI-powered log analysis using Google Gemini API
"""

import re
import json
from collections import deque
from PyQt6.QtCore import QThread, pyqtSignal
import logging

logger = logging.getLogger(__name__)


class AIWorker(QThread):
    """Background thread for AI log analysis"""
    
    result_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, model, log_buffer: deque):
        """
        Initialize AI worker
        
        Args:
            model: Google Gemini AI model instance
            log_buffer: Deque containing log lines to analyze
        """
        super().__init__()
        self.model = model
        self.log_buffer = log_buffer
        self._running = True
        logger.debug("AIWorker initialized")

    def run(self):
        """Main thread execution - analyzes logs using AI"""
        try:
            if not self.log_buffer or not self._running:
                logger.warning("AI analysis skipped: empty buffer or stopped")
                return
            
            # Get last 400 lines from buffer
            log_chunk = "\n".join(list(self.log_buffer)[-400:])
            logger.info(f"Analyzing {len(log_chunk)} characters with AI")
            
            prompt = (
                "Analyze this hardware boot log. Respond ONLY with valid JSON: "
                '{"RAM":"OK/FAIL","STORAGE":"OK/FAIL","PMIC":"OK/FAIL","BATTERY":"OK/FAIL","SUMMARY":"text"}\n'
                f"Log:\n{log_chunk}"
            )
            
            response = self.model.generate_content(prompt)
            
            if not self._running:
                return
            
            # Extract JSON from response
            match = re.search(r'\{.*\}', response.text.strip(), re.DOTALL)
            if match:
                data = json.loads(match.group())
                logger.info(f"AI analysis complete: {data.get('SUMMARY', 'No summary')[:50]}...")
                self.result_ready.emit(data)
            else:
                logger.warning("AI response didn't contain valid JSON")
                self.error_occurred.emit("AI returned invalid format")
                
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse AI response: {e}"
            logger.error(error_msg)
            if self._running:
                self.error_occurred.emit(error_msg)
        except Exception as e:
            error_msg = f"AI analysis error: {e}"
            logger.error(error_msg, exc_info=True)
            if self._running:
                self.error_occurred.emit(str(e))
        finally:
            self.finished.emit()

    def stop(self):
        """Stop the thread"""
        logger.info("Stopping AI worker")
        self._running = False
