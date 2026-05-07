import json
import hashlib
import os
from datetime import datetime, timedelta

class AuthManager:
    """授权管理模块"""
    
    def __init__(self):
        self.config_file = 'auth.json'
        self.auth_data = self._load_auth_config()
        self.is_logged_in = False
        self.session_start_time = None
        self.trial_duration = timedelta(hours=2)
        self.trial_mode = False
        
    def _load_auth_config(self):
        """加载授权配置"""
        default_config = {
            'username': 'admin',
            'password_hash': 'e807f1fcf82d132f9bb018ca6738a19f',  # md5('1234567890')
            'registered': False,
            'license_key': '',
            'expire_date': ''
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    return {**default_config, **loaded}
            except:
                return default_config
        return default_config
    
    def _save_auth_config(self):
        """保存授权配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.auth_data, f, indent=2)
            return True
        except:
            return False
    
    def _hash_password(self, password):
        """MD5加密密码"""
        return hashlib.md5(password.encode()).hexdigest()
    
    def login(self, username, password):
        """登录验证"""
        if username == self.auth_data['username'] and \
           self._hash_password(password) == self.auth_data['password_hash']:
            self.is_logged_in = True
            self.session_start_time = datetime.now()
            self.trial_mode = False
            return True
        return False
    
    def start_trial(self):
        """开始试用模式"""
        self.is_logged_in = True
        self.session_start_time = datetime.now()
        self.trial_mode = True
        return True
    
    def check_session_valid(self):
        """检查会话是否有效"""
        if not self.is_logged_in or not self.session_start_time:
            return False
        
        if self.trial_mode:
            elapsed = datetime.now() - self.session_start_time
            return elapsed < self.trial_duration
        return True
    
    def get_remaining_time(self):
        """获取剩余可用时间（仅试用模式）"""
        if not self.trial_mode or not self.session_start_time:
            return None
        
        elapsed = datetime.now() - self.session_start_time
        remaining = self.trial_duration - elapsed
        if remaining.total_seconds() <= 0:
            return timedelta(0)
        return remaining
    
    def logout(self):
        """登出"""
        self.is_logged_in = False
        self.session_start_time = None
        self.trial_mode = False
    
    def set_password(self, old_password, new_password):
        """修改密码"""
        if self._hash_password(old_password) == self.auth_data['password_hash']:
            self.auth_data['password_hash'] = self._hash_password(new_password)
            return self._save_auth_config()
        return False
    
    def set_username(self, username):
        """修改用户名"""
        self.auth_data['username'] = username
        return self._save_auth_config()
    
    def get_username(self):
        """获取当前用户名"""
        return self.auth_data.get('username', 'admin')
    
    def register(self, license_key):
        """注册授权"""
        self.auth_data['registered'] = True
        self.auth_data['license_key'] = license_key
        self.auth_data['expire_date'] = str(datetime.now() + timedelta(days=365))
        return self._save_auth_config()
    
    def is_registered(self):
        """检查是否已注册"""
        return self.auth_data.get('registered', False)