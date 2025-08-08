from flask import request, jsonify
import uuid
import datetime
import json
from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from ..db.models import get_db, Task, Client, TaskParticipant

# 创建任务管理蓝图
task_bp = Blueprint('task', __name__)

@task_bp.route('/create', methods=['POST'])
def create_task():
    """创建任务"""
    data = request.get_json()
    if not data or 'name' not in data or 'model_type' not in data or 'total_rounds' not in data or 'threshold' not in data:
        return jsonify({'code': 400, 'msg': '参数错误：缺少必要字段'}), 400

    name = data['name']
    model_type = data['model_type']
    total_rounds = data['total_rounds']
    threshold = data['threshold']
    hyper_params = json.dumps(data.get('hyper_params', {}))

    # 生成任务ID
    task_id = f"task_{uuid.uuid4().hex[:8]}"

    # 保存到数据库
    db = next(get_db())
    try:
        new_task = Task(
            task_id=task_id,
            name=name,
            model_type=model_type,
            total_rounds=total_rounds,
            threshold=threshold,
            hyper_params=hyper_params,
            status='pending',
            create_time=datetime.datetime.utcnow()
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return jsonify({
            'code': 200,
            'msg': '创建成功',
            'data': {
                'task_id': task_id
            }
        })
    except Exception as e:
        db.rollback()
        return jsonify({'code': 500, 'msg': f'创建失败：{str(e)}'}), 500
    finally:
        db.close()


@task_bp.route('/join', methods=['POST'])
def join_task():
    """客户端加入任务"""
    data = request.get_json()
    if not data or 'client_id' not in data or 'task_id' not in data or 'token' not in data:
        return jsonify({'code': 400, 'msg': '参数错误：缺少必要字段'}), 400

    client_id = data['client_id']
    task_id = data['task_id']
    token = data['token']

    db = next(get_db())
    try:
        # 验证客户端
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client:
            return jsonify({'code': 404, 'msg': '客户端不存在'}), 404
        if client.token != token:
            return jsonify({'code': 401, 'msg': '无效的token'}), 401
        if client.status != 'online':
            return jsonify({'code': 403, 'msg': '客户端必须在线才能加入任务'}), 403

        # 验证任务
        task = db.query(Task).filter(Task.task_id == task_id).first()
        if not task:
            return jsonify({'code': 404, 'msg': '任务不存在'}), 404

        # 检查是否已加入
        existing = db.query(TaskParticipant).filter(
            TaskParticipant.task_id == task_id,
            TaskParticipant.client_id == client_id
        ).first()
        if existing:
            return jsonify({'code': 400, 'msg': '客户端已加入该任务'}), 400

        # 计算权重 (data_size占比)
        total_data_size = db.query(Client.data_size).filter(
            Client.status == 'online'
        ).all()
        total = sum([item[0] for item in total_data_size]) if total_data_size else 0
        weight = client.data_size / total if total > 0 else 1.0

        # 创建任务参与记录
        new_participant = TaskParticipant(
            task_id=task_id,
            client_id=client_id,
            join_time=datetime.datetime.utcnow(),
            weight=weight
        )
        db.add(new_participant)
        db.commit()
        return jsonify({'code': 200, 'msg': '加入成功', 'data': {'weight': weight}}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'code': 500, 'msg': f'加入失败：{str(e)}'}), 500
    finally:
        db.close()


@task_bp.route('/list', methods=['GET'])
def get_task_list():
    """获取任务列表"""
    db = next(get_db())
    try:
        tasks = db.query(Task).all()
        task_list = []
        for task in tasks:
            task_list.append({
                'task_id': task.task_id,
                'name': task.name,
                'model_type': task.model_type,
                'total_rounds': task.total_rounds,
                'threshold': task.threshold,
                'status': task.status,
                'create_time': task.create_time.strftime('%Y-%m-%d %H:%M:%S'),
                'hyper_params': json.loads(task.hyper_params) if task.hyper_params else {}
            })
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': task_list
        })
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取失败：{str(e)}'}), 500
    finally:
        db.close()


@task_bp.route('/detail', methods=['GET'])
def get_task_detail():
    """获取任务详情"""
    task_id = request.args.get('task_id')
    if not task_id:
        return jsonify({'code': 400, 'msg': '参数错误：缺少task_id'}), 400

    db = next(get_db())
    try:
        task = db.query(Task).filter(Task.task_id == task_id).first()
        if not task:
            return jsonify({'code': 404, 'msg': '任务不存在'}), 404

        # 获取参与的客户端
        participants = db.query(TaskParticipant).filter(
            TaskParticipant.task_id == task_id
        ).all()
        participants_list = []
        for p in participants:
            client = db.query(Client).filter(Client.client_id == p.client_id).first()
            if client:
                participants_list.append({
                    'client_id': client.client_id,
                    'device_name': client.device_name,
                    'ip_address': client.ip_address,
                    'data_size': client.data_size,
                    'weight': p.weight,
                    'join_time': p.join_time.strftime('%Y-%m-%d %H:%M:%S')
                })

        task_detail = {
            'task_id': task.task_id,
            'name': task.name,
            'model_type': task.model_type,
            'total_rounds': task.total_rounds,
            'threshold': task.threshold,
            'status': task.status,
            'create_time': task.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'hyper_params': json.loads(task.hyper_params) if task.hyper_params else {},
            'participants': participants_list
        }
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': task_detail
        })
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取失败：{str(e)}'}), 500
    finally:
        db.close()