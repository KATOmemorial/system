import os
import sys
import os
import eventlet
from flask import Flask
from flask_socketio import SocketIO, emit, join_room

eventlet.monkey_patch()

# 添加当前目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class SocketServer:
    def __init__(self, app: Flask):
        self.socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
        self.setup_events()

    def setup_events(self):
        @self.socketio.on('connect')
        def handle_connect():
            print('Client connected')
            emit('connection_response', {'status': 'connected'})

        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('Client disconnected')

        @self.socketio.on('join_room')
        def handle_join_room(data):
            room = data['room']
            join_room(room)
            print(f'Client joined room: {room}')

        @self.socketio.on('client_update')
        def handle_client_update(data):
            # 广播客户端状态更新
            self.socketio.emit('client_status_update', data, broadcast=True)

        @self.socketio.on('task_update')
        def handle_task_update(data):
            # 广播任务状态更新
            self.socketio.emit('task_status_update', data, broadcast=True)

        @self.socketio.on('model_update')
        def handle_model_update(data):
            # 广播模型参数更新
            self.socketio.emit('model_status_update', data, broadcast=True)

    def run(self, host='0.0.0.0', port=5000):
        self.socketio.run(host=host, port=port)