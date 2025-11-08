# 前端文档

## 概述

心理交互平台的前端界面，包含学生端和教师端两个独立的Web应用。

## 文件结构

### student/ - 学生端
- `index.html`: 主页面
- `style.css`: 样式文件
- `app.js`: 业务逻辑

### teacher/ - 教师端
- `index.html`: 主页面
- `style.css`: 样式文件
- `app.js`: 业务逻辑

## 功能说明

### 学生端功能
1. **用户认证**
   - 注册新账号
   - 登录/退出

2. **问题管理**
   - 提交新问题（选择分类+输入内容）
   - 前端表单验证（分类必选、内容长度验证）
   - 查看自己的问题列表
   - 查看问题详情和教师回复

3. **实时通知**
   - WebSocket连接
   - 接收教师回复通知

### 教师端功能
1. **用户认证**
   - 注册新账号
   - 登录/退出

2. **问题管理**
   - 查看所有问题列表
   - 按分类筛选
   - 按状态筛选（待回复/已回复/已关闭）
   - 查看问题详情

3. **回复功能**
   - 回复学生问题
   - 查看历史回复
   - 前端表单验证

4. **实时通知**
   - WebSocket连接
   - 接收新问题通知
   - 在线状态显示

## 使用方式

### 方式1：直接打开HTML文件
直接在浏览器中打开`index.html`文件即可。

### 方式2：使用HTTP服务器（推荐）
```bash
# 学生端
cd student
python -m http.server 8000

# 教师端
cd teacher
python -m http.server 8001
```

然后访问：
- 学生端: http://localhost:8000
- 教师端: http://localhost:8001

## 配置

前端代码中的API基础URL在`app.js`中配置：

```javascript
const API_BASE_URL = 'http://localhost:5000/api';
```

如果后端服务运行在不同地址，需要修改此配置。

## 技术说明

- 使用原生JavaScript，无框架依赖
- 使用Socket.IO客户端库进行WebSocket通信
- 使用Fetch API进行HTTP请求
- 使用localStorage存储JWT token和用户信息

## 浏览器兼容性

支持现代浏览器：
- Chrome 60+
- Firefox 55+
- Safari 11+
- Edge 79+



