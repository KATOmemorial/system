# 联邦学习平台部署说明

## 1. 服务器端依赖清单

### 1.1 后端依赖 (server/backend/requirements.txt)
```
Flask-SocketIO==5.3.3
Flask-SQLAlchemy==3.1.1
SQLAlchemy==2.0.20
python-socketio==5.8.0
python-engineio==4.5.1
requests==2.31.0
pycryptodome==3.18.0
```

### 1.2 前端依赖 (server/frontend/package.json)
```json
{
  "name": "fedlearn-server-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "serve": "vue-cli-service serve",
    "build": "vue-cli-service build",
    "lint": "vue-cli-service lint"
  },
  "dependencies": {
    "core-js": "^3.6.5",
    "element-plus": "^1.1.0-beta.8",
    "@element-plus/icons-vue": "^0.2.4",
    "vue": "^3.0.0",
    "vue-router": "^4.0.0-0",
    "vue-socket.io": "^3.0.10",
    "socket.io-client": "^4.0.0"
  },
  "devDependencies": {
    "@vue/cli-plugin-babel": "~4.5.0",
    "@vue/cli-plugin-eslint": "~4.5.0",
    "@vue/cli-plugin-router": "~4.5.0",
    "@vue/cli-service": "~4.5.0",
    "@vue/compiler-sfc": "^3.0.0",
    "babel-eslint": "^10.1.0",
    "eslint": "^6.7.2",
    "eslint-plugin-vue": "^7.0.0"
  }
}
```

## 2. 客户端依赖清单

### 2.1 后端依赖 (client/backend/requirements.txt)
```
requests==2.31.0
torch==2.0.1
pandas==2.0.3
numpy==1.25.2
python-socketio==5.8.0
python-engineio==4.5.1
pycryptodome==3.18.0
```

### 2.2 前端依赖 (client/frontend/package.json)
```json
{
  "name": "fedlearn-client-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "serve": "vue-cli-service serve",
    "build": "vue-cli-service build",
    "lint": "vue-cli-service lint"
  },
  "dependencies": {
    "core-js": "^3.6.5",
    "element-plus": "^1.1.0-beta.8",
    "vue": "^3.2.13",
    "vue-router": "^4.0.3",
    "axios": "^0.24.0",
    "socket.io-client": "^4.4.1"
  },
  "devDependencies": {
    "@vue/cli-plugin-babel": "~5.0.0",
    "@vue/cli-plugin-router": "~5.0.0",
    "@vue/cli-service": "~5.0.0",
    "@element-plus/icons-vue": "^0.2.4"
  }
}
```

## 3. 局域网部署步骤

### 3.1 服务器启动流程

1. **安装后端依赖**
   ```bash
   cd server/backend
   pip install -r requirements.txt
   ```

2. **启动后端服务**
   ```bash
   python server.py
   ```
   默认端口为5000，可在server.py中修改

3. **安装前端依赖**
   ```bash
   cd ../frontend
   npm install
   ```

4. **启动前端服务**
   ```bash
   npm run serve
   ```
   默认端口为8080，可在vue.config.js中修改

5. **访问服务器界面**
   在浏览器中访问 http://服务器IP:8080

### 3.2 客户端连接与使用流程

1. **安装后端依赖**
   ```bash
   cd client/backend
   pip install -r requirements.txt
   ```

2. **安装前端依赖**
   ```bash
   cd ../frontend
   npm install
   ```

3. **启动前端服务**
   ```bash
   npm run serve
   ```
   默认端口为8081，可在vue.config.js中修改

4. **访问客户端界面**
   在浏览器中访问 http://localhost:8081

5. **连接服务器**
   - 在客户端界面的连接配置页面，输入服务器IP地址(局域网IP)和端口(默认5000)
   - 输入设备名称和数据量
   - 点击"连接服务器"按钮
   - 连接成功后会自动跳转到本地状态页面

6. **开始联邦学习**
   - 等待服务器发布任务
   - 接收任务后，客户端会自动开始本地训练
   - 训练完成后，参数会自动上传到服务器
   - 等待服务器聚合参数后，进行下一轮训练

### 3.3 常见问题排查

#### 3.3.1 跨域问题
- 现象：前端无法访问后端API，浏览器控制台报错CORS
- 解决方案：
  1. 服务器后端配置CORS，在Flask应用中添加CORS中间件
  2. 前端配置代理，在vue.config.js中添加proxy配置

#### 3.3.2 IP不可达
- 现象：客户端无法连接到服务器，提示"连接超时"
- 解决方案：
  1. 检查服务器和客户端是否在同一局域网内
  2. 确认服务器IP地址输入正确
  3. 检查服务器防火墙是否开放了相应端口
  4. 尝试使用ping命令测试网络连通性

#### 3.3.3 依赖冲突
- 现象：安装依赖时提示版本冲突
- 解决方案：
  1. 使用虚拟环境隔离不同项目的依赖
  2. 尝试升级或降级冲突的依赖包
  3. 参考requirements.txt中的版本号安装

#### 3.3.4 WebSocket连接失败
- 现象：客户端无法建立WebSocket连接
- 解决方案：
  1. 确认服务器端和客户端使用的socket.io版本兼容
  2. 检查网络是否稳定
  3. 确认服务器端已启用WebSocket支持

## 4. 部署架构图

```
                    局域网
                      |
         +------------+------------+
         |                         |
     服务器端                     客户端
     +--------+                +--------+
     | 后端   |                | 后端   |
     | Flask  |<--WebSocket-->| Flask  |
     | 服务   |                | 服务   |
     +--------+                +--------+
         |                         |
     +--------+                +--------+
     | 前端   |                | 前端   |
     | Vue.js |                | Vue.js |
     | 应用   |                | 应用   |
     +--------+                +--------+
```

## 5. 注意事项
1. 确保服务器和客户端在同一局域网内
2. 首次部署时，建议先配置服务器，再配置客户端
3. 定期备份服务器端的数据库和模型文件
4. 客户端训练时，确保有足够的计算资源和内存
5. 如遇到未知错误，可查看服务器和客户端的日志文件获取更多信息