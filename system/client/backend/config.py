import os
import json
import uuid

class ConfigManager:
    """配置管理类，统一管理客户端配置"""
    _instance = None
    _config_path = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            # 设置默认配置路径
            cls._config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'storage', 'config.json')
            # 加载配置
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self._config_path):
                with open(self._config_path, 'r') as f:
                    self._config = json.load(f)
            else:
                # 如果配置文件不存在，创建默认配置
                self._config = {
                    'client_id': str(uuid.uuid4())[:8],
                    'name': f'Client-{uuid.uuid4()[:4]}',
                    'server_ip': '127.0.0.1',
                    'server_port': 5000,
                    'local_port': 5001,
                    'token': None
                }
                # 确保目录存在
                os.makedirs(os.path.dirname(self._config_path), exist_ok=True)
                # 保存默认配置
                self._save_config()
        except Exception as e:
            print(f"加载配置失败: {e}")
            # 使用默认配置
            self._config = {
                'client_id': str(uuid.uuid4())[:8],
                'name': f'Client-{uuid.uuid4()[:4]}',
                'server_ip': '127.0.0.1',
                'server_port': 5000,
                'local_port': 5001,
                'token': None
            }

    def _save_config(self):
        """保存配置到文件"""
        try:
            with open(self._config_path, 'w') as f:
                json.dump(self._config, f, indent=2)
            print(f"配置已保存到 {self._config_path}")
        except Exception as e:
            print(f"保存配置失败: {e}")

    def get(self, key, default=None):
        """获取配置项"""
        return self._config.get(key, default)

    def set(self, key, value):
        """设置配置项"""
        self._config[key] = value
        self._save_config()

    def get_server_url(self):
        """获取服务器URL"""
        return f"http://{self._config.get('server_ip')}:{self._config.get('server_port')}"

# 创建单例实例
config_manager = ConfigManager()