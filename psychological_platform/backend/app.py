from flask import Flask, request, jsonify, session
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
from models import db, User, Category, Question, Reply, Appointment, CATEGORY_NAME_ALIASES, canonical_category_name
from encryption import init_encryption
import encryption  # 导入模块以便访问更新后的全局变量
from ai_service import ai_service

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
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

# 添加CORS响应头处理（确保所有响应都包含CORS头）
# 注意：file:// 协议本身不支持跨域请求，这是浏览器的安全限制
# 必须使用HTTP服务器（如 python -m http.server）来访问前端文件
@app.after_request
def after_request(response):
    # 允许所有来源（包括 file:// 协议，虽然浏览器可能仍然阻止）
    origin = request.headers.get('Origin')
    if origin:
        response.headers.add('Access-Control-Allow-Origin', origin)
    else:
        response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

# 处理OPTIONS预检请求
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        origin = request.headers.get('Origin')
        response = jsonify({})
        if origin:
            response.headers.add("Access-Control-Allow-Origin", origin)
        else:
            response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add('Access-Control-Allow-Headers', "Content-Type,Authorization")
        response.headers.add('Access-Control-Allow-Methods', "GET,PUT,POST,DELETE,OPTIONS")
        return response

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

# ==================== 工具函数 ====================

def map_emotion_to_category(emotion_name: str) -> int:
    """
    将前端情绪类型映射到后端分类ID，兼容旧名称
    """
    canonical = canonical_category_name(emotion_name)
    candidate_names = list(CATEGORY_NAME_ALIASES.get(canonical, {canonical}))

    # 优先尝试规范名称和其别名
    for name in candidate_names:
        category = Category.query.filter_by(name=name).first()
        if category:
            return category.id

    # 尝试使用规范名称本身
    category = Category.query.filter_by(name=canonical).first()
    if category:
        return category.id

    # 尝试“其他”分类
    other_category = Category.query.filter_by(name='其他').first()
    if other_category:
        return other_category.id

    first_category = Category.query.first()
    if first_category:
        print(f"警告：找不到分类'{canonical}'及其别名，使用第一个分类ID: {first_category.id}")
        return first_category.id

    raise ValueError("数据库中没有任何分类，请先初始化数据库")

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
        
        # 支持两种方式：直接传category_id，或传emotion_name（前端新设计）
        category_id = data.get('category_id')
        emotion_name = data.get('emotion_name')  # 前端新设计的情绪类型
        content = data.get('content')
        
        if not content:
            return jsonify({'error': '内容不能为空'}), 400
        
        # 如果传了emotion_name，映射到category_id
        if emotion_name and not category_id:
            try:
                category_id = map_emotion_to_category(emotion_name)
                if not category_id:
                    return jsonify({'error': '无法映射情绪类型到分类'}), 400
            except Exception as e:
                print(f"映射情绪类型失败: {e}")
                import traceback
                traceback.print_exc()
                return jsonify({'error': '情绪类型映射失败', 'detail': str(e)}), 500
        elif not category_id:
            return jsonify({'error': '分类或情绪类型不能为空'}), 400
        
        # 验证分类是否存在
        if not category_id:
            return jsonify({'error': '分类ID无效'}), 400
            
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': f'分类不存在，ID: {category_id}'}), 400
        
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
        
        # 创建问题对象，但不设置可能不存在的字段
        question = Question(
            student_id=current_user_id,
            category_id=category_id,
            content_encrypted=encrypted_content,
            status='pending'
        )
        
        # 只有在字段存在时才设置这些字段
        # 这样可以避免在数据库迁移未执行时出错
        try:
            if hasattr(Question, 'ai_reply'):
                # 字段存在，但先不设置值（等AI生成后再设置）
                pass
            if hasattr(Question, 'forwarded_to_teacher'):
                # 字段存在，使用默认值False
                pass
        except:
            pass
        
        db.session.add(question)
        
        # 尝试flush，如果失败说明字段不存在，需要执行迁移
        try:
            db.session.flush()  # 获取question.id，但不提交
        except Exception as flush_error:
            error_msg = str(flush_error)
            if 'ai_reply' in error_msg or 'forwarded_to_teacher' in error_msg:
                print(f"数据库迁移未执行，错误: {error_msg}")
                db.session.rollback()
                return jsonify({
                    'error': '数据库迁移未执行',
                    'detail': '请执行数据库迁移脚本添加ai_reply和forwarded_to_teacher字段',
                    'migration_script': 'psychological_platform/database/migrate_add_new_fields_simple.sql'
                }), 500
            else:
                raise  # 其他错误继续抛出
        
        # 生成AI回复
        ai_reply = None
        if emotion_name:
            try:
                print(f"开始生成AI回复，情绪类型: {emotion_name}, 内容长度: {len(content)}")
                # 检查ai_service是否已初始化
                if ai_service is None:
                    print("警告：AI服务未初始化，跳过AI回复生成")
                else:
                    ai_reply = ai_service.generate_ai_reply(emotion_name, content)
                    print(f"AI服务返回结果: {ai_reply[:100] if ai_reply else 'None'}...")
                    if ai_reply and ai_reply.strip():
                        # 检查字段是否存在，如果不存在则跳过
                        if hasattr(question, 'ai_reply'):
                            question.ai_reply = ai_reply.strip()
                            print(f"AI回复生成成功，长度: {len(ai_reply)}")
                        else:
                            print("警告：数据库表questions中不存在ai_reply字段，请执行迁移脚本")
                    else:
                        print("警告：AI回复生成失败或返回空，返回None")
                        ai_reply = None  # 确保是None而不是空字符串
            except Exception as e:
                print(f"AI回复生成异常: {e}")
                import traceback
                traceback.print_exc()
                # AI回复失败不影响问题提交，继续执行
                ai_reply = None
        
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
            'question': question.to_dict(),
            'ai_reply': ai_reply  # 返回AI回复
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
            # 如果status=pending，只返回forwarded_to_teacher=true的问题
            if status == 'pending':
                query = query.filter_by(status=status, forwarded_to_teacher=True)
            else:
                query = query.filter_by(status=status)
    
    questions = query.order_by(Question.created_at.desc()).all()
    
    result = []
    for q in questions:
        # 解密内容
        decrypted_content = encryption.encryption_service.decrypt(q.content_encrypted)
        question_data = q.to_dict(include_content=True, decrypted_content=decrypted_content)
        
        # 添加回复信息（仅基本信息，不包含内容）
        if q.replies:
            question_data['replies'] = [{
                'id': reply.id,
                'created_at': reply.created_at.isoformat() if reply.created_at else None
            } for reply in q.replies]
        
        result.append(question_data)
    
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
    
    # 调试信息
    print(f"教师回复请求 - 用户ID: {current_user_id}, 角色: {claims.get('role')}, 所有claims: {claims}")
    
    # 检查角色
    user_role = claims.get('role')
    if user_role != 'teacher':
        # 如果JWT中没有role，尝试从数据库查询
        user = User.query.get(current_user_id)
        if user and user.role == 'teacher':
            print(f"警告：JWT中缺少role字段，但从数据库查询到用户角色为teacher")
            # 允许继续，但建议用户重新登录以更新token
        else:
            print(f"错误：用户{current_user_id}的角色是{user_role}，不是teacher")
            return jsonify({'error': '只有教师可以回复问题', 'debug': {'user_role': user_role, 'user_id': current_user_id}}), 403
    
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

@socketio.on('student_self_resolved')
def handle_student_self_resolved(data):
    """处理学生自助解决事件"""
    question_id = data.get('question_id')
    if question_id:
        # 通知所有教师
        socketio.emit('student_self_resolved', {
            'question_id': question_id
        }, room='teachers')

# ==================== 问题转发相关 ====================

@app.route('/api/questions/<int:question_id>/forward', methods=['POST'])
@jwt_required()
def forward_to_teacher(question_id):
    """将问题匿名转发给教师"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    if claims.get('role') != 'student':
        return jsonify({'error': '只有学生可以转发问题'}), 403
    
    question = Question.query.get_or_404(question_id)
    
    # 权限检查：只能转发自己的问题
    if question.student_id != current_user_id:
        return jsonify({'error': '无权转发此问题'}), 403
    
    # 标记为已转发（检查字段是否存在）
    if hasattr(question, 'forwarded_to_teacher'):
        question.forwarded_to_teacher = True
    else:
        print("警告：数据库表questions中不存在forwarded_to_teacher字段，请执行迁移脚本")
    if question.status == 'pending':
        question.status = 'pending'  # 保持pending状态，等待教师回复
    
    db.session.commit()
    
    # 通过WebSocket通知教师
    try:
        question_data = question.to_dict()
        socketio.emit('forwarded_question', question_data, room='teachers')
    except Exception as e:
        print(f"WebSocket通知失败: {e}")
    
    return jsonify({
        'message': '问题已转发给教师',
        'question': question.to_dict()
    }), 200

@app.route('/api/questions/<int:question_id>/self_resolve', methods=['POST'])
@jwt_required()
def student_self_resolve(question_id):
    """学生标记问题为已自助解决"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    if claims.get('role') != 'student':
        return jsonify({'error': '只有学生可以执行该操作'}), 403
    
    question = Question.query.get_or_404(question_id)
    
    # 权限检查：只能操作自己的问题
    if question.student_id != current_user_id:
        return jsonify({'error': '无权操作此问题'}), 403
    
    # 标记为已闭环
    question.status = 'closed'
    # 清除转发标记（因为学生自行解决了）
    if hasattr(question, 'forwarded_to_teacher'):
        question.forwarded_to_teacher = False
    
    db.session.commit()
    
    return jsonify({
        'message': '问题已标记为学生自助解决',
        'question': question.to_dict()
    }), 200

# ==================== 预约相关 ====================

@app.route('/api/appointments', methods=['POST'])
@jwt_required()
def create_appointment():
    """创建预约"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    if claims.get('role') != 'student':
        return jsonify({'error': '只有学生可以创建预约'}), 403
    
    data = request.get_json()
    real_name = data.get('real_name')
    appointment_time = data.get('appointment_time')
    question_id = data.get('question_id')  # 可选，关联的问题ID
    
    if not real_name or not appointment_time:
        return jsonify({'error': '真实姓名和预约时段不能为空'}), 400
    
    # 验证问题是否存在（如果提供了question_id）
    if question_id:
        question = Question.query.get(question_id)
        if not question or question.student_id != current_user_id:
            return jsonify({'error': '问题不存在或无权访问'}), 403
    
    appointment = Appointment(
        student_id=current_user_id,
        question_id=question_id,
        real_name=real_name,
        appointment_time=appointment_time,
        status='pending'
    )
    
    db.session.add(appointment)
    db.session.commit()
    
    # 通过WebSocket通知教师
    try:
        appointment_data = appointment.to_dict()
        socketio.emit('new_appointment', appointment_data, room='teachers')
    except Exception as e:
        print(f"WebSocket通知失败: {e}")
    
    return jsonify({
        'message': '预约创建成功',
        'appointment': appointment.to_dict()
    }), 201

@app.route('/api/appointments', methods=['GET'])
@jwt_required()
def get_appointments():
    """获取预约列表"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')
    
    status = request.args.get('status')
    
    query = Appointment.query
    
    if role == 'student':
        # 学生只能看自己的预约
        query = query.filter_by(student_id=current_user_id)
    elif role == 'teacher':
        # 教师可以看所有预约
        if status:
            query = query.filter_by(status=status)
    
    appointments = query.order_by(Appointment.created_at.desc()).all()
    
    return jsonify([apt.to_dict() for apt in appointments]), 200

@app.route('/api/appointments/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_appointment(appointment_id):
    """获取单个预约详情"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')
    
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # 权限检查
    if role == 'student':
        # 学生只能看自己的预约
        if appointment.student_id != current_user_id:
            return jsonify({'error': '无权访问此预约'}), 403
    # 教师可以看所有预约，无需额外检查
    
    return jsonify(appointment.to_dict()), 200

@app.route('/api/appointments/<int:appointment_id>', methods=['PUT'])
@jwt_required()
def update_appointment(appointment_id):
    """更新预约状态（教师操作）"""
    claims = get_jwt()
    
    if claims.get('role') != 'teacher':
        return jsonify({'error': '只有教师可以更新预约状态'}), 403
    
    appointment = Appointment.query.get_or_404(appointment_id)
    
    data = request.get_json()
    status = data.get('status')
    cancel_reason = data.get('cancel_reason')
    
    if status:
        appointment.status = status
        if status == 'cancelled' and cancel_reason:
            appointment.cancel_reason = cancel_reason
    
    db.session.commit()
    
    # 通过WebSocket通知学生
    try:
        appointment_data = appointment.to_dict()
        socketio.emit('appointment_updated', appointment_data, room=f'student_{appointment.student_id}')
    except Exception as e:
        print(f"WebSocket通知失败: {e}")
    
    return jsonify(appointment.to_dict()), 200

# ==================== 数据统计相关 ====================

@app.route('/api/dashboard/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    """获取数据看板统计"""
    claims = get_jwt()
    
    if claims.get('role') != 'teacher':
        return jsonify({'error': '只有教师可以查看统计数据'}), 403
    
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    # 1. 高频问题TOP3
    top_categories = db.session.query(
        Category.name,
        func.count(Question.id).label('count')
    ).join(Question).group_by(Category.id).order_by(func.count(Question.id).desc()).limit(3).all()
    
    top_questions_data = {
        'labels': [cat[0] for cat in top_categories],
        'data': [cat[1] for cat in top_categories]
    }
    
    # 2. 咨询次数统计（最近4周）
    four_weeks_ago = datetime.utcnow() - timedelta(weeks=4)
    weekly_stats = []
    for week in range(4):
        week_start = four_weeks_ago + timedelta(weeks=week)
        week_end = week_start + timedelta(weeks=1)
        count = Question.query.filter(
            Question.created_at >= week_start,
            Question.created_at < week_end
        ).count()
        weekly_stats.append({
            'week': f'第{week+1}周',
            'count': count
        })
    
    # 3. 高频咨询学生（实名，按咨询次数排序）
    # 统计预约时输入的姓名及其对应的咨询次数
    student_stats = db.session.query(
        Appointment.real_name,
        func.count(Appointment.id).label('count')
    ).filter(
        Appointment.real_name.isnot(None),
        Appointment.real_name != ''
    ).group_by(Appointment.real_name).order_by(func.count(Appointment.id).desc()).limit(3).all()
    
    student_data = {
        'labels': [stat[0] for stat in student_stats] if student_stats else ['暂无数据'],
        'data': [stat[1] for stat in student_stats] if student_stats else [0]
    }
    
    # 4. 心理课主题建议（基于高频问题）
    topic_suggestions = []
    if top_categories:
        topic_map = {
            '学业压力': '学业压力管理方法',
            '学习压力': '学业压力管理方法',
            '人际矛盾': '人际沟通与冲突调节',
            '人际关系': '人际沟通与冲突调节',
            '家庭困扰': '家庭沟通与情感支持',
            '情感困扰': '家庭沟通与情感支持',
            '情绪低落': '情绪管理与自我调节',
            '焦虑抑郁': '情绪管理与自我调节',
            '自我认同': '自我认同与价值感建立',
            '自我认知': '自我认同与价值感建立',
            '其他': '心理健康基础知识'
        }
        for i, (cat_name, _) in enumerate(top_categories[:3], 1):
            topic_suggestions.append({
                'rank': i,
                'topic': topic_map.get(cat_name, '心理健康主题')
            })
    
    return jsonify({
        'top_questions': top_questions_data,
        'weekly_stats': weekly_stats,
        'student_stats': student_data,
        'topic_suggestions': topic_suggestions
    }), 200

@app.route('/api/dashboard/weekly-summary', methods=['POST'])
@jwt_required()
def generate_weekly_summary():
    """生成本周心理问题总结报告"""
    claims = get_jwt()
    
    if claims.get('role') != 'teacher':
        return jsonify({'error': '只有教师可以生成总结报告'}), 403
    
    from datetime import datetime, timedelta
    
    # 获取本周的问题（最近7天）
    week_start = datetime.utcnow() - timedelta(days=7)
    questions = Question.query.filter(
        Question.created_at >= week_start
    ).order_by(Question.created_at.desc()).all()
    
    # 转换为字典格式，包含问题、AI预回答、老师回复
    questions_data = []
    for q in questions:
        # 获取问题内容（解密）
        decrypted_content = encryption.encryption_service.decrypt(q.content_encrypted) if q.content_encrypted else ''
        
        # 获取AI预回答
        ai_reply = q.ai_reply or '暂无AI预回答'
        
        # 获取老师回复（所有回复）
        teacher_replies = []
        for reply in q.replies:
            decrypted_reply = encryption.encryption_service.decrypt(reply.content_encrypted) if reply.content_encrypted else ''
            if decrypted_reply:
                teacher_replies.append(decrypted_reply)
        
        questions_data.append({
            'category_name': q.category.name if q.category else '其他',
            'content': decrypted_content,
            'ai_reply': ai_reply,
            'teacher_replies': teacher_replies
        })
    
    # 如果超过10条，只取前10条
    if len(questions_data) > 10:
        questions_data = questions_data[:10]
    
    # 调用AI服务生成总结报告
    result = ai_service.generate_weekly_summary_with_suggestions(questions_data)
    
    if not result:
        return jsonify({'error': '生成总结报告失败'}), 500
    
    # 将结果存储到session中（简单实现，实际可以使用数据库）
    session['weekly_summary'] = result
    session.permanent = True
    
    return jsonify({
        'summary': result['summary'],
        'suggestions': result['suggestions']
    }), 200

@app.route('/api/dashboard/weekly-summary', methods=['GET'])
@jwt_required()
def get_weekly_summary():
    """获取已保存的本周总结报告"""
    claims = get_jwt()
    
    if claims.get('role') != 'teacher':
        return jsonify({'error': '只有教师可以查看总结报告'}), 403
    
    result = session.get('weekly_summary')
    
    if not result:
        return jsonify({'error': '暂无总结报告，请先生成'}), 404
    
    return jsonify({
        'summary': result['summary'],
        'suggestions': result['suggestions']
    }), 200

@app.route('/api/notifications', methods=['GET'])
@jwt_required()
def get_notifications():
    """获取用户消息列表"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')
    
    notifications = []
    
    if role == 'student':
        # 学生端消息：1. 收到老师的文字回复 2. 老师同意/取消了预约
        from datetime import datetime, timedelta
        
        # 1. 获取有教师回复的问题（最近30天）
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        questions_with_replies = Question.query.filter(
            Question.student_id == current_user_id,
            Question.created_at >= thirty_days_ago
        ).join(Reply).distinct().all()
        
        for question in questions_with_replies:
            latest_reply = Reply.query.filter_by(question_id=question.id).order_by(Reply.created_at.desc()).first()
            if latest_reply:
                decrypted_content = encryption.encryption_service.decrypt(latest_reply.content_encrypted)
                notifications.append({
                    'id': f'reply_{question.id}_{latest_reply.id}',
                    'type': 'teacher_reply',
                    'title': '收到教师回复',
                    'content': f'教师已回复你关于"{question.category_name or "心理困扰"}"的问题，点击查看详情',
                    'time': latest_reply.created_at.isoformat(),
                    'question_id': question.id,
                    'reply_id': latest_reply.id
                })
        
        # 2. 获取预约状态变更（最近30天）
        appointments = Appointment.query.filter(
            Appointment.student_id == current_user_id,
            Appointment.created_at >= thirty_days_ago
        ).order_by(Appointment.created_at.desc()).all()
        
        for apt in appointments:
            if apt.status == 'confirmed':
                notifications.append({
                    'id': f'appointment_confirmed_{apt.id}',
                    'type': 'appointment_confirmed',
                    'title': '预约已确认',
                    'content': f'你的预约 "{apt.appointment_time}" 已被教师确认，请按时前往',
                    'time': apt.updated_at.isoformat() if apt.updated_at else apt.created_at.isoformat(),
                    'appointment_id': apt.id
                })
            elif apt.status == 'cancelled':
                notifications.append({
                    'id': f'appointment_cancelled_{apt.id}',
                    'type': 'appointment_cancelled',
                    'title': '预约已取消',
                    'content': f'你的预约 "{apt.appointment_time}" 已被取消，如有需要可重新预约',
                    'time': apt.updated_at.isoformat() if apt.updated_at else apt.created_at.isoformat(),
                    'appointment_id': apt.id
                })
    
    elif role == 'teacher':
        # 教师端消息：1. 学生通过AI自行疗愈 2. 学生发起了线下预约 3. 学生提交了线上信息
        from datetime import datetime, timedelta
        
        # 1. 学生通过AI自行疗愈（self_resolved）
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        self_resolved_questions = Question.query.filter(
            Question.self_resolved == True,
            Question.created_at >= thirty_days_ago
        ).order_by(Question.updated_at.desc()).all()
        
        for question in self_resolved_questions:
            notifications.append({
                'id': f'self_resolved_{question.id}',
                'type': 'student_self_resolved',
                'title': '学生自行疗愈',
                'content': f'有学生通过AI预回答自行解决了关于"{question.category_name or "心理困扰"}"的问题，为你点赞！',
                'time': question.updated_at.isoformat() if question.updated_at else question.created_at.isoformat(),
                'question_id': question.id
            })
        
        # 2. 学生发起了线下预约（pending状态）
        pending_appointments = Appointment.query.filter(
            Appointment.status == 'pending',
            Appointment.created_at >= thirty_days_ago
        ).order_by(Appointment.created_at.desc()).all()
        
        for apt in pending_appointments:
            notifications.append({
                'id': f'appointment_pending_{apt.id}',
                'type': 'appointment_pending',
                'title': '新预约待确认',
                'content': f'学生 "{apt.real_name or "匿名"}" 发起了线下预约，时间：{apt.appointment_time}，请及时确认',
                'time': apt.created_at.isoformat(),
                'appointment_id': apt.id
            })
        
        # 3. 学生提交了线上信息，等待回复（forwarded_to_teacher且无回复）
        from sqlalchemy import and_
        pending_questions = Question.query.filter(
            and_(
                Question.forwarded_to_teacher == True,
                Question.created_at >= thirty_days_ago,
                ~Question.id.in_(db.session.query(Reply.question_id).distinct())
            )
        ).order_by(Question.created_at.desc()).all()
        
        for question in pending_questions:
            notifications.append({
                'id': f'question_pending_{question.id}',
                'type': 'question_pending',
                'title': '新问题待回复',
                'content': f'学生提交了关于"{question.category_name or "心理困扰"}"的问题，已转发给你，等待你的回复',
                'time': question.created_at.isoformat(),
                'question_id': question.id
            })
    
    # 按时间倒序排序
    notifications.sort(key=lambda x: x['time'], reverse=True)
    
    return jsonify({
        'notifications': notifications
    }), 200

# ==================== 初始化数据库 ====================

def init_database():
    """初始化数据库表和数据"""
    db.create_all()
    
    # 插入默认分类（如果不存在）
    if Category.query.count() == 0:
        canonical_categories = [
            ('学业压力', '关于学习与考试带来的压力调节'),
            ('人际矛盾', '关于同学、朋友、家庭等人际冲突与沟通'),
            ('家庭困扰', '关于家庭关系、成长环境带来的困扰'),
            ('情绪低落', '关于情绪波动、低落与压力释放'),
            ('自我认同', '关于自我价值、身份认同与成长'),
            ('其他', '暂未归类的心理困扰或多维度问题')
        ]
        for name, description in canonical_categories:
            existing = Category.query.filter_by(name=name).first()
            if not existing:
                db.session.add(Category(name=name, description=description))
        db.session.commit()
        print("数据库初始化完成，已创建/补全默认分类")
    
    # 确保默认教师账号存在（如果不存在则创建）
    import bcrypt
    teacher = User.query.filter_by(username='teacher1').first()
    if not teacher:
        password_hash = bcrypt.hashpw('123456'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        teacher = User(
            username='teacher1',
            password_hash=password_hash,
            role='teacher',
            real_name='教师',
            email='teacher@example.com'
        )
        db.session.add(teacher)
        db.session.commit()
        print("已创建默认教师账号: teacher1/123456")
    else:
        # 如果账号存在但密码不对，更新密码
        if not bcrypt.checkpw('123456'.encode('utf-8'), teacher.password_hash.encode('utf-8')):
            teacher.password_hash = bcrypt.hashpw('123456'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            db.session.commit()
            print("已更新默认教师账号密码: teacher1/123456")
    
    # 确保默认学生账号存在（如果不存在则创建）
    student = User.query.filter_by(username='student1').first()
    if not student:
        password_hash = bcrypt.hashpw('123456'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        student = User(
            username='student1',
            password_hash=password_hash,
            role='student',
            real_name='学生',
            email='student@example.com'
        )
        db.session.add(student)
        db.session.commit()
        print("已创建默认学生账号: student1/123456")
    else:
        # 如果账号存在但密码不对，更新密码
        if not bcrypt.checkpw('123456'.encode('utf-8'), student.password_hash.encode('utf-8')):
            student.password_hash = bcrypt.hashpw('123456'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            db.session.commit()
            print("已更新默认学生账号密码: student1/123456")

# ==================== 启动应用 ====================

if __name__ == '__main__':
    with app.app_context():
        init_database()
    socketio.run(app, host=app.config['HOST'], port=app.config['PORT'], debug=True)

