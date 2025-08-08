import tensorflow as tf
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from training.local_trainer import ModelType

# 创建或加载模型
def load_model(model_type=ModelType.LR, input_dim=784):
    # 这里创建一个简单的示例模型
    # 实际应用中，可能需要加载预训练模型或更复杂的模型结构
    if model_type == ModelType.LR:
        # 逻辑回归模型
        model = nn.Sequential(
            nn.Linear(input_dim, 10),
            nn.Softmax(dim=1)
        )
    elif model_type == ModelType.MLP:
        # 简单MLP模型
        model = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 10),
            nn.Softmax(dim=1)
        )
    else:
        raise ValueError(f"不支持的模型类型: {model_type}")

    return model

# 训练模型
def train_model(model, x_train, y_train, epochs=5, batch_size=32, lr=0.01):
    # 这里使用传入的数据进行训练
    # 实际应用中，应该使用本地的真实数据
    # 注意：在联邦学习中，数据永远不出本地

    # 转换为PyTorch张量
    x_train = torch.tensor(x_train, dtype=torch.float32)
    y_train = torch.tensor(y_train, dtype=torch.long)

    # 创建数据加载器
    dataset = torch.utils.data.TensorDataset(x_train, y_train)
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=True)

    # 设置优化器和损失函数
    optimizer = optim.Adam(model.parameters(), lr=lr)
    criterion = nn.CrossEntropyLoss()

    print('Training model with local data...')
    model.train()
    for epoch in range(epochs):
        running_loss = 0.0
        for i, (inputs, labels) in enumerate(dataloader):
            optimizer.zero_grad()

            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            if i % 100 == 99:
                print(f'[{epoch + 1}, {i + 1}] loss: {running_loss / 100:.3f}')
                running_loss = 0.0

    print('Finished training')
    return model

# 评估模型
def evaluate_model(model, x_test, y_test, batch_size=32):
    # 转换为PyTorch张量
    x_test = torch.tensor(x_test, dtype=torch.float32)
    y_test = torch.tensor(y_test, dtype=torch.long)

    # 创建数据加载器
    dataset = torch.utils.data.TensorDataset(x_test, y_test)
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=False)

    model.eval()
    test_loss = 0
    correct = 0
    with torch.no_grad():
        for inputs, labels in dataloader:
            outputs = model(inputs)
            test_loss += nn.CrossEntropyLoss()(outputs, labels).item()
            pred = outputs.argmax(dim=1, keepdim=True)
            correct += pred.eq(labels.view_as(pred)).sum().item()

    test_loss /= len(dataloader.dataset)
    accuracy = correct / len(dataloader.dataset)

    print(f'Model accuracy: {accuracy:.4f}')
    return {'loss': test_loss, 'accuracy': accuracy}

# 获取模型参数
def get_model_parameters(model):
    # 获取模型权重
    params = {name: param.data.tolist() for name, param in model.named_parameters()}

    return params

# 设置模型参数
def set_model_parameters(model, params):
    # 从参数中加载权重
    for name, param in model.named_parameters():
        if name in params:
            param.data = torch.tensor(params[name])
    return model