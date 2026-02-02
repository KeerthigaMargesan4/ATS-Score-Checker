from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import re

app = Flask(__name__)
CORS(app)

SKILLS = [
    'python', 'java', 'javascript', 'react', 'node', 'sql', 'aws', 'docker',
    'kubernetes', 'git', 'html', 'css', 'mongodb', 'c++', 'c#', 'angular'
]

# -------------------------
# PDF Text Extraction
# -------------------------
def extract_pdf(file):
    reader = PyPDF2.PdfReader(file)
    return "".join(page.extract_text() or "" for page in reader.pages)


# -------------------------
# Resume Parsing
# -------------------------
def parse_resume_text(text):
    lower = text.lower()
    return {
        'skills': [s for s in SKILLS if s in lower],
        'email': re.findall(r'\b[\w.+-]+@[\w.-]+\.\w+\b', text),
        'phone': re.findall(r'[\+]?[(]?\d{3}[)]?[-\s\.]?\d{3}[-\s\.]?\d{4,6}', text),
        'education': any(k in lower for k in ['bachelor', 'master', 'degree', 'mba'])
    }


# -------------------------
# Job Description Parsing
# -------------------------
def parse_job_description(text):
    lower = text.lower()
    return {
        'skills': [s for s in SKILLS if s in lower]
    }


# -------------------------
# ATS Score Calculation
# -------------------------
def calc_score(resume, jd):
    r_skills = set(resume['skills'])
    j_skills = set(jd['skills'])

    matched = r_skills & j_skills
    missing = j_skills - r_skills

    skill_score = (len(matched) / len(j_skills) * 60) if j_skills else 0
    edu_score = 20 if resume['education'] else 0
    contact_score = 10 if (resume['email'] or resume['phone']) else 0

    total = min(skill_score + edu_score + contact_score, 100)

    return {
        'ats_score': round(total, 2),
        'matched_skills': list(matched),
        'missing_skills': list(missing),
        'recommendation': (
            'Excellent match!'
            if total >= 70
            else 'Add missing skills: ' + ', '.join(list(missing)[:3])
        )
    }


# -------------------------
# Routes
# -------------------------
@app.route('/')
def home():
    return jsonify({
        'status': 'ATS Resume Analyzer API is running',
        'endpoint': '/analyze (POST)'
    })


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        resume_file = request.files.get('resume')
        jd_text = request.form.get('job_description')

        if not resume_file or not jd_text:
            return jsonify({'error': 'Missing resume or job description'}), 400

        resume_text = extract_pdf(resume_file)
        resume_data = parse_resume_text(resume_text)
        jd_data = parse_job_description(jd_text)

        result = calc_score(resume_data, jd_data)

        return jsonify({'success': True, **result}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# -------------------------
# Run App
# -------------------------
if __name__ == '__main__':
    #app.run(debug=True, port=5000)
    app.run(host='0.0.0.0', port=10000)
