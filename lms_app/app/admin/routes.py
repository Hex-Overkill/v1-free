from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from flask import current_app
from ..models import Course, Tool, ClassroomPost,Video,Lesson
from ..extensions import db


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv'}
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename, allowed_exts):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_exts

# Admin dashboard
@admin_bp.route('/')
@login_required
def dashboard():
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('main.landing'))

    courses = Course.query.all()
    tools = Tool.query.all()
    posts = ClassroomPost.query.all()
    return render_template('admin/dashboard.html', courses=courses, tools=tools, posts=posts)


# Upload course page
@admin_bp.route('/upload_course', methods=['GET', 'POST'])
@login_required
def upload_course():
    if not current_user.is_admin:
        flash('Unauthorized', 'error')
        return redirect(url_for('user.dashboard'))

    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        is_paid = True if request.form.get('is_paid') == 'on' else False
        price = float(request.form.get('price') or 0)

        # Handle thumbnail
        thumbnail_file = request.files.get('thumbnail')
        thumbnail_filename = None
        if thumbnail_file and allowed_file(thumbnail_file.filename, ALLOWED_IMAGE_EXTENSIONS):
            thumbnail_filename = secure_filename(thumbnail_file.filename)
            thumbnail_path = os.path.join(current_app.root_path, 'static/uploads', thumbnail_filename)
            thumbnail_file.save(thumbnail_path)

        # Create course
        course = Course(
            title=title,
            description=description,
            is_paid=is_paid,
            price=price,
            thumbnail=thumbnail_filename
        )
        db.session.add(course)
        db.session.commit()  # Commit to generate course.id for lessons

        # Handle lessons
        lesson_titles = request.form.getlist('lesson_titles[]')
        lesson_videos = request.files.getlist('lesson_videos[]')

        for idx, (lesson_title, video_file) in enumerate(zip(lesson_titles, lesson_videos)):
            if video_file and allowed_file(video_file.filename, ALLOWED_VIDEO_EXTENSIONS):
                video_filename = secure_filename(video_file.filename)
                video_path = os.path.join(current_app.root_path, 'static/uploads', video_filename)
                video_file.save(video_path)

                lesson = Lesson(
                    title=lesson_title,
                    video=video_filename,
                    order=idx,
                    course_id=course.id
                )
                db.session.add(lesson)

        db.session.commit()
        flash('Course uploaded successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/upload_course.html')




# Upload tool
@admin_bp.route('/tools', methods=['GET','POST'])
@login_required
def tools():
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('main.landing'))

    courses = Course.query.all()

    if request.method == 'POST':
        course_id = request.form['course_id']
        title = request.form['title']
        link = request.form['link']

        tool = Tool(title=title, link=link, course_id=course_id)
        db.session.add(tool)
        db.session.commit()
        flash("Tool added to course!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/tools.html', courses=courses)



# Classroom posts
@admin_bp.route('/classroom', methods=['GET','POST'])
@login_required
def classroom():
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('main.landing'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        post = ClassroomPost(title=title, content=content)
        db.session.add(post)
        db.session.commit()
        flash("Classroom post added!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/classroom.html')

@admin_bp.route('/edit_course/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    course = Course.query.get_or_404(course_id)

    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('main.landing'))

    if request.method == 'POST':
        # Update basic info
        course.title = request.form['title']
        course.description = request.form['description']
        course.is_paid = 'is_paid' in request.form
        course.price = float(request.form.get('price', 0))

        # Update thumbnail
        thumbnail_file = request.files.get('thumbnail')
        if thumbnail_file and thumbnail_file.filename:
            filename = secure_filename(thumbnail_file.filename)
            thumbnail_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            course.thumbnail = filename

        # Add new videos
        video_files = request.files.getlist('videos')
        from ..models import Video
        for video_file in video_files:
            if video_file.filename:
                filename = secure_filename(video_file.filename)
                video_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                video = Video(filename=filename, course_id=course.id)
                db.session.add(video)

        db.session.commit()
        flash("Course updated successfully!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_course.html', course=course)

@admin_bp.route('/delete_video/<int:video_id>', methods=['POST','GET'])
@login_required
def delete_video(video_id):
    video = Video.query.get_or_404(video_id)
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('main.landing'))

    # Delete file from disk
    try:
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], video.filename))
    except FileNotFoundError:
        pass

    db.session.delete(video)
    db.session.commit()
    flash("Video deleted successfully!", "success")
    return redirect(url_for('admin.edit_course', course_id=video.course_id))
