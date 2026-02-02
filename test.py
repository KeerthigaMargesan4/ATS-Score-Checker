import re
import PyPDF2
from collections import Counter

# -----------------------------
# Extract text from PDF
# -----------------------------
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text()
    return text.lower()


# -----------------------------
# Clean & tokenize
# -----------------------------
def tokenize(text):
    text = re.sub(r'[^a-zA-Z ]', ' ', text)
    return text.split()


# -----------------------------
# ATS Score Calculator
# -----------------------------
def ats_score(resume_text, job_description, required_skills):
    resume_tokens = tokenize(resume_text)
    jd_tokens = tokenize(job_description)

    resume_counter = Counter(resume_tokens)
    jd_counter = Counter(jd_tokens)

    # Keyword match score
    matched_keywords = sum(
        min(resume_counter[word], jd_counter[word])
        for word in jd_counter
    )
    keyword_score = min((matched_keywords / sum(jd_counter.values())) * 70, 70)

    # Skills match score
    skills_found = [skill for skill in required_skills if skill.lower() in resume_text]
    skill_score = (len(skills_found) / len(required_skills)) * 20

    # Basic ATS formatting checks
    structure_score = 10
    bad_patterns = ['table', '|', 'image', 'graphics']
    if any(p in resume_text for p in bad_patterns):
        structure_score -= 5

    total_score = round(keyword_score + skill_score + structure_score, 2)

    return {
        "ATS Score": total_score,
        "Matched Skills": skills_found,
        "Missing Skills": list(set(required_skills) - set(skills_found))
    }


# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    resume_text = extract_text_from_pdf("resume.pdf")

    job_description = """
    Looking for a backend engineer with experience in Java, Spring Boot,
    microservices, REST APIs, AWS, Docker, Kubernetes, and SQL databases.
    """

    required_skills = [
        "Java", "Spring Boot", "Microservices",
        "REST", "AWS", "Docker", "Kubernetes", "SQL"
    ]

    result = ats_score(resume_text, job_description, required_skills)

    print("\n ATS Resume Analysis")
    print("---------------------")
    for k, v in result.items():
        print(f"{k}: {v}")
