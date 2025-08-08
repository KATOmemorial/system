import pandas as pd
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
import base64
import io
import logging
from typing import Dict, List, Tuple, Optional, Union
# 移除未使用的syft导入

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('LocalTrainer')

class ModelType:
    LR = 'lr'
    MLP = 'mlp'

class LocalTrainer:
    def __init__(self, model_type: str = ModelType.LR, input_dim: int = 10):
        """初始化本地训练器

        Args:
            model_type: 模型类型，支持'lr'(逻辑回归)和'mlp'(多层感知机)
            input_dim: 输入特征维度
        """
        self.model_type = model_type.lower()
        self.input_dim = input_dim
        self.model = self._create_model()
        self.optimizer = None
        self.criterion = nn.BCELoss()

    def _create_model(self) -> nn.Module:
        """创建模型

        Returns:
            创建的模型
        """
        if self.model_type == ModelType.LR:
            # 逻辑回归模型
            model = nn.Sequential(
                nn.Linear(self.input_dim, 1),
                nn.Sigmoid()
            )
        elif self.model_type == ModelType.MLP:
            # 简单MLP模型(2层)
            model = nn.Sequential(
                nn.Linear(self.input_dim, 32),
                nn.ReLU(),
                nn.Linear(32, 1),
                nn.Sigmoid()
            )
        else:
            raise ValueError(f"不支持的模型类型: {self.model_type}，支持的类型: {ModelType.LR}, {ModelType.MLP}")

        return model

    def load_data(self, file_path: str, feature_cols: List[str], label_col: str) -> Tuple[torch.Tensor, torch.Tensor]:
        """从CSV文件加载数据

        Args:
            file_path: CSV文件路径
            feature_cols: 特征列名列表
            label_col: 标签列名

        Returns:
            特征张量和标签张量
        """
        try:
            # 加载数据
            df = pd.read_csv(file_path)
            logger.info(f"成功加载数据，共{len(df)}行")

            # 提取特征和标签
            X = df[feature_cols].values.astype(np.float32)
            y = df[label_col].values.astype(np.float32).reshape(-1, 1)

            # 转换为PyTorch张量
            X_tensor = torch.tensor(X)
            y_tensor = torch.tensor(y)

            return X_tensor, y_tensor
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}")
            raise

    def set_model_params(self, params: Dict[str, torch.Tensor]) -> None:
        """设置模型参数

        Args:
            params: 模型参数字典
        """
        try:
            utils.set_model_params(self.model, params)
            logger.info("成功设置模型参数")
        except Exception as e:
            logger.error(f"设置模型参数失败: {str(e)}")
            raise

    def get_model_params(self) -> Dict[str, torch.Tensor]:
        """获取模型参数

        Returns:
            模型参数字典
        """
        return utils.get_model_params(self.model)

    def train(self, X: torch.Tensor, y: torch.Tensor, epochs: int = 10, lr: float = 0.01) -> Dict[str, torch.Tensor]:
        """本地训练模型

        Args:
            X: 特征张量
            y: 标签张量
            epochs: 训练轮次
            lr: 学习率

        Returns:
            训练后的模型参数
        """
        # 设置优化器
        self.optimizer = optim.SGD(self.model.parameters(), lr=lr)

        # 训练模型
        self.model.train()
        for epoch in range(epochs):
            self.optimizer.zero_grad()
            outputs = self.model(X)
            loss = self.criterion(outputs, y)
            loss.backward()
            self.optimizer.step()

            if (epoch + 1) % 5 == 0:
                logger.info(f"Epoch [{epoch+1}/{epochs}], Loss: {loss.item():.4f}")

        # 获取更新后的参数
        updated_params = self.get_model_params()
        logger.info("本地训练完成")

        return updated_params

    def encrypt_params(self, params: Dict[str, torch.Tensor]) -> Dict[str, str]:
        """对模型参数进行AES加密

        Args:
            params: 模型参数字典

        Returns:
            加密后的参数字典
        """
        from crypto_utils import encrypt_parameters
        encrypted_params = encrypt_parameters(params)
        logger.info("模型参数已加密")
        return encrypted_params

    def decrypt_params(self, encrypted_params: Dict[str, str]) -> Dict[str, torch.Tensor]:
        """对AES加密的参数进行解密

        Args:
            encrypted_params: 加密后的参数字典

        Returns:
            解密后的模型参数
        """
        from crypto_utils import decrypt_parameters
        params = decrypt_parameters(encrypted_params)
        logger.info("模型参数已解密")
        return params

    def evaluate_model(self, X: torch.Tensor, y: torch.Tensor) -> Dict[str, float]:
        """评估模型性能

        Args:
            X: 特征张量
            y: 标签张量

        Returns:
            包含评估指标的字典
        """
        self.model.eval()
        with torch.no_grad():
            outputs = self.model(X)
            loss = self.criterion(outputs, y).item()
            # 计算准确率
            predicted = (outputs >= 0.5).float()
            accuracy = (predicted == y).sum().item() / y.size(0)

        logger.info(f"模型评估结果 - 损失: {loss:.4f}, 准确率: {accuracy:.4f}")
        return {'loss': loss, 'accuracy': accuracy}

    def run_training(self, file_path: str, feature_cols: List[str], label_col: str, epochs: int = 10,
                    lr: float = 0.01, initial_params: Optional[Dict[str, torch.Tensor]] = None) -> Dict[str, str]:
        """运行完整的本地训练流程

        Args:
            file_path: CSV文件路径
            feature_cols: 特征列名列表
            label_col: 标签列名
            epochs: 训练轮次
            lr: 学习率
            initial_params: 初始模型参数，可选

        Returns:
            加密后的训练参数
        """
        try:
            # 1. 加载数据
            X, y = self.load_data(file_path, feature_cols, label_col)

            # 2. 设置初始参数(如果提供)
            if initial_params is not None:
                self.set_model_params(initial_params)

            # 3. 本地训练
            updated_params = self.train(X, y, epochs, lr)

            # 4. 加密参数
            encrypted_params = self.encrypt_params(updated_params)

            return encrypted_params
        except Exception as e:
            logger.error(f"训练流程失败: {str(e)}")
            raise

# 使用示例
if __name__ == "__main__":
    # 假设本地有一个名为'data.csv'的数据文件
    # 特征列名为['feature1', 'feature2', ..., 'feature10']
    # 标签列名为'label'
    import tempfile
    import os

    # 创建临时数据文件用于测试
    with tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.csv') as f:
        f.write('feature1,feature2,feature3,feature4,feature5,feature6,feature7,feature8,feature9,feature10,label\n')
        for _ in range(100):
            features = np.random.rand(10).tolist()
            label = np.random.randint(0, 2)
            f.write(','.join(map(str, features)) + f',{label}\n')
        temp_file_path = f.name

    try:
        # 初始化训练器
        trainer = LocalTrainer(model_type='lr', input_dim=10)

        # 运行训练
        feature_cols = [f'feature{i+1}' for i in range(10)]
        encrypted_params = trainer.run_training(
            file_path=temp_file_path,
            feature_cols=feature_cols,
            label_col='label',
            epochs=10,
            lr=0.01
        )

        print("训练完成，加密后的参数:")
        for name, param in encrypted_params.items():
            print(f"{name}: {param[:20]}...")
    finally:
        # 删除临时文件
        os.unlink(temp_file_path)