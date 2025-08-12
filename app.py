from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///goalglow.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Skill model
class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), default='beginner')
    estimated_hours = db.Column(db.Integer, default=10)

# UserSkill model
class UserSkill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    progress = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='not_started')
    date_started = db.Column(db.DateTime, default=datetime.utcnow)
    date_completed = db.Column(db.DateTime, nullable=True)

# Goal model
class Goal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    target_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='active')
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

# CS Job Role model
class CSJobRole(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # frontend, backend, data, security, etc.
    estimated_duration = db.Column(db.String(50))
    difficulty_level = db.Column(db.String(20))
    average_salary = db.Column(db.String(50))
    required_skills = db.Column(db.Text)  # JSON string of required skills

# User Career Path model
class UserCareerPath(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_role_id = db.Column(db.Integer, db.ForeignKey('cs_job_role.id'), nullable=False)
    current_phase = db.Column(db.String(100), default='foundation')
    overall_progress = db.Column(db.Integer, default=0)
    started_date = db.Column(db.DateTime, default=datetime.utcnow)
    target_completion_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='active')

# ---------------------- DEFAULT SKILLS ----------------------
def init_skills():
    default_skills = [
        {"name": "html", "category": "frontend", "difficulty": "beginner", "estimated_hours": 20},
        {"name": "css", "category": "frontend", "difficulty": "beginner", "estimated_hours": 30},
        {"name": "javascript", "category": "frontend", "difficulty": "intermediate", "estimated_hours": 60},
        {"name": "react", "category": "frontend", "difficulty": "intermediate", "estimated_hours": 80},
        {"name": "python", "category": "backend", "difficulty": "intermediate", "estimated_hours": 80},
        {"name": "flask", "category": "backend", "difficulty": "intermediate", "estimated_hours": 40},
        {"name": "sql", "category": "database", "difficulty": "intermediate", "estimated_hours": 40},
        {"name": "postgresql", "category": "database", "difficulty": "advanced", "estimated_hours": 30},
        {"name": "git", "category": "tools", "difficulty": "beginner", "estimated_hours": 15},
        {"name": "docker", "category": "devops", "difficulty": "intermediate", "estimated_hours": 40},
        {"name": "aws", "category": "devops", "difficulty": "advanced", "estimated_hours": 80}
    ]
    for skill_data in default_skills:
        if not Skill.query.filter_by(name=skill_data["name"]).first():
            skill = Skill(**skill_data)
            db.session.add(skill)
    db.session.commit()

# ---------------------- AUTH ----------------------
@app.route('/', methods=['GET', 'POST'])
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        try:
            # Debug: Print all form data
            print("Form data received:", dict(request.form))
            
            # Safely get form data with better error handling
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            # Validate required fields
            if not name:
                flash('Name is required.', 'error')
                return render_template('signup.html')
            if not email:
                flash('Email is required.', 'error')
                return render_template('signup.html')
            if not password:
                flash('Password is required.', 'error')
                return render_template('signup.html')
            if len(password) < 6:
                flash('Password must be at least 6 characters.', 'error')
                return render_template('signup.html')
            
            # Check if user already exists
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash('Email already registered. Please log in.', 'error')
                return redirect(url_for('login'))
            
            # Create new user
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            new_user = User(name=name, email=email, password=hashed_password)
            db.session.add(new_user)
            db.session.commit()
            
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            print("Error during signup:", str(e))
            flash('An error occurred during registration. Please try again.', 'error')
            return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ---------------------- DASHBOARD ----------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session.get('user_name'))

# ---------------------- ROADMAP GENERATION ----------------------
@app.route('/generate', methods=['POST'])
def generate():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    skills_input = request.form['skills'].strip()
    goal_input = request.form['goal'].strip()
    user_id = session['user_id']
    user_skills = {skill.strip().lower() for skill in skills_input.split(',')}
    goal = Goal(user_id=user_id, name=goal_input)
    db.session.add(goal)
    db.session.commit()
    phases = [
        {"name": "Foundation", "skills": ["html", "css", "git"]},
        {"name": "Frontend", "skills": ["javascript", "react"]},
        {"name": "Backend", "skills": ["python", "flask", "sql"]},
        {"name": "Database & DevOps", "skills": ["postgresql", "docker", "aws"]}
    ]
    total_hours = 0
    total_skills = 0
    completed_skills = 0
    for phase in phases:
        for skill_name in phase["skills"]:
            skill = Skill.query.filter_by(name=skill_name).first()
            if not skill:
                continue
            total_hours += skill.estimated_hours
            total_skills += 1
            progress = 100 if skill_name in user_skills else 0
            if progress == 100:
                completed_skills += 1
            us = UserSkill.query.filter_by(user_id=user_id, skill_id=skill.id).first()
            if not us:
                user_skill = UserSkill(user_id=user_id, skill_id=skill.id, progress=progress,
                                       status="completed" if progress == 100 else "not_started")
                db.session.add(user_skill)
    db.session.commit()
    overall_progress = int((completed_skills / total_skills) * 100) if total_skills > 0 else 0
    return render_template('detailed_roadmap.html',
                           username=session.get('user_name'),
                           roadmap_phases=phases, goal=goal_input,
                           total_hours=total_hours, total_skills=total_skills,
                           overall_progress=overall_progress)

# ---------------------- EDIT SKILLS ----------------------
@app.route('/edit_skills')
def edit_skills():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_skills = db.session.query(Skill, UserSkill).join(UserSkill, Skill.id == UserSkill.skill_id).filter(UserSkill.user_id == session['user_id']).all()
    return render_template('edit_skills.html', user_skills=user_skills)

# ---------------------- SKILL PROGRESS DASHBOARD ----------------------
@app.route('/dashboard/progress')
def progress_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    # Get user's skills with progress
    user_skills = db.session.query(
        Skill.name,
        Skill.category,
        UserSkill.progress,
        UserSkill.status,
        UserSkill.date_started
    ).join(UserSkill, Skill.id == UserSkill.skill_id).filter(
        UserSkill.user_id == user_id
    ).all()
    
    # Calculate statistics
    total_skills = len(user_skills)
    completed_skills = len([s for s in user_skills if s.status == 'completed'])
    in_progress_skills = len([s for s in user_skills if s.status == 'in_progress'])
    not_started_skills = len([s for s in user_skills if s.status == 'not_started'])
    
    # Calculate progress by category
    category_stats = {}
    for skill_name, category, progress, status, date_started in user_skills:
        if category not in category_stats:
            category_stats[category] = {'total': 0, 'completed': 0, 'progress': 0}
        category_stats[category]['total'] += 1
        if status == 'completed':
            category_stats[category]['completed'] += 1
        category_stats[category]['progress'] += progress
    
    return render_template('progress_dashboard.html', 
                         user_skills=user_skills,
                         total_skills=total_skills,
                         completed_skills=completed_skills,
                         in_progress_skills=in_progress_skills,
                         not_started_skills=not_started_skills,
                         category_stats=category_stats)

if __name__ == '__main__':
    app.run(debug=True)
