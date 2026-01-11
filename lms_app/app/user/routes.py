from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import Course, ClassroomPost, Like, Comment, Tool, db, License, Lesson

user_bp = Blueprint('user', __name__, url_prefix='/user')


# ---------------- DASHBOARD ----------------
@user_bp.route('/dashboard')
@login_required
def dashboard():
    # Show free courses + licensed paid courses
    paid_course_ids = [lic.course_id for lic in current_user.licenses if lic.active]
    courses = Course.query.filter(
        (Course.is_paid == False) | (Course.id.in_(paid_course_ids))
    ).all()
    
    # Track courses liked by the user
    user_likes = [like.course_id for like in Like.query.filter_by(user_id=current_user.id).all()]
    
    return render_template('user/dashboard.html', courses=courses, user_likes=user_likes)


# ---------------- PROFILE ----------------
@user_bp.route('/profile')
@login_required
def profile():
    return render_template('user/profile.html', user=current_user)


# ---------------- VIEW COURSE ----------------
@user_bp.route('/course/<int:course_id>')
@login_required
def view_course(course_id):
    course = Course.query.get_or_404(course_id)

    # Check license for paid course
    if course.is_paid:
        license = License.query.filter_by(user_id=current_user.id, course_id=course_id, active=True).first()
        if not license:
            flash('You must purchase this course to access it.', 'error')
            return redirect(url_for('user.dashboard'))

    # Fetch all lessons (multiple videos)
    lessons = Lesson.query.filter_by(course_id=course_id).order_by(Lesson.order).all()

    tools = Tool.query.filter_by(course_id=course_id).all()
    
    # Check if user liked the course
    user_like = Like.query.filter_by(user_id=current_user.id, course_id=course_id).first() is not None

    # Fetch top-level comments only; replies are accessed via .replies relationship
    comments = Comment.query.filter_by(course_id=course_id, parent_id=None).order_by(Comment.created_at.desc()).all()

    return render_template(
        'user/view_course.html',
        course=course,
        lessons=lessons,
        tools=tools,
        user_like=user_like,
        comments=comments
    )


# ---------------- PURCHASE COURSE ----------------
@user_bp.route('/purchase/<int:course_id>', methods=['POST'])
@login_required
def purchase_course(course_id):
    course = Course.query.get_or_404(course_id)
    if not course.is_paid:
        flash('This course is free, no purchase needed.', 'info')
        return redirect(url_for('user.view_course', course_id=course_id))

    license = License.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if license:
        license.active = True
    else:
        license = License(user_id=current_user.id, course_id=course_id, active=True)
        db.session.add(license)
    db.session.commit()
    flash('Course purchased successfully!', 'success')
    return redirect(url_for('user.view_course', course_id=course_id))


# ---------------- LIKE COURSE ----------------
@user_bp.route('/course/<int:course_id>/like', methods=['POST'])
@login_required
def like_course(course_id):
    if not Like.query.filter_by(user_id=current_user.id, course_id=course_id).first():
        like = Like(user_id=current_user.id, course_id=course_id)
        db.session.add(like)
        db.session.commit()
    return redirect(url_for('user.view_course', course_id=course_id))


# ---------------- UNLIKE COURSE ----------------
@user_bp.route('/course/<int:course_id>/unlike', methods=['POST'])
@login_required
def unlike_course(course_id):
    like = Like.query.filter_by(user_id=current_user.id, course_id=course_id).first()
    if like:
        db.session.delete(like)
        db.session.commit()
    return redirect(url_for('user.view_course', course_id=course_id))
