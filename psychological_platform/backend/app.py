from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, 
    get_jwt_identity, get_jwt, decode_token
)
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room
import bcrypt
from datetime import datetime
import eventlet

from config import Config
from models import db, User, Category, Question, Reply
from encryption import init_encryption
import encryption  # 导入模块以便访问更新后的全局变量

# 初始化Flask应用
app = Flask(__name__)
app.config.from_object(Config)

# 初始化扩展
db.init_app(app)
jwt = JWTManager(app)

# JWT错误处理
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token已过期', 'msg': 'Token已过期'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'error': 'Token无效', 'msg': 'Token无效: ' + str(error)}), 422

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'error': '缺少Token', 'msg': '缺少Authorization Header'}), 401

@jwt.needs_fresh_token_loader
def token_not_fresh_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token需要刷新', 'msg': 'Token需要刷新'}), 401

# CORS配置：允许所有来源（开发环境）
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# 初始化加密服务
try:
    encryption_key = app.config.get('ENCRYPTION_KEY')
    if not encryption_key:
        raise ValueError("ENCRYPTION_KEY未配置")
    print(f"初始化加密服务，密钥长度: {len(encryption_key)}")
    # init_encryption 会设置全局变量 encryption_service 并返回它
    service = init_encryption(encryption_key)
    # 从模块获取更新后的全局变量
    encryption_service = encryption.encryption_service
    # 验证加密服务已正确初始化
    if encryption_service is None:
        raise RuntimeError("加密服务初始化后仍为None")
    # 再次测试确保正常工作
    test_encrypted = encryption_service.encrypt("test")
    test_decrypted = encryption_service.decrypt(test_encrypted)
    if test_decrypted != "test":
        raise ValueError("加密服务测试失败：加密解密不匹配")
    print("加密服务初始化成功并已验证")
except Exception as e:
    print(f"加密服务初始化失败: {e}")
    import traceback
    traceback.print_exc()
    raise

# 存储在线教师连接
online_teachers = {}

# ==================== 认证相关 ====================

@app.route('/api/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'student')
    real_name = data.get('real_name', '')
    email = data.get('email', '')
    
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    # 加密密码
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    user = User(
        username=username,
        password_hash=password_hash,
        role=role,
        real_name=real_name,
        email=email
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': '注册成功', 'user': user.to_dict()}), 201

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    # 创建JWT token
    # 注意：identity必须是字符串类型
    additional_claims = {'role': user.role}
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )
    
    return jsonify({
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

# ==================== 分类相关 ====================

@app.route('/api/categories', methods=['GET'])
@jwt_required()
def get_categories():
    """获取所有分类"""
    categories = Category.query.all()
    return jsonify([cat.to_dict() for cat in categories]), 200

# ==================== 问题相关 ====================

@app.route('/api/questions', methods=['POST'])
@jwt_required()
def submit_question():
    """学生提交问题"""
    try:
        # get_jwt_identity()返回字符串，需要转换为整数
        current_user_id = int(get_jwt_identity())
        claims = get_jwt()
        
        if claims.get('role') != 'student':
            return jsonify({'error': '只有学生可以提交问题'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        category_id = data.get('category_id')
        content = data.get('content')
        
        if not category_id or not content:
            return jsonify({'error': '分类和内容不能为空'}), 400
        
        # 验证分类是否存在
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': '分类不存在'}), 400
        
        # 加密内容
        try:
            # 从模块获取加密服务（确保获取最新的实例）
            enc_service = encryption.encryption_service
            if enc_service is None:
                print("错误：加密服务未初始化")
                return jsonify({'error': '加密服务未初始化'}), 500
            
            print(f"开始加密内容，长度: {len(content)}")
            encrypted_content = enc_service.encrypt(content)
            print(f"加密成功，加密后长度: {len(encrypted_content) if encrypted_content else 0}")
        except Exception as e:
            print(f"加密失败: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': '数据加密失败', 'detail': str(e)}), 500
        
        question = Question(
            student_id=current_user_id,
            category_id=category_id,
            content_encrypted=encrypted_content,
            status='pending'
        )
        
        db.session.add(question)
        db.session.commit()
        
        # 通过WebSocket通知所有在线教师
        try:
            question_data = question.to_dict()
            socketio.emit('new_question', question_data, room='teachers')
        except Exception as e:
            print(f"WebSocket通知失败: {e}")
            # WebSocket失败不影响问题提交
        
        return jsonify({
            'message': '问题提交成功',
            'question': question.to_dict()
        }), 201
        
    except ValueError as e:
        print(f"用户ID转换错误: {e}")
        return jsonify({'error': '用户身份验证失败'}), 401
    except Exception as e:
        print(f"提交问题错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': '服务器内部错误', 'detail': str(e)}), 500

@app.route('/api/questions', methods=['GET'])
@jwt_required()
def get_questions():
    """获取问题列表"""
    # get_jwt_identity()返回字符串，需要转换为整数
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')
    
    category_id = request.args.get('category_id', type=int)
    status = request.args.get('status')
    
    query = Question.query
    
    if role == 'student':
        # 学生只能看自己的问题
        query = query.filter_by(student_id=current_user_id)
    elif role == 'teacher':
        # 教师可以看所有问题
        if category_id:
            query = query.filter_by(category_id=category_id)
        if status:
            query = query.filter_by(status=status)
    
    questions = query.order_by(Question.created_at.desc()).all()
    
    result = []
    for q in questions:
        # 解密内容
        decrypted_content = encryption_service.decrypt(q.content_encrypted)
        result.append(q.to_dict(include_content=True, decrypted_content=decrypted_content))
    
    return jsonify(result), 200

@app.route('/api/questions/<int:question_id>', methods=['GET'])
@jwt_required()
def get_question(question_id):
    """获取单个问题详情"""
    # get_jwt_identity()返回字符串，需要转换为整数
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')
    
    question = Question.query.get_or_404(question_id)
    
    # 权限检查
    if role == 'student' and question.student_id != current_user_id:
        return jsonify({'error': '无权访问此问题'}), 403
    
    # 解密内容
    decrypted_content = encryption.encryption_service.decrypt(question.content_encrypted)
    question_data = question.to_dict(include_content=True, decrypted_content=decrypted_content)
    
    # 获取回复
    replies_data = []
    for reply in question.replies:
        decrypted_reply = encryption.encryption_service.decrypt(reply.content_encrypted)
        replies_data.append(reply.to_dict(include_content=True, decrypted_content=decrypted_reply))
    
    question_data['replies'] = replies_data
    
    return jsonify(question_data), 200

# ==================== 回复相关 ====================

@app.route('/api/questions/<int:question_id>/replies', methods=['POST'])
@jwt_required()
def submit_reply(question_id):
    """教师回复问题"""
    # get_jwt_identity()返回字符串，需要转换为整数
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    if claims.get('role') != 'teacher':
        return jsonify({'error': '只有教师可以回复问题'}), 403
    
    question = Question.query.get_or_404(question_id)
    
    data = request.get_json()
    content = data.get('content')
    
    if not content:
        return jsonify({'error': '回复内容不能为空'}), 400
    
    # 加密内容
    encrypted_content = encryption.encryption_service.encrypt(content)
    
    reply = Reply(
        question_id=question_id,
        teacher_id=current_user_id,
        content_encrypted=encrypted_content
    )
    
    db.session.add(reply)
    
    # 更新问题状态
    if question.status == 'pending':
        question.status = 'answered'
    
    db.session.commit()
    
    # 通过WebSocket通知学生
    reply_data = reply.to_dict()
    decrypted_reply = encryption.encryption_service.decrypt(reply.content_encrypted)
    reply_data['content'] = decrypted_reply
    
    socketio.emit('new_reply', {
        'question_id': question_id,
        'reply': reply_data
    }, room=f'student_{question.student_id}')
    
    return jsonify({
        'message': '回复成功',
        'reply': reply_data
    }), 201

# ==================== WebSocket事件 ====================

@socketio.on('connect')
def handle_connect(auth):
    """WebSocket连接"""
    try:
        # 从查询参数或auth获取token
        token = None
        if auth:
            token = auth.get('token')
        if not token and request.args:
            token = request.args.get('token')
        
        if not token:
            print("WebSocket连接失败: 未提供token")
            return False
        
        # 验证JWT token
        try:
            decoded_token = decode_token(token)
            user_id_str = decoded_token.get('sub')  # JWT的identity存储在'sub'字段
            role = decoded_token.get('role')
            
            if not user_id_str:
                print("WebSocket连接失败: token中无用户ID")
                return False
            
            # identity是字符串，需要转换为整数
            try:
                user_id = int(user_id_str)
            except (ValueError, TypeError):
                print(f"WebSocket连接失败: 无效的用户ID格式: {user_id_str}")
                return False
            
            user = User.query.get(user_id)
            if not user:
                print(f"WebSocket连接失败: 用户{user_id}不存在")
                return False
            
            if role == 'teacher':
                online_teachers[user_id] = request.sid
                join_room('teachers')
                emit('connected', {'message': '已连接到教师端', 'user_id': user_id})
                print(f"教师{user_id}已连接")
            elif role == 'student':
                join_room(f'student_{user_id}')
                emit('connected', {'message': '已连接到学生端', 'user_id': user_id})
                print(f"学生{user_id}已连接")
            else:
                print(f"WebSocket连接失败: 未知角色{role}")
                return False
            
            return True
        except Exception as jwt_error:
            print(f"WebSocket连接失败: Token验证失败 - {str(jwt_error)}")
            return False
    except Exception as e:
        print(f"WebSocket连接错误: {e}")
        return False

@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket断开连接"""
    # 从在线教师列表中移除
    user_id = None
    for uid, sid in online_teachers.items():
        if sid == request.sid:
            user_id = uid
            break
    if user_id:
        del online_teachers[user_id]

@socketio.on('join_room')
def handle_join_room(data):
    """加入房间"""
    room = data.get('room')
    if room:
        join_room(room)
        emit('joined', {'room': room})

# ==================== 初始化数据库 ====================

def init_database():
    """初始化数据库表和数据"""
    db.create_all()
    
    # 插入默认分类（如果不存在）
    if Category.query.count() == 0:
        categories = [
            Category(name='学习压力', description='关于学习方面的心理压力问题'),
            Category(name='人际关系', description='关于同学、朋友、家庭等人际关系问题'),
            Category(name='情感困扰', description='关于情感、恋爱等方面的问题'),
            Category(name='自我认知', description='关于自我认知、自我发展的问题'),
            Category(name='焦虑抑郁', description='关于焦虑、抑郁等情绪问题'),
            Category(name='其他', description='其他类型的心理问题')
        ]
        db.session.add_all(categories)
        db.session.commit()
        print("数据库初始化完成，已创建默认分类")

# ==================== 启动应用 ====================

if __name__ == '__main__':
    with app.app_context():
        init_database()
    socketio.run(app, host=app.config['HOST'], port=app.config['PORT'], debug=True)

