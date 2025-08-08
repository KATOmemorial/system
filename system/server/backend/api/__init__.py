# API 模块初始化
from flask import Blueprint

# 创建API蓝图
bp = Blueprint('api', __name__)

# 导入各个路由模块
from .client_routes import client_bp
from .task_routes import task_bp
from .aggregate_routes import aggregate_bp

# 注册客户端管理蓝图
bp.register_blueprint(client_bp, url_prefix='/api/client')

# 注册任务管理蓝图
bp.register_blueprint(task_bp, url_prefix='/api/task')

# 注册聚合服务蓝图
bp.register_blueprint(aggregate_bp, url_prefix='/api/aggregate')