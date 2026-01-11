from .extensions import db
from flask_login import UserMixin
from datetime import datetime

# ------------------ USER ------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    profile_pic = db.Column(db.String(200), nullable=True)
    is_admin = db.Column(db.Boolean, default=False)

    # Relationships
    licenses = db.relationship("License", backref="user", lazy=True)
    likes = db.relationship("Like", backref="user", lazy=True)
    comments = db.relationship("Comment", backref="user", lazy=True)
    progress = db.relationship("Progress", backref="user", lazy=True)


# ------------------ LICENSE ------------------
class License(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    active = db.Column(db.Boolean, default=False)
    purchased_at = db.Column(db.DateTime, default=datetime.utcnow)


# ------------------ COURSE ------------------
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    is_paid = db.Column(db.Boolean, default=False)
    price = db.Column(db.Float, default=0.0)
    thumbnail = db.Column(db.String(200))  # course thumbnail
    

    # Relationships
    chapters = db.relationship("Chapter", backref="course", lazy=True, cascade="all, delete-orphan")
    lessons = db.relationship("Lesson", backref="course", lazy=True, cascade="all, delete-orphan")
    tools = db.relationship("Tool", backref="course", lazy=True, cascade="all, delete-orphan")
    likes = db.relationship("Like", backref="course", lazy=True, cascade="all, delete-orphan")
    comments = db.relationship("Comment", backref="course", lazy=True, cascade="all, delete-orphan")
    licenses = db.relationship("License", backref="course", lazy=True)
    videos = db.relationship('Video', back_populates='course', cascade='all, delete-orphan')

# ------------------ CHAPTER ------------------
class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    
    # Lessons in chapter
    lessons = db.relationship("Lesson", backref="chapter", lazy=True, cascade="all, delete-orphan")


# ------------------ LESSON ------------------
class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    video = db.Column(db.String(200), nullable=True)
    order = db.Column(db.Integer, default=0)

    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))


# ------------------ USER PROGRESS ------------------
class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    lesson_id = db.Column(db.Integer, db.ForeignKey('lesson.id'), nullable=True)
    timestamp = db.Column(db.Float, default=0)
    completed = db.Column(db.Boolean, default=False)


# ------------------ LIKE ------------------
class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))


# ------------------ COMMENT ------------------
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    text = db.Column(db.Text, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Nested replies
    replies = db.relationship(
        'Comment',
        backref=db.backref('parent', remote_side=[id]),
        lazy='dynamic',
        cascade="all, delete-orphan"
    )


# ------------------ TOOLS ------------------
class Tool(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    link = db.Column(db.String(300), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ------------------ CLASSROOM POSTS ------------------
class ClassroomPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)

    course = db.relationship('Course', back_populates='videos')
