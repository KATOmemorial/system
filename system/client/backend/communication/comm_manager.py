import json
import time
import threading
import logging
from typing import Dict, Optional, Callable
import requests
import socketio

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('CommManager')

# 导入配置管理模块
from ..config import config_manager

class CommManager:
    def __init__(self, config_path: str):
        """初始化通信管理器

        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        # 从配置管理器加载配置
        self.config = {
            'server_ip': config_manager.get('server_ip'),
            'server_port': config_manager.get('server_port'),
            'client_id': config_manager.get('client_id'),
            'token': config_manager.get('token')
        }
        self.server_url = config_manager.get_server_url()
        self.sio = socketio.Client()
        self.heartbeat_thread = None
        self.heartbeat_running = False
        self.retry_interval = 5  # 重试间隔(秒)
        self.max_retries = 3  # 最大重试次数

        # 注册事件处理器
        self._register_socket_events()

    def _load_config(self) -> Dict:
        """加载配置文件（已被config_manager替代）"""
        logger.warning("_load_config方法已被弃用，请使用config_manager")
        return {
            'server_ip': config_manager.get('server_ip'),
            'server_port': config_manager.get('server_port'),
            'client_id': config_manager.get('client_id'),
            'token': config_manager.get('token')
        }

    def _save_config(self) -> bool:
        """保存配置到文件"""
        try:
            # 同步配置到配置管理器
            config_manager.set('server_ip', self.config.get('server_ip'))
            config_manager.set('server_port', self.config.get('server_port'))
            config_manager.set('client_id', self.config.get('client_id'))
            config_manager.set('token', self.config.get('token'))
            # 同时保存到本地文件
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.info("配置已保存")
            return True
        except Exception as e:
            logger.error(f"保存配置失败: {str(e)}")
            return False

    def set_server_address(self, ip: str, port: int) -> bool:
        """设置服务器地址并保存

        Args:
            ip: 服务器IP
            port: 服务器端口

        Returns:
            是否设置成功
        """
        self.config['server_ip'] = ip
        self.config['server_port'] = port
        self.server_url = f"http://{ip}:{port}"
        # 更新配置管理器
        config_manager.set('server_ip', ip)
        config_manager.set('server_port', port)
        return self._save_config()

    def register(self, device_name: str, data_size: int) -> bool:
        """向服务器注册客户端

        Args:
            device_name: 设备名称
            data_size: 数据大小

        Returns:
            是否注册成功
        """
        if not self.server_url:
            logger.error("服务器地址未设置")
            return False

        url = f"{self.server_url}/api/client/register"
        payload = {
            "device_name": device_name,
            "data_size": data_size,
            "client_id": self.config.get('client_id')
        }

        retries = 0
        while retries < self.max_retries:
            try:
                response = requests.post(url, json=payload, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    self.config['client_id'] = data.get('client_id')
            self.config['token'] = data.get('token')
            # 更新配置管理器
            config_manager.set('client_id', data.get('client_id'))
            config_manager.set('token', data.get('token'))
            self._save_config()
                    logger.info(f"注册成功, client_id: {self.config['client_id']}")
                    return True
                else:
                    logger.error(f"注册失败, 状态码: {response.status_code}, 响应: {response.text}")
                    retries += 1
                    time.sleep(self.retry_interval)
            except requests.exceptions.RequestException as e:
                logger.error(f"注册请求异常: {str(e)}")
                retries += 1
                time.sleep(self.retry_interval)

        logger.error("注册失败, 达到最大重试次数")
        return False

    def _register_socket_events(self) -> None:
        """注册WebSocket事件处理器"""
        @self.sio.on('connect')
        def on_connect():
            logger.info("WebSocket连接成功")

        @self.sio.on('disconnect')
        def on_disconnect():
            logger.info("WebSocket断开连接")
            # 尝试重连
            self._reconnect_websocket()

        @self.sio.on('new_task')
        def on_new_task(data):
            logger.info(f"收到新任务: {data}")
            # 此处可添加任务处理逻辑

        @self.sio.on('round_start')
        def on_round_start(data):
            logger.info(f"新一轮开始: {data}")
            # 此处可添加轮次开始处理逻辑

    def connect_websocket(self) -> bool:
        """连接WebSocket服务器

        Returns:
            是否连接成功
        """
        if not self.config['client_id'] or not self.config['token']:
            logger.error("未注册或注册信息缺失")
            return False

        ws_url = f"ws://{self.config['server_ip']}:{self.config['server_port']}/socket.io"
        try:
            # 传递客户端ID和token进行身份验证
            self.sio.connect(ws_url, headers={
                'client-id': self.config['client_id'],
                'token': self.config['token']
            })
            return True
        except Exception as e:
            logger.error(f"WebSocket连接失败: {str(e)}")
            return False

    def _reconnect_websocket(self) -> None:
        """尝试重新连接WebSocket"""
        retries = 0
        while retries < self.max_retries and not self.sio.connected:
            logger.info(f"尝试重新连接WebSocket (第{retries+1}次)")
            try:
                self.connect_websocket()
                if self.sio.connected:
                    break
            except Exception as e:
                logger.error(f"重连失败: {str(e)}")
            retries += 1
            time.sleep(self.retry_interval)

    def start_heartbeat(self) -> None:
        """启动心跳发送线程"""
        if self.heartbeat_running:
            logger.warning("心跳线程已在运行")
            return

        self.heartbeat_running = True
        self.heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self.heartbeat_thread.start()
        logger.info("心跳线程已启动")

    def stop_heartbeat(self) -> None:
        """停止心跳发送线程"""
        self.heartbeat_running = False
        if self.heartbeat_thread and self.heartbeat_thread.is_alive():
            self.heartbeat_thread.join(timeout=5)
        logger.info("心跳线程已停止")

    def _heartbeat_loop(self) -> None:
        """心跳循环"""
        while self.heartbeat_running:
            self._send_heartbeat()
            # 等待30秒
            for _ in range(30):
                if not self.heartbeat_running:
                    break
                time.sleep(1)

    def _send_heartbeat(self) -> bool:
        """发送心跳

        Returns:
            是否发送成功
        """
        if not self.config['client_id'] or not self.config['token']:
            logger.error("未注册或注册信息缺失")
            return False

        url = f"{self.server_url}/api/client/heartbeat"
        headers = {
            'client-id': self.config['client_id'],
            'token': self.config['token']
        }

        try:
            response = requests.post(url, headers=headers, timeout=10)
            if response.status_code == 200:
                logger.debug("心跳发送成功")
                return True
            else:
                logger.error(f"心跳发送失败, 状态码: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"心跳请求异常: {str(e)}")
            return False

    def disconnect(self) -> None:
        """断开连接"""
        self.stop_heartbeat()
        if self.sio.connected:
            self.sio.disconnect()
        logger.info("已断开所有连接")

# 使用示例
if __name__ == "__main__":
    config_path = "../storage/config.json"
    comm_manager = CommManager(config_path)

    # 设置服务器地址
    comm_manager.set_server_address("127.0.0.1", 5000)

    # 注册
    if comm_manager.register("client_device", 1000):
        # 连接WebSocket
        if comm_manager.connect_websocket():
            # 启动心跳
            comm_manager.start_heartbeat()

            try:
                # 保持运行
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                comm_manager.disconnect()
                print("程序已退出")