import json
import os
from datetime import datetime


class ConfigManager:
    DEFAULT_CONFIG = {
        "input_serial": {
            "port": "COM4",
            "baudrate": 9600,
            "bytesize": 8,
            "parity": "N",
            "stopbits": 1,
            "receive_mode": "delimiter",
            "delimiter": "\\r\\n",
            "fixed_length": 20
        },
        "output_serial": {
            "port": "COM5",
            "baudrate": 9600,
            "bytesize": 8,
            "parity": "N",
            "stopbits": 1,
            "slave_address": 1
        },
        "update_interval": 1000,
        "test_string": "E280110570000214EAB502A5",
        "reconnect": {
            "enabled": True,
            "interval": 3.0,
            "max_attempts": 10
        },
        "rate_limit": {
            "enabled": True,
            "min_interval": 0.05
        },
        "preset_strings": [
            "E280110570000214EAB502A5",
            "E280110570000224EAB502A5",
            "E280110570000234EAB502A5",
            "E280110570000244EAB502A5",
            "E280110570000254EAB502A5",
            "E280110570000264EAB502A5",
            "E280110570000274EAB502A5",
            "E280110570000284EAB502A5"
        ],
        "logging": {
            "level": "INFO",
            "file_enabled": True,
            "console_enabled": True
        }
    }

    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                return self._merge_with_defaults(loaded_config)
            except Exception as e:
                print(f"配置文件加载失败: {e}，使用默认配置")
                return self.DEFAULT_CONFIG.copy()
        else:
            return self.DEFAULT_CONFIG.copy()

    def _merge_with_defaults(self, loaded_config):
        merged = self.DEFAULT_CONFIG.copy()
        for key, value in loaded_config.items():
            if isinstance(value, dict) and key in merged and isinstance(merged[key], dict):
                merged[key].update(value)
            else:
                merged[key] = value
        return merged

    def get_config(self):
        return self.config.copy()

    def save_config(self, config=None):
        if config is None:
            config = self.config
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"配置文件保存失败: {e}")
            return False

    def update_config(self, key_path, value):
        keys = key_path.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def backup_config(self):
        backup_file = f"config_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return backup_file
        except Exception as e:
            print(f"配置文件备份失败: {e}")
            return None

    def get_default_config(self):
        return self.DEFAULT_CONFIG.copy()


config_manager = ConfigManager()
