import time
from dataclasses import dataclass, field
from collections import defaultdict
from typing import List, Dict

@dataclass
class LogStats:
    start_time: float = field(default_factory=time.time)
    total_lines: int = 0
    error_count: int = 0
    warning_count: int = 0
    # Counts of issues per component (e.g., "Camera": 5)
    component_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    # List of timestamps (float) when errors occurred
    error_timestamps: List[float] = field(default_factory=list)

    def reset(self):
        """Reset all statistics"""
        self.start_time = time.time()
        self.total_lines = 0
        self.error_count = 0
        self.warning_count = 0
        self.component_counts.clear()
        self.error_timestamps.clear()

    def process_line(self, line: str, detected_issues: list = None):
        """Update stats based on a new log line and any detected issues"""
        self.total_lines += 1
        current_time = time.time()
        
        lower_line = line.lower()
        
        # Simple keyword matching for general stats
        if "error" in lower_line or "fail" in lower_line or "exception" in lower_line:
            self.error_count += 1
            self.error_timestamps.append(current_time)
        elif "warning" in lower_line:
            self.warning_count += 1
            
        # Aggregated component stats from PatternDetector
        if detected_issues:
            for issue in detected_issues:
                # issue structure matches what's returned by PatternDetector.analyze_line which writes to UI
                # We expect 'pattern' key if it comes from our detector
                # If issue is just a dict from pattern_detector.py
                if isinstance(issue, dict) and 'pattern' in issue:
                    # pattern object has .component attribute
                    component = issue['pattern'].component
                    if component:
                        self.component_counts[component] += 1
