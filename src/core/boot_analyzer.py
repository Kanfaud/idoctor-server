"""
Boot Stage Analyzer
===================
Analyzes boot logs and identifies boot stages for iOS and Android devices
"""

import json
import os
import logging

logger = logging.getLogger(__name__)


class BootStageAnalyzer:
    """Analyzes boot logs and identifies boot stages for iOS and Android"""
    
    def __init__(self, db_file="boot_stages_db.json"):
        """Initialize the analyzer and load boot stages database"""
        self.stages_db = None
        self.detected_platform = "unknown"
        self.detected_stages = []
        self.load_boot_stages(db_file)
    
    def load_boot_stages(self, db_file="boot_stages_db.json"):
        """Load boot stages database from JSON file"""
        
        # Default minimal database if file doesn't exist
        default_db = {
            "boot_stages": {
                "android": {"stages": []},
                "ios": {"stages": []}
            }
        }
        
        if os.path.exists(db_file):
            try:
                with open(db_file, 'r', encoding='utf-8') as f:
                    self.stages_db = json.load(f)
                logger.info(f"Loaded boot stages database from {db_file}")
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse {db_file}: {e}")
                self.stages_db = default_db
            except Exception as e:
                logger.error(f"Error loading boot stages: {e}")
                self.stages_db = default_db
        else:
            logger.warning(f"{db_file} not found, creating default")
            self.stages_db = default_db
            # Save default
            try:
                with open(db_file, 'w', encoding='utf-8') as f:
                    json.dump(default_db, f, indent=2)
            except Exception as e:
                logger.error(f"Failed to save default boot stages: {e}")
    
    def detect_platform(self, log_text: str) -> str:
        """
        Detect if log is from iOS or Android device
        
        Args:
            log_text: Log content to analyze
            
        Returns:
            "ios", "android", or "unknown"
        """
        log_upper = log_text.upper()
        
        # iOS indicators
        ios_keywords = ['IBOOT', 'SECUREROM', 'XNU', 'DARWIN', 'SPRINGBOARD', 'LAUNCHD', 'APFS']
        # Android indicators
        android_keywords = ['ANDROID', 'ZYGOTE', 'DALVIK', 'ART', 'SELINUX', 'INIT.RC', 'SURFACEFLINGER']
        
        ios_score = sum(1 for k in ios_keywords if k in log_upper)
        android_score = sum(1 for k in android_keywords if k in log_upper)
        
        if ios_score > android_score:
            platform = "ios"
        elif android_score > ios_score:
            platform = "android"
        else:
            platform = "unknown"
            
        logger.debug(f"Platform detection: {platform} (iOS score: {ios_score}, Android score: {android_score})")
        return platform
    
    def analyze_log(self, log_lines: list) -> list:
        """
        Analyze entire log and detect boot stages
        
        Args:
            log_lines: List of log lines to analyze
            
        Returns:
            List of detected boot stages with metadata
        """
        log_text = "\n".join(log_lines)
        self.detected_platform = self.detect_platform(log_text)
        self.detected_stages = []
        
        if self.detected_platform == "unknown":
            logger.warning("Platform unknown, cannot detect boot stages")
            return []
        
        stages = self.stages_db["boot_stages"][self.detected_platform]["stages"]
        logger.info(f"Analyzing {len(log_lines)} lines for {self.detected_platform} boot stages")
        
        for line_num, line in enumerate(log_lines):
            line_upper = line.upper()
            
            for stage in stages:
                # Check if any keyword matches
                for keyword in stage["keywords"]:
                    if keyword.upper() in line_upper:
                        self.detected_stages.append({
                            "line_num": line_num,
                            "line": line,
                            "stage": stage,
                            "keyword_matched": keyword
                        })
                        logger.debug(f"Detected stage '{stage['name']}' at line {line_num}")
                        break  # Only match once per line
        
        logger.info(f"Detected {len(self.detected_stages)} boot stages")
        return self.detected_stages
    
    def get_stage_description(self, line: str) -> dict:
        """
        Get description for a specific line if it matches a boot stage
        
        Args:
            line: Log line to check
            
        Returns:
            Dictionary with stage info or None if no match
        """
        if not self.detected_platform or self.detected_platform == "unknown":
            return None
        
        line_upper = line.upper()
        stages = self.stages_db["boot_stages"][self.detected_platform]["stages"]
        
        for stage in stages:
            for keyword in stage["keywords"]:
                if keyword.upper() in line_upper:
                    return {
                        "name": stage["name"],
                        "description": stage["description"],
                        "duration": stage.get("typical_duration_ms", "N/A"),
                        "color": stage.get("color", "#3498db"),
                        "what_happens": stage.get("what_happens", []),
                        "failures": stage.get("common_failures", [])
                    }
        return None
