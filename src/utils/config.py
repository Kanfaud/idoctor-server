"""
Secure Configuration Management for iDoctor Pro 2.0
===================================================
Handles secure storage of API keys using system keyring
and manages application configuration.
"""

import keyring
import json
import logging
from pathlib import Path
from typing import Tuple, Optional

logger = logging.getLogger(__name__)

class SecureConfig:
    """Manages secure storage of sensitive configuration data"""
    
    SERVICE_NAME = "iDoctor_Pro_2.0"
    API_KEY_USERNAME = "gemini_api_key"
    CONFIG_FILE = "config.json"
    
    @staticmethod
    def save_api_key(api_key: str) -> bool:
        """
        Save API key securely to system keyring
        
        Args:
            api_key: The Google Gemini API key to store
            
        Returns:
            True if successful, False otherwise
        """
        try:
            keyring.set_password(
                SecureConfig.SERVICE_NAME,
                SecureConfig.API_KEY_USERNAME,
                api_key
            )
            logger.info("API key saved securely to system keyring")
            return True
        except Exception as e:
            logger.error(f"Failed to save API key to keyring: {e}")
            return False
    
    @staticmethod
    def get_api_key() -> Optional[str]:
        """
        Retrieve API key from system keyring
        
        Returns:
            API key string if found, None otherwise
        """
        try:
            api_key = keyring.get_password(
                SecureConfig.SERVICE_NAME,
                SecureConfig.API_KEY_USERNAME
            )
            if api_key:
                logger.debug("API key retrieved from keyring")
            else:
                logger.warning("No API key found in keyring")
            return api_key
        except Exception as e:
            logger.error(f"Failed to retrieve API key from keyring: {e}")
            return None
    
    @staticmethod
    def delete_api_key() -> bool:
        """
        Delete API key from system keyring
        
        Returns:
            True if successful, False otherwise
        """
        try:
            keyring.delete_password(
                SecureConfig.SERVICE_NAME,
                SecureConfig.API_KEY_USERNAME
            )
            logger.info("API key deleted from keyring")
            return True
        except Exception as e:
            logger.error(f"Failed to delete API key from keyring: {e}")
            return False
    
    @staticmethod
    def save_config(baud: int = 115200) -> bool:
        """
        Save non-sensitive configuration to JSON file
        
        Args:
            baud: Serial port baud rate
            
        Returns:
            True if successful, False otherwise
        """
        try:
            config = {"baud": baud}
            config_path = Path(SecureConfig.CONFIG_FILE)
            config_path.write_text(json.dumps(config, indent=2))
            logger.info(f"Configuration saved: baud={baud}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    @staticmethod
    def load_config() -> Tuple[str, int]:
        """
        Load configuration from keyring and JSON file
        
        Returns:
            Tuple of (api_key, baud_rate)
        """
        # Get API key from secure storage
        api_key = SecureConfig.get_api_key() or ""
        
        # Get baud rate from config file
        baud = 115200  # Default
        try:
            config_path = Path(SecureConfig.CONFIG_FILE)
            if config_path.exists():
                config = json.loads(config_path.read_text())
                baud = config.get("baud", 115200)
                logger.info(f"Configuration loaded: baud={baud}")
            else:
                logger.warning(f"{SecureConfig.CONFIG_FILE} not found, using defaults")
                # Create default config
                SecureConfig.save_config(baud)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {SecureConfig.CONFIG_FILE}: {e}")
            logger.info("Using default configuration")
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
        
        return api_key, baud
    
    @staticmethod
    def migrate_from_old_config() -> bool:
        """
        Migrate API key from old plain-text config.json to secure keyring
        
        Returns:
            True if migration successful or not needed, False on error
        """
        try:
            config_path = Path(SecureConfig.CONFIG_FILE)
            if not config_path.exists():
                logger.info("No old config to migrate")
                return True
            
            # Read old config
            old_config = json.loads(config_path.read_text())
            
            # Check if API key exists in old config
            if "api_key" in old_config:
                api_key = old_config["api_key"]
                
                # Don't migrate empty or placeholder keys
                if api_key and api_key != "YOUR_GEMINI_API_KEY":
                    # Save to keyring
                    if SecureConfig.save_api_key(api_key):
                        logger.info("API key migrated to secure storage")
                        
                        # Remove API key from file, keep other settings
                        del old_config["api_key"]
                        config_path.write_text(json.dumps(old_config, indent=2))
                        logger.info("API key removed from config.json")
                        return True
            else:
                logger.info("No API key found in old config")
                return True
                
        except Exception as e:
            logger.error(f"Failed to migrate configuration: {e}")
            return False
        
        return True


# For backward compatibility and easy imports
def load_config() -> Tuple[str, int]:
    """Convenience function for loading configuration"""
    return SecureConfig.load_config()


def save_config(api_key: str, baud: int):
    """Convenience function for saving configuration"""
    SecureConfig.save_api_key(api_key)
    SecureConfig.save_config(baud)
