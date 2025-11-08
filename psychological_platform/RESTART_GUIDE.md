# 重启后端服务指南

## 方法1：使用重启脚本（推荐）

```bash
cd psychological_platform
./restart_backend.sh
```

这个脚本会：
1. 自动停止所有运行中的后端进程
2. 等待进程完全停止
3. 激活conda环境
4. 重新启动后端服务

## 方法2：手动重启

### 步骤1：停止现有服务

```bash
# 查找运行中的后端进程
ps aux | grep "app.py" | grep -v grep

# 停止所有app.py进程
pkill -f "python.*app.py"

# 如果上面的命令不起作用，可以强制停止
pkill -9 -f "python.*app.py"
```

### 步骤2：启动服务

```bash
cd psychological_platform
./start_backend.sh
```

或者：

```bash
cd psychological_platform/backend
conda deactivate && conda activate py310
python app.py
```

## 方法3：使用终端快捷键

如果后端服务在终端中运行：
1. 切换到运行后端的终端窗口
2. 按 `Ctrl + C` 停止服务
3. 重新运行 `./start_backend.sh` 或 `python app.py`

## 检查服务状态

```bash
# 检查后端是否在运行
ps aux | grep "app.py" | grep -v grep

# 检查端口5001是否被占用
lsof -i :5001
```

## 常见问题

### 问题1：端口被占用

如果看到 `Address already in use` 错误：

```bash
# 查找占用5001端口的进程
lsof -i :5001

# 停止该进程（替换PID为实际进程ID）
kill -9 <PID>
```

### 问题2：多个进程在运行

如果发现多个后端进程：

```bash
# 停止所有相关进程
pkill -9 -f "python.*app.py"
```

### 问题3：conda环境未激活

确保在启动前激活正确的conda环境：

```bash
conda deactivate && conda activate py310
python --version  # 应该显示 Python 3.10.x 或 3.12.x 或 3.13.x
```

## 快速重启命令

```bash
cd psychological_platform && ./restart_backend.sh
```

