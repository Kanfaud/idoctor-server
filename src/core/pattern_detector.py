"""
Diagnostic Pattern Detection
=============================
Automatically detects common hardware failures from log patterns
"""

import json
import os
import re
import logging
from dataclasses import dataclass, field
from typing import List, Optional, Dict

logger = logging.getLogger(__name__)


@dataclass
class DiagnosticPattern:
    """Represents a diagnostic pattern for hardware failure detection"""
    id: int
    name: str
    regex: str
    diagnosis: str
    solution: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    component: str
    _compiled_regex: Optional[re.Pattern] = field(default=None, init=False, repr=False)
    
    def __post_init__(self):
        """Compile regex pattern after initialization"""
        try:
            self._compiled_regex = re.compile(self.regex, re.IGNORECASE)
        except re.error as e:
            logger.error(f"Invalid regex in pattern {self.id} '{self.name}': {e}")
            self._compiled_regex = None
    
    def matches(self, line: str) -> bool:
        """Check if this pattern matches the given line"""
        if self._compiled_regex is None:
            return False
        return self._compiled_regex.search(line) is not None


@dataclass
class Issue:
    """Represents a detected issue in the log"""
    pattern: DiagnosticPattern
    line_num: int
    line_text: str
    
    def get_severity_color(self) -> str:
        """Get color code for severity level"""
        severity_colors = {
            'CRITICAL': '#FF0000',  # Red
            'HIGH': '#FF6600',      # Orange
            'MEDIUM': '#FFCC00',    # Yellow
            'LOW': '#3498db'        # Blue
        }
        return severity_colors.get(self.pattern.severity, '#999999')


class PatternDetector:
    """Detects hardware failure patterns in log files"""
    
    def __init__(self, patterns_file: str = "diagnostic_patterns.json"):
        """
        Initialize pattern detector
        
        Args:
            patterns_file: Path to JSON file containing diagnostic patterns
        """
        self.patterns: List[DiagnosticPattern] = []
        self.detected_issues: List[Issue] = []
        self.patterns_file = patterns_file
        self.load_patterns()
        
    def load_patterns(self):
        """Load diagnostic patterns from JSON file"""
        if not os.path.exists(self.patterns_file):
            logger.warning(f"Patterns file {self.patterns_file} not found")
            return
        
        try:
            with open(self.patterns_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.patterns = []
            for p in data.get('patterns', []):
                try:
                    pattern = DiagnosticPattern(
                        id=p['id'],
                        name=p['name'],
                        regex=p['regex'],
                        diagnosis=p['diagnosis'],
                        solution=p['solution'],
                        severity=p['severity'],
                        component=p['component']
                    )
                    self.patterns.append(pattern)
                except (KeyError, TypeError) as e:
                    logger.error(f"Invalid pattern format in {self.patterns_file}: {e}")
                    continue
            
            logger.info(f"Loaded {len(self.patterns)} diagnostic patterns")
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse {self.patterns_file}: {e}")
        except Exception as e:
            logger.error(f"Error loading patterns: {e}", exc_info=True)
    
    def analyze_line(self, line_num: int, line_text: str):
        """
        Analyze a single log line for issues
        
        Args:
            line_num: Line number in the log (0-indexed)
            line_text: The text content of the line
        """
        for pattern in self.patterns:
            if pattern.matches(line_text):
                issue = Issue(
                    pattern=pattern,
                    line_num=line_num,
                    line_text=line_text.strip()
                )
                self.detected_issues.append(issue)
                logger.debug(f"Detected issue: {pattern.name} at line {line_num}")
                return issue
        return None
    
    def analyze_log(self, log_lines: List[str]):
        """
        Analyze entire log for issues
        
        Args:
            log_lines: List of log lines to analyze
        """
        self.detected_issues = []  # Reset detected issues
        
        for line_num, line_text in enumerate(log_lines):
            self.analyze_line(line_num, line_text)
        
        logger.info(f"Analysis complete: {len(self.detected_issues)} issues detected")
    
    def get_issues_by_severity(self, severity: str) -> List[Issue]:
        """
        Get issues filtered by severity level
        
        Args:
            severity: Severity level (CRITICAL, HIGH, MEDIUM, LOW)
            
        Returns:
            List of issues matching the severity level
        """
        return [issue for issue in self.detected_issues 
                if issue.pattern.severity == severity]
    
    def get_issues_by_component(self, component: str) -> List[Issue]:
        """
        Get issues filtered by component
        
        Args:
            component: Component name (Camera, Display, Battery, etc.)
            
        Returns:
            List of issues for the specified component
        """
        return [issue for issue in self.detected_issues 
                if issue.pattern.component == component]
    
    def get_critical_issues(self) -> List[Issue]:
        """Get all critical issues"""
        return self.get_issues_by_severity('CRITICAL')
    
    def get_issue_summary(self) -> Dict[str, int]:
        """
        Get summary of detected issues
        
        Returns:
            Dictionary with severity levels and counts
        """
        summary = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0,
            'TOTAL': len(self.detected_issues)
        }
        
        for issue in self.detected_issues:
            severity = issue.pattern.severity
            if severity in summary:
                summary[severity] += 1
        
        return summary
    
    def get_component_summary(self) -> Dict[str, int]:
        """
        Get summary of issues by component
        
        Returns:
            Dictionary with component names and issue counts
        """
        summary = {}
        for issue in self.detected_issues:
            component = issue.pattern.component
            summary[component] = summary.get(component, 0) + 1
        
        return summary
    
    def clear_issues(self):
        """Clear all detected issues"""
        self.detected_issues = []
        logger.debug("Cleared all detected issues")
