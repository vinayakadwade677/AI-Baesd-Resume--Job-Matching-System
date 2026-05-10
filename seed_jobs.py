import app
from models import Job
from database import db

# Expanded list of professional job roles
job_data = [
    {
        "title": "Full Stack Developer",
        "description": "We are looking for a Full Stack Developer to produce scalable software solutions. You will be part of a cross-functional team that's responsible for the full software development life cycle, from conception to deployment. Requires experience with Node.js, React, MongoDB, and AWS."
    },
    {
        "title": "Machine Learning Engineer",
        "description": "Seeking an ML Engineer to design and build machine learning systems. You will run machine learning tests and experiments, and deploy ML pipelines. Must have deep knowledge of Python, PyTorch, Scikit-Learn, and cloud AI services."
    },
    {
        "title": "UI/UX Designer",
        "description": "We need a talented UI/UX Designer to create amazing user experiences. You should have an eye for clean and artful design, possess superior UI skills and be able to translate high-level requirements into interaction flows. Experience with Figma, Adobe XD, and Sketch is required."
    },
    {
        "title": "Cloud Infrastructure Architect",
        "description": "Looking for a Cloud Architect to oversee our company's cloud computing strategy. This includes cloud adoption plans, application design, and cloud management and monitoring. Expertise in AWS, Azure, Google Cloud, and Kubernetes is highly preferred."
    },
    {
        "title": "Cybersecurity Analyst",
        "description": "Seeking a Cybersecurity Analyst to protect our IT infrastructure. You will monitor networks for security breaches, investigate violations when they occur, and install software to protect sensitive information. Requires knowledge of firewalls, encryption, and SIEM tools."
    },
    {
        "title": "Product Manager",
        "description": "We are hiring a Product Manager to lead product development. You will work closely with engineering, design, and marketing to deliver great products. Experience with Agile/Scrum methodologies, user story creation, and market research is required."
    },
    {
        "title": "QA Automation Engineer",
        "description": "Looking for a QA Automation Engineer to automate our testing processes. You will write scripts and create automation environments for repeated tests. Proficiency in Selenium, Cypress, Python, and CI/CD tools like Jenkins is necessary."
    },
    {
        "title": "Data Engineer",
        "description": "We need a Data Engineer to build our data pipeline architecture. You will assemble large, complex data sets and build infrastructure for optimal extraction, transformation, and loading of data. Requires SQL, Spark, Hadoop, and Python skills."
    },
    {
        "title": "Mobile App Developer (iOS/Android)",
        "description": "Seeking a Mobile Developer to design and build advanced applications for the iOS and Android platforms. Experience with Swift, Kotlin, React Native, or Flutter is required."
    },
    {
        "title": "Database Administrator (DBA)",
        "description": "Looking for a Database Administrator to keep our database up and running smoothly 24/7. Requires expertise in PostgreSQL, MySQL, performance tuning, backups, and disaster recovery."
    }
]

with app.app.app_context():
    for data in job_data:
        # Check if job already exists to avoid duplicates
        existing = Job.query.filter_by(title=data['title']).first()
        if not existing:
            new_job = Job(title=data['title'], description=data['description'])
            db.session.add(new_job)
    db.session.commit()
    print('Added comprehensive list of jobs!')
