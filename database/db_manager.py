"""
数据库管理程序后端
提供实时查看和增删改查功能
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# 添加父目录到路径，以便导入backend模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from config import Config
from models import db, User, Category, Question, Reply, Appointment
from encryption import init_encryption
import encryption

app = Flask(__name__)
app.config.from_object(Config)

# 初始化数据库
db.init_app(app)

# 启用CORS
CORS(app, resources={r"/*": {"origins": "*"}})

# 初始化加密模块
with app.app_context():
    encryption_key = app.config.get('ENCRYPTION_KEY')
    if encryption_key:
        init_encryption(encryption_key)
    else:
        print("警告: ENCRYPTION_KEY未配置，加密功能可能无法正常工作")

# 包装加密解密函数以便使用
def encrypt_data(plaintext):
    """加密数据"""
    if not encryption.encryption_service:
        raise RuntimeError("加密服务未初始化")
    return encryption.encryption_service.encrypt(plaintext)

def decrypt_data(ciphertext):
    """解密数据"""
    if not encryption.encryption_service:
        raise RuntimeError("加密服务未初始化")
    return encryption.encryption_service.decrypt(ciphertext)


def get_table_stats():
    """获取各表的统计信息"""
    with app.app_context():
        return {
            'users': User.query.count(),
            'categories': Category.query.count(),
            'questions': Question.query.count(),
            'replies': Reply.query.count(),
            'appointments': Appointment.query.count()
        }


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取数据库统计信息"""
    try:
        stats = get_table_stats()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>', methods=['GET'])
def get_table_data(table_name):
    """获取指定表的所有数据"""
    try:
        with app.app_context():
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 50, type=int)
            search = request.args.get('search', '')
            
            if table_name == 'users':
                query = User.query
                if search:
                    query = query.filter(
                        db.or_(
                            User.username.like(f'%{search}%'),
                            User.real_name.like(f'%{search}%'),
                            User.email.like(f'%{search}%')
                        )
                    )
                items = query.order_by(User.id.desc()).paginate(
                    page=page, per_page=per_page, error_out=False
                )
                data = [item.to_dict() for item in items.items]
                
            elif table_name == 'categories':
                query = Category.query
                if search:
                    query = query.filter(
                        db.or_(
                            Category.name.like(f'%{search}%'),
                            Category.description.like(f'%{search}%')
                        )
                    )
                items = query.order_by(Category.id.desc()).paginate(
                    page=page, per_page=per_page, error_out=False
                )
                data = [item.to_dict() for item in items.items]
                
            elif table_name == 'questions':
                query = Question.query
                if search:
                    # 搜索时可能需要解密内容，这里先简单搜索
                    query = query.join(Category).filter(
                        Category.name.like(f'%{search}%')
                    )
                items = query.order_by(Question.id.desc()).paginate(
                    page=page, per_page=per_page, error_out=False
                )
                data = []
                for item in items.items:
                    item_dict = item.to_dict()
                    # 尝试解密内容
                    try:
                        if encryption.encryption_service:
                            decrypted = encryption.encryption_service.decrypt(item.content_encrypted)
                            item_dict['content'] = decrypted
                        else:
                            item_dict['content'] = '[加密服务未初始化]'
                    except:
                        item_dict['content'] = '[加密内容，无法解密]'
                    data.append(item_dict)
                    
            elif table_name == 'replies':
                query = Reply.query
                if search:
                    query = query.join(Question).join(Category).filter(
                        Category.name.like(f'%{search}%')
                    )
                items = query.order_by(Reply.id.desc()).paginate(
                    page=page, per_page=per_page, error_out=False
                )
                data = []
                for item in items.items:
                    item_dict = item.to_dict()
                    # 尝试解密内容
                    try:
                        if encryption.encryption_service:
                            decrypted = encryption.encryption_service.decrypt(item.content_encrypted)
                            item_dict['content'] = decrypted
                        else:
                            item_dict['content'] = '[加密服务未初始化]'
                    except:
                        item_dict['content'] = '[加密内容，无法解密]'
                    data.append(item_dict)
                    
            elif table_name == 'appointments':
                query = Appointment.query
                if search:
                    query = query.filter(
                        db.or_(
                            Appointment.real_name.like(f'%{search}%'),
                            Appointment.appointment_time.like(f'%{search}%'),
                            Appointment.status.like(f'%{search}%')
                        )
                    )
                items = query.order_by(Appointment.id.desc()).paginate(
                    page=page, per_page=per_page, error_out=False
                )
                data = [item.to_dict() for item in items.items]
                
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
            
            return jsonify({
                'success': True,
                'data': data,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': items.total,
                    'pages': items.pages
                }
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/<int:item_id>', methods=['GET'])
def get_item(table_name, item_id):
    """获取单个数据项"""
    try:
        with app.app_context():
            if table_name == 'users':
                item = User.query.get_or_404(item_id)
                return jsonify({'success': True, 'data': item.to_dict()})
            elif table_name == 'categories':
                item = Category.query.get_or_404(item_id)
                return jsonify({'success': True, 'data': item.to_dict()})
            elif table_name == 'questions':
                item = Question.query.get_or_404(item_id)
                data = item.to_dict()
                try:
                    if encryption.encryption_service:
                        decrypted = encryption.encryption_service.decrypt(item.content_encrypted)
                        data['content'] = decrypted
                    else:
                        data['content'] = '[加密服务未初始化]'
                except:
                    data['content'] = '[加密内容，无法解密]'
                return jsonify({'success': True, 'data': data})
            elif table_name == 'replies':
                item = Reply.query.get_or_404(item_id)
                data = item.to_dict()
                try:
                    if encryption.encryption_service:
                        decrypted = encryption.encryption_service.decrypt(item.content_encrypted)
                        data['content'] = decrypted
                    else:
                        data['content'] = '[加密服务未初始化]'
                except:
                    data['content'] = '[加密内容，无法解密]'
                return jsonify({'success': True, 'data': data})
            elif table_name == 'appointments':
                item = Appointment.query.get_or_404(item_id)
                return jsonify({'success': True, 'data': item.to_dict()})
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>', methods=['POST'])
def create_item(table_name):
    """创建新数据项"""
    try:
        with app.app_context():
            data = request.get_json()
            
            if table_name == 'users':
                # 验证必需字段
                if not data.get('username') or not data.get('password_hash') or not data.get('role'):
                    return jsonify({'success': False, 'error': '缺少必需字段'}), 400
                
                # 检查用户名是否已存在
                if User.query.filter_by(username=data['username']).first():
                    return jsonify({'success': False, 'error': '用户名已存在'}), 400
                
                user = User(
                    username=data['username'],
                    password_hash=data['password_hash'],
                    role=data['role'],
                    real_name=data.get('real_name'),
                    email=data.get('email')
                )
                db.session.add(user)
                db.session.commit()
                return jsonify({'success': True, 'data': user.to_dict()})
                
            elif table_name == 'categories':
                if not data.get('name'):
                    return jsonify({'success': False, 'error': '缺少必需字段: name'}), 400
                
                if Category.query.filter_by(name=data['name']).first():
                    return jsonify({'success': False, 'error': '分类名称已存在'}), 400
                
                category = Category(
                    name=data['name'],
                    description=data.get('description')
                )
                db.session.add(category)
                db.session.commit()
                return jsonify({'success': True, 'data': category.to_dict()})
                
            elif table_name == 'questions':
                if not data.get('student_id') or not data.get('category_id') or not data.get('content'):
                    return jsonify({'success': False, 'error': '缺少必需字段'}), 400
                
                if not encryption.encryption_service:
                    return jsonify({'success': False, 'error': '加密服务未初始化'}), 500
                encrypted_content = encryption.encryption_service.encrypt(data['content'])
                
                question = Question(
                    student_id=data['student_id'],
                    category_id=data['category_id'],
                    content_encrypted=encrypted_content,
                    ai_reply=data.get('ai_reply'),
                    forwarded_to_teacher=data.get('forwarded_to_teacher', False),
                    status=data.get('status', 'pending')
                )
                db.session.add(question)
                db.session.commit()
                return jsonify({'success': True, 'data': question.to_dict()})
                
            elif table_name == 'replies':
                if not data.get('question_id') or not data.get('teacher_id') or not data.get('content'):
                    return jsonify({'success': False, 'error': '缺少必需字段'}), 400
                
                if not encryption.encryption_service:
                    return jsonify({'success': False, 'error': '加密服务未初始化'}), 500
                encrypted_content = encryption.encryption_service.encrypt(data['content'])
                
                reply = Reply(
                    question_id=data['question_id'],
                    teacher_id=data['teacher_id'],
                    content_encrypted=encrypted_content
                )
                db.session.add(reply)
                db.session.commit()
                return jsonify({'success': True, 'data': reply.to_dict()})
                
            elif table_name == 'appointments':
                if not data.get('student_id') or not data.get('real_name') or not data.get('appointment_time'):
                    return jsonify({'success': False, 'error': '缺少必需字段'}), 400
                
                appointment = Appointment(
                    student_id=data['student_id'],
                    question_id=data.get('question_id'),
                    real_name=data['real_name'],
                    appointment_time=data['appointment_time'],
                    status=data.get('status', 'pending'),
                    cancel_reason=data.get('cancel_reason')
                )
                db.session.add(appointment)
                db.session.commit()
                return jsonify({'success': True, 'data': appointment.to_dict()})
                
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/<int:item_id>', methods=['PUT'])
def update_item(table_name, item_id):
    """更新数据项"""
    try:
        with app.app_context():
            data = request.get_json()
            
            if table_name == 'users':
                user = User.query.get_or_404(item_id)
                if 'username' in data:
                    if User.query.filter(User.username == data['username'], User.id != item_id).first():
                        return jsonify({'success': False, 'error': '用户名已存在'}), 400
                    user.username = data['username']
                if 'password_hash' in data:
                    user.password_hash = data['password_hash']
                if 'role' in data:
                    user.role = data['role']
                if 'real_name' in data:
                    user.real_name = data['real_name']
                if 'email' in data:
                    user.email = data['email']
                db.session.commit()
                return jsonify({'success': True, 'data': user.to_dict()})
                
            elif table_name == 'categories':
                category = Category.query.get_or_404(item_id)
                if 'name' in data:
                    if Category.query.filter(Category.name == data['name'], Category.id != item_id).first():
                        return jsonify({'success': False, 'error': '分类名称已存在'}), 400
                    category.name = data['name']
                if 'description' in data:
                    category.description = data['description']
                db.session.commit()
                return jsonify({'success': True, 'data': category.to_dict()})
                
            elif table_name == 'questions':
                question = Question.query.get_or_404(item_id)
                if 'student_id' in data:
                    question.student_id = data['student_id']
                if 'category_id' in data:
                    question.category_id = data['category_id']
                if 'content' in data:
                    if not encryption.encryption_service:
                        return jsonify({'success': False, 'error': '加密服务未初始化'}), 500
                    question.content_encrypted = encryption.encryption_service.encrypt(data['content'])
                if 'ai_reply' in data:
                    question.ai_reply = data['ai_reply']
                if 'forwarded_to_teacher' in data:
                    question.forwarded_to_teacher = data['forwarded_to_teacher']
                if 'status' in data:
                    question.status = data['status']
                db.session.commit()
                return jsonify({'success': True, 'data': question.to_dict()})
                
            elif table_name == 'replies':
                reply = Reply.query.get_or_404(item_id)
                if 'question_id' in data:
                    reply.question_id = data['question_id']
                if 'teacher_id' in data:
                    reply.teacher_id = data['teacher_id']
                if 'content' in data:
                    if not encryption.encryption_service:
                        return jsonify({'success': False, 'error': '加密服务未初始化'}), 500
                    reply.content_encrypted = encryption.encryption_service.encrypt(data['content'])
                db.session.commit()
                return jsonify({'success': True, 'data': reply.to_dict()})
                
            elif table_name == 'appointments':
                appointment = Appointment.query.get_or_404(item_id)
                if 'student_id' in data:
                    appointment.student_id = data['student_id']
                if 'question_id' in data:
                    appointment.question_id = data['question_id']
                if 'real_name' in data:
                    appointment.real_name = data['real_name']
                if 'appointment_time' in data:
                    appointment.appointment_time = data['appointment_time']
                if 'status' in data:
                    appointment.status = data['status']
                if 'cancel_reason' in data:
                    appointment.cancel_reason = data['cancel_reason']
                db.session.commit()
                return jsonify({'success': True, 'data': appointment.to_dict()})
                
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/<int:item_id>', methods=['DELETE'])
def delete_item(table_name, item_id):
    """删除数据项"""
    try:
        with app.app_context():
            if table_name == 'users':
                user = User.query.get_or_404(item_id)
                db.session.delete(user)
            elif table_name == 'categories':
                category = Category.query.get_or_404(item_id)
                db.session.delete(category)
            elif table_name == 'questions':
                question = Question.query.get_or_404(item_id)
                db.session.delete(question)
            elif table_name == 'replies':
                reply = Reply.query.get_or_404(item_id)
                db.session.delete(reply)
            elif table_name == 'appointments':
                appointment = Appointment.query.get_or_404(item_id)
                db.session.delete(appointment)
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
            
            db.session.commit()
            return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/options/<table_name>', methods=['GET'])
def get_options(table_name):
    """获取下拉选项数据"""
    try:
        with app.app_context():
            if table_name == 'users':
                users = User.query.all()
                return jsonify({
                    'success': True,
                    'data': [{'id': u.id, 'name': f"{u.username} ({u.real_name or '无姓名'})"} for u in users]
                })
            elif table_name == 'categories':
                categories = Category.query.all()
                return jsonify({
                    'success': True,
                    'data': [{'id': c.id, 'name': c.name} for c in categories]
                })
            elif table_name == 'questions':
                questions = Question.query.all()
                return jsonify({
                    'success': True,
                    'data': [{'id': q.id, 'name': f"问题#{q.id} (学生ID: {q.student_id})"} for q in questions]
                })
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/batch', methods=['POST'])
def batch_delete(table_name):
    """批量删除数据项"""
    try:
        with app.app_context():
            data = request.get_json()
            ids = data.get('ids', [])
            
            if not ids or not isinstance(ids, list):
                return jsonify({'success': False, 'error': '请提供要删除的ID列表'}), 400
            
            deleted_count = 0
            
            if table_name == 'users':
                deleted_count = User.query.filter(User.id.in_(ids)).delete(synchronize_session=False)
            elif table_name == 'categories':
                deleted_count = Category.query.filter(Category.id.in_(ids)).delete(synchronize_session=False)
            elif table_name == 'questions':
                deleted_count = Question.query.filter(Question.id.in_(ids)).delete(synchronize_session=False)
            elif table_name == 'replies':
                deleted_count = Reply.query.filter(Reply.id.in_(ids)).delete(synchronize_session=False)
            elif table_name == 'appointments':
                deleted_count = Appointment.query.filter(Appointment.id.in_(ids)).delete(synchronize_session=False)
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
            
            db.session.commit()
            return jsonify({'success': True, 'message': f'成功删除 {deleted_count} 条记录'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/clear', methods=['POST'])
def clear_table(table_name):
    """一键清除表的所有数据"""
    try:
        with app.app_context():
            # 确认参数
            data = request.get_json()
            confirm = data.get('confirm', False)
            
            if not confirm:
                return jsonify({'success': False, 'error': '需要确认参数'}), 400
            
            deleted_count = 0
            
            if table_name == 'users':
                deleted_count = User.query.delete()
            elif table_name == 'categories':
                deleted_count = Category.query.delete()
            elif table_name == 'questions':
                deleted_count = Question.query.delete()
            elif table_name == 'replies':
                deleted_count = Reply.query.delete()
            elif table_name == 'appointments':
                deleted_count = Appointment.query.delete()
            else:
                return jsonify({'success': False, 'error': f'未知的表名: {table_name}'}), 400
            
            db.session.commit()
            return jsonify({'success': True, 'message': f'成功清除 {deleted_count} 条记录'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/<table_name>/batch-update', methods=['POST'])
def batch_update(table_name):
    """批量更新数据项"""
    try:
        with app.app_context():
            data = request.get_json()
            ids = data.get('ids', [])
            update_data = data.get('data', {})
            
            if not ids or not isinstance(ids, list):
                return jsonify({'success': False, 'error': '请提供要更新的ID列表'}), 400
            
            if not update_data:
                return jsonify({'success': False, 'error': '请提供要更新的数据'}), 400
            
            updated_count = 0
            
            if table_name == 'users':
                items = User.query.filter(User.id.in_(ids)).all()
                for item in items:
                    if 'role' in update_data:
                        item.role = update_data['role']
                    if 'real_name' in update_data:
                        item.real_name = update_data['real_name']
                    if 'email' in update_data:
                        item.email = update_data['email']
                updated_count = len(items)
                
            elif table_name == 'categories':
                items = Category.query.filter(Category.id.in_(ids)).all()
                for item in items:
                    if 'description' in update_data:
                        item.description = update_data['description']
                updated_count = len(items)
                
            elif table_name == 'questions':
                items = Question.query.filter(Question.id.in_(ids)).all()
                for item in items:
                    if 'status' in update_data:
                        item.status = update_data['status']
                    if 'forwarded_to_teacher' in update_data:
                        item.forwarded_to_teacher = update_data['forwarded_to_teacher']
                updated_count = len(items)
                
            elif table_name == 'appointments':
                items = Appointment.query.filter(Appointment.id.in_(ids)).all()
                for item in items:
                    if 'status' in update_data:
                        item.status = update_data['status']
                updated_count = len(items)
                
            else:
                return jsonify({'success': False, 'error': f'未知的表名或该表不支持批量更新: {table_name}'}), 400
            
            db.session.commit()
            return jsonify({'success': True, 'message': f'成功更新 {updated_count} 条记录'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("数据库管理程序启动中...")
    print("访问地址: http://localhost:5002")
    app.run(host='0.0.0.0', port=5002, debug=True)

