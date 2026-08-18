from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

CANONICAL_CATEGORY_MAP = {
    '学业压力': '学业压力',
    '学习压力': '学业压力',
    '人际矛盾': '人际矛盾',
    '人际关系': '人际矛盾',
    '家庭困扰': '家庭困扰',
    '情感困扰': '家庭困扰',
    '情绪低落': '情绪低落',
    '焦虑抑郁': '情绪低落',
    '自我认同': '自我认同',
    '自我认知': '自我认同',
    '其他': '其他'
}

CATEGORY_NAME_ALIASES = {}
for alias, canonical in CANONICAL_CATEGORY_MAP.items():
    CATEGORY_NAME_ALIASES.setdefault(canonical, set()).add(alias)


def canonical_category_name(name: str) -> str:
    if not name:
        return '其他'
    return CANONICAL_CATEGORY_MAP.get(name, name)


class User(db.Model):
    """用户模型（学生和教师）"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('student', 'teacher'), nullable=False, index=True)
    real_name = db.Column(db.String(50))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    questions = db.relationship('Question', backref='student', lazy=True, foreign_keys='Question.student_id')
    replies = db.relationship('Reply', backref='teacher', lazy=True)
    appointments = db.relationship('Appointment', backref='student', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'real_name': self.real_name,
            'email': self.email
        }

class Category(db.Model):
    """问题分类模型"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    questions = db.relationship('Question', backref='category', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }

class Question(db.Model):
    """问题模型"""
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False, index=True)
    content_encrypted = db.Column(db.Text, nullable=False)
    ai_reply = db.Column(db.Text)  # AI生成的回复（不加密，因为AI回复是公开的）
    forwarded_to_teacher = db.Column(db.Boolean, default=False)  # 是否已转发给教师
    status = db.Column(db.Enum('pending', 'answered', 'closed'), default='pending', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    replies = db.relationship('Reply', backref='question', lazy=True, cascade='all, delete-orphan')
    appointments = db.relationship('Appointment', backref='question', lazy=True)
    
    def to_dict(self, include_content=False, decrypted_content=None):
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'category_id': self.category_id,
            'category_name': canonical_category_name(self.category.name) if self.category else None,
            'status': self.status,
            'ai_reply': self.ai_reply,
            'forwarded_to_teacher': self.forwarded_to_teacher,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'reply_count': len(self.replies)
        }
        if include_content and decrypted_content:
            data['content'] = decrypted_content
        return data

class Reply(db.Model):
    """回复模型"""
    __tablename__ = 'replies'
    
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False, index=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    content_encrypted = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_content=False, decrypted_content=None):
        data = {
            'id': self.id,
            'question_id': self.question_id,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_content and decrypted_content:
            data['content'] = decrypted_content
        return data

class Appointment(db.Model):
    """预约模型"""
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=True)
    real_name = db.Column(db.String(50), nullable=False)
    appointment_time = db.Column(db.String(50), nullable=False)  # 如"周一 14:00-14:30"
    status = db.Column(db.Enum('pending', 'confirmed', 'cancelled', 'completed'), default='pending', index=True)
    cancel_reason = db.Column(db.Text, nullable=True)  # 取消原因
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'question_id': self.question_id,
            'real_name': self.real_name,
            'appointment_time': self.appointment_time,
            'status': self.status,
            'cancel_reason': self.cancel_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }



