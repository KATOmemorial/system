import os
import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Text, BLOB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine

# 确保db目录存在
os.makedirs(os.path.dirname(__file__), exist_ok=True)

# 数据库连接路径
SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'fedlearn.db')}"

# 创建数据库引擎
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 基础模型类
Base = declarative_base()

# 客户端信息表
class Client(Base):
    __tablename__ = 'clients'
    client_id = Column(String(50), primary_key=True, index=True)
    ip_address = Column(String(50), nullable=False)
    device_name = Column(String(100), nullable=False)
    data_size = Column(Integer, default=0)
    status = Column(String(20), default='offline')
    token = Column(String(100), unique=True)
    register_time = Column(DateTime, default=datetime.utcnow)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    task_participants = relationship('TaskParticipant', back_populates='client')

# 任务信息表
class Task(Base):
    __tablename__ = 'tasks'
    task_id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    model_type = Column(String(20), nullable=False)
    total_rounds = Column(Integer, default=1)
    threshold = Column(Integer, default=2)
    status = Column(String(20), default='pending')
    hyper_params = Column(Text)
    create_time = Column(DateTime, default=datetime.utcnow)
    task_participants = relationship('TaskParticipant', back_populates='task')
    aggregations = relationship('Aggregation', back_populates='task')

# 任务参与关系表
class TaskParticipant(Base):
    __tablename__ = 'task_participants'
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(50), ForeignKey('tasks.task_id'), index=True)
    client_id = Column(String(50), ForeignKey('clients.client_id'), index=True)
    join_time = Column(DateTime, default=datetime.utcnow)
    weight = Column(Float, default=1.0)
    task = relationship('Task', back_populates='task_participants')
    client = relationship('Client', back_populates='task_participants')

# 聚合结果表
class Aggregation(Base):
    __tablename__ = 'aggregations'
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(50), ForeignKey('tasks.task_id'), index=True)
    round_num = Column(Integer, nullable=False)
    global_model = Column(BLOB, nullable=False)
    loss = Column(Float)
    accuracy = Column(Float)
    complete_time = Column(DateTime, default=datetime.utcnow)
    task = relationship('Task', back_populates='aggregations')

# 获取数据库会话依赖
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 初始化数据库
def init_db():
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully.")
    print(f"SQLite database file: {SQLALCHEMY_DATABASE_URL}")