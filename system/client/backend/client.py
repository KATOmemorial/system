import os
import sys
import time
import json
import logging
import requests
import os
# 使用相对导入
from .communication.comm_manager import CommManager
from .training.local_trainer import LocalTrainer, ModelType

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('Client')

class FederatedClient:
    def __init__(self):
        """初始化联邦客户端"""
        self.comm_manager = None
        self.trainer = None
        self.data_file = None
        self.feature_cols = None
        self.label_col = None
        self.model_type = ModelType.LR
        self.input_dim = 10
        self.running = False

    def init_components(self):
        """初始化组件"""
        # 初始化通信管理器
        from config import config_manager
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'storage', 'config.json')
        self.comm_manager = CommManager(config_path)
        # 更新通信管理器的配置
        self.comm_manager.config['client_id'] = config_manager.get('client_id')
        self.comm_manager.config['token'] = config_manager.get('token')
        self.comm_manager.config['server_ip'] = config_manager.get('server_ip')
        self.comm_manager.config['server_port'] = config_manager.get('server_port')

        # 初始化训练器
        self.trainer = LocalTrainer(model_type=self.model_type, input_dim=self.input_dim)

        # 设置WebSocket事件处理
        self._setup_socket_events()

    def _setup_socket_events(self):
        """设置WebSocket事件处理"""
        # 注册round_start事件处理函数
        @self.comm_manager.sio.on('round_start')
        def on_round_start(data):
            logger.info(f"收到新一轮训练开始通知: {data}")
            self.start_local_training(data)

        # 注册model_updated事件处理函数
        @self.comm_manager.sio.on('model_updated')
        def on_model_updated(data):
            logger.info(f"收到模型更新通知: {data}")
            self.handle_model_updated(data)

    def get_user_input(self):
        """获取用户输入"""
        print("\n===== 联邦学习客户端配置 =====")

        # 获取服务器IP和端口
        default_ip = self.comm_manager.config.get('server_ip', '127.0.0.1')
        default_port = self.comm_manager.config.get('server_port', 5000)

        server_ip = input(f"请输入服务器IP (默认: {default_ip}): ") or default_ip
        server_port = input(f"请输入服务器端口 (默认: {default_port}): ") or default_port

        # 转换端口为整数
        try:
            server_port = int(server_port)
        except ValueError:
            logger.error("端口必须是整数，使用默认值")
            server_port = default_port

        # 获取设备名称
        device_name = input("请输入设备名称: ") or f"client_{int(time.time())}"

        # 获取数据文件路径
        self.data_file = input("请输入本地数据文件路径 (CSV格式): ")
        while not self.data_file or not os.path.exists(self.data_file):
            print("文件不存在，请重新输入")
            self.data_file = input("请输入本地数据文件路径 (CSV格式): ")

        # 获取特征列和标签列
        feature_cols_input = input("请输入特征列名称(逗号分隔): ")
        while not feature_cols_input:
            print("特征列不能为空，请重新输入")
            feature_cols_input = input("请输入特征列名称(逗号分隔): ")
        self.feature_cols = [col.strip() for col in feature_cols_input.split(',')]

        self.label_col = input("请输入标签列名称: ")
        while not self.label_col:
            print("标签列不能为空，请重新输入")
            self.label_col = input("请输入标签列名称: ")

        # 获取模型类型
        model_type_input = input(f"请选择模型类型 (1: 逻辑回归, 2: 简单MLP) (默认: 1): ") or '1'
        if model_type_input == '2':
            self.model_type = ModelType.MLP

        # 更新输入维度
        self.input_dim = len(self.feature_cols)

        return server_ip, server_port, device_name

    def connect_to_server(self, server_ip: str, server_port: int, device_name: str):
        """连接到服务器并注册"""
        # 设置服务器地址
        if not self.comm_manager.set_server_address(server_ip, server_port):
            logger.error("设置服务器地址失败")
            return False
        # 更新配置管理器中的服务器地址
        from config import config_manager
        config_manager.set('server_ip', server_ip)
        config_manager.set('server_port', server_port)

        # 注册客户端
        # 假设数据大小为1000，可以根据实际情况修改
        if not self.comm_manager.register(device_name, 1000):
            logger.error("注册失败")
            return False
        # 更新配置管理器中的设备名称
        from config import config_manager
        config_manager.set('name', device_name)

        # 连接WebSocket
        if not self.comm_manager.connect_websocket():
            logger.error("WebSocket连接失败")
            return False

        # 启动心跳
        self.comm_manager.start_heartbeat()

        logger.info("成功连接到服务器并完成注册")
        print("\n===== 客户端状态 =====")
        print(f"服务器地址: {server_ip}:{server_port}")
        from config import config_manager
        print(f"客户端ID: {config_manager.get('client_id')}")
        print(f"连接状态: 已连接")
        print("======================")


        return True

    def start_local_training(self, data: dict):
        """开始本地训练

        Args:
            data: 包含训练配置的数据
        """
        print("\n===== 开始本地训练 =====")
        logger.info(f"开始本地训练，配置: {data}")

        try:
            # 获取初始模型参数
            initial_params = data.get('initial_params')
            if initial_params:
                # 解密参数
                initial_params = self.trainer.decrypt_params(initial_params)

            # 获取训练配置
            epochs = data.get('epochs', 10)
            lr = data.get('lr', 0.01)

            # 运行训练
            encrypted_params = self.trainer.run_training(
                file_path=self.data_file,
                feature_cols=self.feature_cols,
                label_col=self.label_col,
                epochs=epochs,
                lr=lr,
                initial_params=initial_params
            )

            # 上传参数
            self.upload_parameters(encrypted_params)

        except Exception as e:
            logger.error(f"本地训练失败: {str(e)}")
            print(f"训练失败: {str(e)}")

    def handle_model_updated(self, data: dict):
        """处理模型更新事件

        Args:
            data: 包含模型更新信息的数据
        """
        print("\n===== 模型更新 =====")
        try:
            task_id = data.get('task_id')
            round_num = data.get('round_num')
            model_params = data.get('model_params')

            if not all([task_id, round_num, model_params]):
                logger.error("模型更新数据不完整")
                print("模型更新失败: 数据不完整")
                return

            logger.info(f"应用模型更新: 任务 {task_id}, 轮次 {round_num}")

            # 解密模型参数
            decrypted_params = self.trainer.decrypt_params(model_params)

            # 更新训练器的模型参数
            self.trainer.set_model_params(decrypted_params)
            logger.info("模型参数更新成功")
            print("模型参数更新成功")

            # 评估更新后的模型
            self.evaluate_updated_model()

        except Exception as e:
            logger.error(f"模型更新失败: {str(e)}")
            print(f"模型更新失败: {str(e)}")

    def evaluate_updated_model(self):
        """评估更新后的模型性能"""
        print("\n===== 评估更新后的模型 =====")
        if not hasattr(self, 'data_file') or not self.data_file:
            logger.error("没有数据文件路径，无法评估模型")
            print("评估失败: 没有数据文件路径")
            return

        if not hasattr(self, 'feature_cols') or not self.feature_cols:
            logger.error("没有特征列信息，无法评估模型")
            print("评估失败: 没有特征列信息")
            return

        if not hasattr(self, 'label_col') or not self.label_col:
            logger.error("没有标签列信息，无法评估模型")
            print("评估失败: 没有标签列信息")
            return

        try:
            # 加载数据
            X, y = self.trainer.load_data(self.data_file, self.feature_cols, self.label_col)

            # 评估模型
            eval_results = self.trainer.evaluate_model(X, y)
            print(f"模型评估结果: 损失 = {eval_results['loss']:.4f}, 准确率 = {eval_results['accuracy']:.4f}")

        except Exception as e:
            logger.error(f"评估模型失败: {str(e)}")
            print(f"评估失败: {str(e)}")

    def upload_parameters(self, encrypted_params: dict):
        """上传训练参数到服务器

        Args:
            encrypted_params: 加密后的参数
        """
        print("\n===== 上传训练参数 =====")
        logger.info("开始上传训练参数")

        if not self.comm_manager.config['client_id'] or not self.comm_manager.config['token']:
            logger.error("未注册或注册信息缺失")
            print("上传失败: 未注册或注册信息缺失")
            return

        url = f"{self.comm_manager.server_url}/api/aggregate/upload"
        headers = {
            'client-id': self.comm_manager.config['client_id'],
            'token': self.comm_manager.config['token'],
            'Content-Type': 'application/json'
        }

        payload = {
            'params': encrypted_params
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            if response.status_code == 200:
                logger.info("参数上传成功")
                print("参数上传成功")
            else:
                logger.error(f"参数上传失败, 状态码: {response.status_code}, 响应: {response.text}")
                print(f"参数上传失败: {response.text}")
        except requests.exceptions.RequestException as e:
            logger.error(f"参数上传请求异常: {str(e)}")
            print(f"参数上传失败: {str(e)}")

    def start(self):
        """启动客户端"""
        self.init_components()

        # 获取用户输入
        server_ip, server_port, device_name = self.get_user_input()

        # 连接服务器
        if not self.connect_to_server(server_ip, server_port, device_name):
            logger.error("连接服务器失败，程序退出")
            return

        self.running = True
        print("客户端已启动，等待服务器指令...")
        print("按Ctrl+C退出...")

        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
            print("程序已退出")

    def stop(self):
        """停止客户端"""
        self.running = False
        if self.comm_manager:
            self.comm_manager.disconnect()
        logger.info("客户端已停止")

if __name__ == "__main__":
    client = FederatedClient()
    client.start()