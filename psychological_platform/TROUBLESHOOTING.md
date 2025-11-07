# 故障排查指南

## 登录问题

### 问题：无法登录

#### 1. 检查后端服务是否运行

```bash
# 检查5001端口是否被占用
lsof -i :5001

# 如果没有输出，说明后端服务未运行
# 需要启动后端服务：
cd psychological_platform/backend
conda deactivate && conda activate py310
python app.py
```

#### 2. 检查浏览器控制台错误

打开浏览器开发者工具（F12），查看：
- **Console标签**：查看JavaScript错误
- **Network标签**：查看API请求是否成功

常见错误：
- `Failed to fetch`：后端服务未运行或网络问题
- `422 Unprocessable Entity`：Token无效，需要重新登录
- `401 Unauthorized`：认证失败

#### 3. 清除浏览器缓存和LocalStorage

```javascript
// 在浏览器控制台运行
localStorage.clear();
location.reload();
```

#### 4. 检查API地址

  确认前端代码中的API地址是否正确：
- 学生端：`http://localhost:5001/api`
- 教师端：`http://localhost:5001/api`

如果后端运行在其他端口，需要修改前端代码中的 `API_BASE_URL`。

### 问题：分类无法加载

#### 1. 确认已登录

分类API需要JWT认证，必须先登录。

#### 2. 检查Token

在浏览器控制台运行：
```javascript
console.log('Token:', localStorage.getItem('token'));
```

如果为null，需要重新登录。

#### 3. 手动测试API

在浏览器控制台运行：
```javascript
fetch('http://localhost:5001/api/categories', {
    headers: {
        'Authorization': 'Bearer ' + localStorage.getItem('token')
    }
})
.then(r => r.json())
.then(d => console.log('分类:', d))
.catch(e => console.error('错误:', e));
```

## 常见错误信息

### `content.js` 错误

这些错误来自浏览器扩展（如广告拦截器），不影响功能，可以忽略。

### `mcs.zijieapi.com` 错误

这是浏览器扩展阻止的请求，不影响我们的应用。

### `Failed to fetch`

- 后端服务未运行
- 网络连接问题
- CORS配置问题

### `422 Unprocessable Entity`

- Token无效或格式错误
- 需要重新登录

### `401 Unauthorized`

- Token过期
- 缺少Token
- 需要重新登录

## 快速修复步骤

1. **重启后端服务**
   ```bash
   cd psychological_platform/backend
   conda deactivate && conda activate py310
   python app.py
   ```

2. **清除浏览器数据**
   - 打开开发者工具（F12）
   - Application标签 > Local Storage > 清除所有
   - 刷新页面

3. **重新登录**
   - 如果没有账号，先注册
   - 使用正确的用户名和密码登录

4. **检查网络**
   - 确认后端服务运行在正确的端口（默认5001）
   - 确认前端能访问 `http://localhost:5001`

## 测试工具

使用 `test_api.html` 测试API：
```bash
# 在浏览器中打开
open psychological_platform/test_api.html
```

这个工具可以：
- 测试登录功能
- 测试获取分类
- 显示详细的错误信息

