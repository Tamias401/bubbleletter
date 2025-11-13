"""
Gunicorn配置文件
用于生产环境部署
"""
import multiprocessing
import os

# 服务器socket
bind = "127.0.0.1:5001"
backlog = 2048

# Worker进程
# 推荐公式: (2 * CPU核心数) + 1
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "eventlet"  # 支持WebSocket
worker_connections = 1000
timeout = 30
keepalive = 2

# 日志
# 注意：生产环境需要确保日志目录存在且有写权限
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(log_dir, exist_ok=True)

accesslog = os.path.join(log_dir, "gunicorn_access.log")
errorlog = os.path.join(log_dir, "gunicorn_error.log")
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# 进程命名
proc_name = "psychological_platform"

# 服务器钩子
def on_starting(server):
    server.log.info("服务器启动中...")

def on_reload(server):
    server.log.info("服务器重载中...")

def when_ready(server):
    server.log.info("服务器已就绪，监听 %s", server.address)

def worker_int(worker):
    worker.log.info("Worker收到INT或QUIT信号")

def pre_fork(server, worker):
    pass

def post_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)

def post_worker_init(worker):
    worker.log.info("Worker初始化完成 (pid: %s)", worker.pid)

def worker_exit(server, worker):
    server.log.info("Worker退出 (pid: %s)", worker.pid)

