import os
from flask import Flask
from flask_cors import CORS
from db.database import engine, Base
from api import bp as api_bp
from socket.socket_server import SocketServer

# 创建Flask应用
app = Flask(__name__)

# 启用CORS
CORS(app)

# 注册API蓝图
app.register_blueprint(api_bp, url_prefix='/api')

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 初始化Socket.IO
socket_server = SocketServer(app)

if __name__ == '__main__':
    print('Starting FedLearn Server...')
    # 使用Socket.IO的run方法启动应用
    socket_server.run(host='0.0.0.0', port=5000)