import os
import sys
import os
from flask import Flask
from flask_cors import CORS
from db.models import init_db
from api import bp as api_bp
from socket.socket_server import SocketServer
from api.aggregate_routes import set_socket_server

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

def create_app():
    # 创建Flask应用
    app = Flask(__name__)

    # 启用CORS，允许所有来源
    CORS(app, resources={r"/*": {"origins": "*"}})

    # 注册API蓝图
    app.register_blueprint(api_bp)

    # 初始化数据库
    init_db()

    return app

if __name__ == '__main__':
    print('=' * 50)
    print('        FedLearn Server Starting        ')
    print('=' * 50)
    print('1. 初始化Flask应用...')
    app = create_app()
    print('2. 集成WebSocket服务...')
    socket_server = SocketServer(app)
    print('3. 设置SocketServer实例到聚合路由...')
    set_socket_server(socket_server)
    print('3. 服务器配置:')
    print('   - 监听地址: 0.0.0.0:5000')
    print('   - 支持跨域访问')
    print('   - 已注册蓝图: client_routes, task_routes, aggregate_routes')
    print('=' * 50)
    print('服务器启动成功！请访问 http://localhost:5000')
    print('=' * 50)

    # 启动服务器
    socket_server.run(host='0.0.0.0', port=5000)


# 启动说明
# 1. 安装依赖:
#    pip install flask flask-cors flask-socketio eventlet sqlalchemy
# 2. 运行服务器:
#    python server.py
# 3. 服务器将在0.0.0.0:5000启动，支持局域网访问
# 4. 自动初始化数据库，创建所需表结构