from flask import request, jsonify
import uuid
import datetime
from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from ..db.models import get_db, Client

# 创建客户端管理蓝图
client_bp = Blueprint('client', __name__)

@client_bp.route('/register', methods=['POST'])
def register_client():
    """客户端注册"""
    data = request.get_json()
    if not data or 'device_name' not in data or 'data_size' not in data:
        return jsonify({'code': 400, 'msg': '参数错误：缺少device_name或data_size'}), 400

    device_name = data['device_name']
    data_size = data['data_size']
    ip_address = request.remote_addr

    # 生成客户端ID和token
    client_id = f"client_{uuid.uuid4().hex[:8]}"
    token = uuid.uuid4().hex

    # 保存到数据库
    db = next(get_db())
    try:
        new_client = Client(
            client_id=client_id,
            ip_address=ip_address,
            device_name=device_name,
            data_size=data_size,
            token=token,
            status='online',
            last_heartbeat=datetime.datetime.utcnow()
        )
        db.add(new_client)
        db.commit()
        db.refresh(new_client)
        return jsonify({
            'code': 200,
            'msg': '注册成功',
            'data': {
                'client_id': client_id,
                'token': token
            }
        })
    except Exception as e:
        db.rollback()
        return jsonify({'code': 500, 'msg': f'注册失败：{str(e)}'}), 500
    finally:
        db.close()


@client_bp.route('/heartbeat', methods=['POST'])
def heartbeat():
    """心跳检测"""
    data = request.get_json()
    if not data or 'client_id' not in data or 'token' not in data:
        return jsonify({'code': 400, 'msg': '参数错误：缺少client_id或token'}), 400

    client_id = data['client_id']
    token = data['token']

    db = next(get_db())
    try:
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client:
            return jsonify({'code': 404, 'msg': '客户端不存在'}), 404
        if client.token != token:
            return jsonify({'code': 401, 'msg': '无效的token'}), 401

        # 更新心跳时间和状态
        client.last_heartbeat = datetime.datetime.utcnow()
        client.status = 'online'
        db.commit()
        return jsonify({'code': 200, 'msg': '心跳更新成功'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'code': 500, 'msg': f'心跳更新失败：{str(e)}'}), 500
    finally:
        db.close()


@client_bp.route('/list', methods=['GET'])
def get_client_list():
    """获取客户端列表"""
    status = request.args.get('status')

    db = next(get_db())
    try:
        query = db.query(Client)
        if status:
            query = query.filter(Client.status == status)

        clients = query.all()
        client_list = []
        for client in clients:
            client_list.append({
                'client_id': client.client_id,
                'ip_address': client.ip_address,
                'device_name': client.device_name,
                'data_size': client.data_size,
                'status': client.status,
                'register_time': client.register_time.strftime('%Y-%m-%d %H:%M:%S'),
                'last_heartbeat': client.last_heartbeat.strftime('%Y-%m-%d %H:%M:%S')
            })
        return jsonify({
            'code': 200,
            'msg': '获取成功',
            'data': client_list
        })
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取失败：{str(e)}'}), 500
    finally:
        db.close()


@client_bp.route('/offline', methods=['POST'])
def offline_client():
    """客户端下线"""
    data = request.get_json()
    if not data or 'client_id' not in data:
        return jsonify({'code': 400, 'msg': '参数错误：缺少client_id'}), 400

    client_id = data['client_id']

    db = next(get_db())
    try:
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client:
            return jsonify({'code': 404, 'msg': '客户端不存在'}), 404

        # 更新状态为离线
        client.status = 'offline'
        db.commit()
        return jsonify({'code': 200, 'msg': '下线成功'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'code': 500, 'msg': f'下线失败：{str(e)}'}), 500
    finally:
        db.close()