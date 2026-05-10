import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import db
from models import Job, Resume
from matcher import calculate_similarity
from utils import extract_text_from_file
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Configure the database
# By default, use sqlite, but allow overriding via environment variable
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///resume_matcher.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Initialize the database within the application context
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    resumes = Resume.query.order_by(Resume.created_at.desc()).all()
    return render_template('index.html', jobs=jobs, resumes=resumes)

@app.route('/add_job', methods=['POST'])
def add_job():
    title = request.form.get('title')
    description = request.form.get('description')
    
    if title and description:
        new_job = Job(title=title, description=description)
        db.session.add(new_job)
        db.session.commit()
        
    return redirect(url_for('index'))

@app.route('/add_resume', methods=['POST'])
def add_resume():
    applicant_name = request.form.get('applicant_name')
    job_id = request.form.get('job_id')
    resume_file = request.files.get('resume_file')
    
    if applicant_name and job_id and resume_file and resume_file.filename != '':
        # Extract text from the uploaded file
        content = extract_text_from_file(resume_file)
        
        if content.strip():
            new_resume = Resume(applicant_name=applicant_name, content=content, job_id=job_id)
            db.session.add(new_resume)
            db.session.commit()
        
    return redirect(url_for('index'))

@app.route('/match/<int:job_id>')
def match(job_id):
    job = Job.query.get_or_404(job_id)
    resumes = Resume.query.filter_by(job_id=job_id).all()
    
    if not resumes:
        return render_template('match_results.html', job=job, results=[])

    # Convert resumes to list of dicts for the matcher
    resume_data = [{'id': r.id, 'content': r.content} for r in resumes]
    
    # Calculate similarity
    scores = calculate_similarity(job.description, resume_data)
    
    # Update scores in database and create results list
    results = []
    for item in scores:
        resume = Resume.query.get(item['resume_id'])
        if resume:
            resume.similarity_score = item['score']
            results.append({
                'applicant_name': resume.applicant_name,
                'score': item['score'],
                'matched_keywords': item['matched_keywords'],
                'missing_keywords': item['missing_keywords']
            })
            
    db.session.commit()
    
    return render_template('match_results.html', job=job, results=results)

if __name__ == '__main__':
    app.run(debug=True)
