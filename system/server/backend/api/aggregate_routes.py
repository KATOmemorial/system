from flask import request, jsonify
from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from datetime import datetime
import json
import numpy as np
from ..db.models import Client, Task, TaskParticipant, Aggregation, get_db

# 创建聚合服务蓝图
aggregate_bp = Blueprint('aggregate', __name__)

# 参数验证装饰器
def validate_params(required_params):
    def decorator(f):
        def wrapper(*args, **kwargs):
            data = request.json if request.method == 'POST' else request.args
            for param in required_params:
                if param not in data:
                    return jsonify({'error': f'Missing parameter: {param}'}), 400
            return f(*args, **kwargs)
        return wrapper
    return decorator

# 验证token装饰器
def validate_token(f):
    def wrapper(*args, **kwargs):
        data = request.json if request.method == 'POST' else request.args
        token = data.get('token')
        client_id = data.get('client_id')
        if not token or not client_id:
            return jsonify({'error': 'Missing token or client_id'}), 400

        db: Session = next(get_db())
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client or client.token != token:
            return jsonify({'error': 'Invalid token or client_id'}), 401

        # 验证客户端是否在线
        if client.status != 'online':
            return jsonify({'error': 'Client is not online'}), 403

        return f(*args, **kwargs)
    return wrapper

@aggregate_bp.route('/upload', methods=['POST'])
@validate_params(['client_id', 'task_id', 'round_num', 'parameters', 'token'])
@validate_token
def upload_parameters():
    data = request.json
    db: Session = next(get_db())

    # 验证客户端是否参与该任务
    client_id = data['client_id']
    task_id = data['task_id']
    round_num = data['round_num']
    parameters = data['parameters']

    # 检查任务是否存在
    task = db.query(Task).filter(Task.task_id == task_id).first()
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    # 检查客户端是否参与该任务
    participant = db.query(TaskParticipant).filter(
        TaskParticipant.task_id == task_id,
        TaskParticipant.client_id == client_id
    ).first()
    if not participant:
        return jsonify({'error': 'Client not participating in this task'}), 403

    # 保存模型参数到聚合表（替换或新增）
    existing_aggregation = db.query(Aggregation).filter(
        Aggregation.task_id == task_id,
        Aggregation.round_num == round_num
    ).first()

    # 将参数转换为二进制存储
    params_bytes = json.dumps(parameters).encode('utf-8')

    if existing_aggregation:
        # 更新现有记录
        existing_aggregation.client_id = client_id
        existing_aggregation.global_model = params_bytes
        existing_aggregation.complete_time = datetime.utcnow()
    else:
        # 创建新记录
        new_aggregation = Aggregation(
            task_id=task_id,
            round_num=round_num,
            client_id=client_id,
            global_model=params_bytes,
            complete_time=datetime.utcnow()
        )
        db.add(new_aggregation)

    db.commit()

    return jsonify({'message': 'Parameters uploaded successfully'}), 201


@aggregate_bp.route('/run', methods=['GET'])
@validate_params(['task_id', 'round_num'])
def run_aggregation():
    data = request.args
    db: Session = next(get_db())

    task_id = data['task_id']
    round_num = data['round_num']

    # 检查任务是否存在
    task = db.query(Task).filter(Task.task_id == task_id).first()
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    # 获取参与该任务的所有客户端
    participants = db.query(TaskParticipant).filter(
        TaskParticipant.task_id == task_id
    ).all()

    # 检查参与客户端数是否达到阈值
    if len(participants) < task.threshold:
        return jsonify({
            'error': f'Not enough participants. Need at least {task.threshold}, got {len(participants)}'
        }), 400

    # 获取所有客户端上传的参数
    client_params = {}
    total_weight = 0

    for participant in participants:
        client_id = participant.client_id
        weight = participant.weight
        total_weight += weight

        # 获取该客户端上传的参数
        params = db.query(Aggregation).filter(
            Aggregation.task_id == task_id,
            Aggregation.round_num == round_num,
            Aggregation.client_id == client_id
        ).first()

        if params:
            # 解析参数
            try:
                client_params[client_id] = {
                    'params': json.loads(params.global_model.decode('utf-8')),
                    'weight': weight
                }
            except Exception as e:
                return jsonify({'error': f'Failed to parse parameters for client {client_id}: {str(e)}'}), 500

    # 检查是否有足够的参数
    if len(client_params) < task.threshold:
        return jsonify({
            'error': f'Not enough parameters received. Need at least {task.threshold}, got {len(client_params)}'
        }), 400

    # 使用FedAvg算法聚合参数（按weight加权平均）
    aggregated_params = None

    for client_id, data in client_params.items():
        params = data['params']
        weight = data['weight'] / total_weight  # 归一化权重

        # 转换为numpy数组
        params_np = {k: np.array(v) for k, v in params.items()}

        # 聚合参数
        if aggregated_params is None:
            aggregated_params = {k: v * weight for k, v in params_np.items()}
        else:
            for k in aggregated_params:
                if k in params_np:
                    aggregated_params[k] += params_np[k] * weight
                else:
                    return jsonify({'error': f'Mismatched parameters from client {client_id}'}), 400

    # 转换回Python列表
    aggregated_params = {k: v.tolist() for k, v in aggregated_params.items()}

    # 保存聚合结果
    aggregated_model = Aggregation(
        task_id=task_id,
        round_num=round_num,
        global_model=json.dumps(aggregated_params).encode('utf-8'),
        complete_time=datetime.utcnow()
    )
    db.add(aggregated_model)
    db.commit()

    # 广播模型更新事件
    if global_socket_server:
        model_update_data = {
            'task_id': task_id,
            'round_num': round_num,
            'model_params': aggregated_params,
            'timestamp': datetime.utcnow().isoformat()
        }
        global_socket_server.socketio.emit('model_updated', model_update_data, broadcast=True)
        print(f'Broadcasted model update for task {task_id}, round {round_num}')
    else:
        print('Warning: global_socket_server not set, cannot broadcast model update')

    return jsonify({
        'message': 'Aggregation completed successfully',
        'aggregation_id': aggregated_model.id
    }), 200


@aggregate_bp.route('/result', methods=['GET'])
@validate_params(['task_id', 'round_num'])
def get_aggregation_result():
    data = request.args
    db: Session = next(get_db())

    task_id = data['task_id']
    round_num = data['round_num']

    # 获取聚合结果
    aggregation = db.query(Aggregation).filter(
        Aggregation.task_id == task_id,
        Aggregation.round_num == round_num
    ).order_by(Aggregation.complete_time.desc()).first()

    if not aggregation:
        return jsonify({'error': 'Aggregation result not found'}), 404

    # 解析全局模型参数
    try:
        global_model = json.loads(aggregation.global_model.decode('utf-8'))
    except Exception as e:
        return jsonify({'error': f'Failed to parse global model: {str(e)}'}), 500

    return jsonify({
        'task_id': aggregation.task_id,
        'round_num': aggregation.round_num,
        'global_model': global_model,
        'complete_time': aggregation.complete_time.isoformat()
    }), 200


# 为了兼容旧代码，保留原有的导入
from . import bp

# 设置全局变量用于存储SocketServer实例
global_socket_server = None

def set_socket_server(socket_server):
    """设置SocketServer实例
    
    Args:
        socket_server: SocketServer实例
    """
    global global_socket_server
    global_socket_server = socket_server