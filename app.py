from flask import Flask, render_template, request, redirect, session
import os
import fitz
import re
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from ollama import chat


from database import create_tables, connect_db



app = Flask(__name__)
app.secret_key = "interviewace_secret_key"
create_tables()

UPLOAD_FOLDER = "uploads"
@app.route("/chat", methods=["POST"])
def chat_ai():

    question = request.form["question"]

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return {
        "answer": response["message"]["content"]
    }

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():

    print("SESSION =", dict(session))

    if "user_id" not in session:
        print("Redirect to login")
        return redirect("/login")

    print("Opening Home")
    return render_template("index.html")
SKILLS = [
    "python",
    "java",
    "c",
    "c++",
    "html",
    "css",
    "javascript",
    "flask",
    "django",
    "sql",
    "mysql",
    "mongodb",
    "git",
    "github",
    "react",
    "node",
    "machine learning",
    "deep learning",
    "nlp",
    "data analysis",
    "pandas",
    "numpy",
    "tensorflow",
    "opencv"
]


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["resume"]

    if file.filename == "":
        return "No file selected"

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)

    file.save(filepath)

    # Read PDF
    doc = fitz.open(filepath)

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    # Convert text to lowercase
    text_lower = text.lower()

    job_description = request.form.get("job_description", "").lower()

    # Email
    email = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    email = email[0] if email else "Not Found"

    # Phone Number
    phone = re.findall(
        r"(?:\+91[- ]?)?[6-9]\d{9}",
        text
    )

    phone = phone[0] if phone else "Not Found"

    # LinkedIn
    linkedin = re.findall(
        r"https?://(?:www\.)?linkedin\.com/\S+",
        text
    )

    linkedin = linkedin[0] if linkedin else "Not Found"

    # GitHub
    github = re.findall(
        r"https?://(?:www\.)?github\.com/\S+",
        text
    )

    github = github[0] if github else "Not Found"

    # Find skills
    found_skills = []

    for skill in SKILLS:
        if skill in text_lower:
            found_skills.append(skill)

    missing_skills = []
    for skill in SKILLS:
        if skill not in text_lower:
            missing_skills.append(skill)

    # ATS Score
    total_skills = len(SKILLS)
    matched_skills = len(found_skills)

    ats_score = int((matched_skills / total_skills) * 100)

    # Job Description Matching
    jd_matched = []
    jd_missing = []

    for skill in SKILLS:

        if skill in job_description:

            if skill in found_skills:
                jd_matched.append(skill)
            else:
                jd_missing.append(skill)

    if len(jd_matched) + len(jd_missing) > 0:

        jd_score = int(
            len(jd_matched) /
            (len(jd_matched) + len(jd_missing))
            * 100
        )

    else:
        jd_score = 0

    # Rsume Rating
    if ats_score >= 90:
        rating = "5/5 Excellent"
    elif ats_score >= 75:
        rating = "4/5 Very Good"
    elif ats_score >= 60:
        rating = "3/5 Good"
    elif ats_score >= 40:
        rating = "2/5 Average"
    else:
        rating = "1/5 Needs Improvement"
    #AI resume summary
    summary = f"""
    candidate has {matched_skills} matching technical skills out of {total_skills}.
    strong skills:
    {','.join(found_skills)}
    missing skills:
    {','.join(missing_skills)}
    ATS score: 
{ats_score}%
overall recommendations:
{'Excellent Resume' if ats_score >= 80 else 'Good Resume' if ats_score >= 60 else 'Need Improvement'}
"""


    # AI Suggestions
    suggestions = []

    # Overall ATS feedback
    if ats_score >= 80:
        suggestions.append("Excellent Resume. Keep it up!")
    elif ats_score >= 60:
        suggestions.append("Good Resume, but it can be improved.")
    else:
        suggestions.append("Resume needs improvement. Add more relevant skills and projects.")
    # Experience Check
    if "experience" not in text_lower:
        suggestions.append("Add your work experience section if applicable.")

    # Education Check
    if "education" not in text_lower:
        suggestions.append("Mention your education details clearly.")

    # Achievements
    if "achievement" not in text_lower:
        suggestions.append("Add achievements, awards or hackathons.")

    # Objective
    if "objective" not in text_lower and "professional summary" not in text_lower:
        suggestions.append("Add a professional career objective.")

    # Soft Skills
    soft_skills = ["communication", "leadership", "teamwork", "problem solving"]

    found_soft = 0
    for skill in soft_skills:
        if skill in text_lower:
            found_soft += 1

    if found_soft == 0:
        suggestions.append("Mention soft skills like Communication, Leadership and Teamwork.")

    # Missing Sections
    if "project" not in text_lower:
        suggestions.append("Add at least 2-3 strong projects.")

    if "internship" not in text_lower and "experience" not in text_lower:
        suggestions.append("Add internship experience.")

    if "certificate" not in text_lower:
        suggestions.append("Add certifications from Coursera, Udemy or NPTEL.")

    if "github" not in text_lower:
        suggestions.append("Add your GitHub profile.")

    if "linkedin" not in text_lower:
        suggestions.append("Add your LinkedIn profile.")

    # Skill based suggestions
    if matched_skills < 8:
        suggestions.append("Include more technical skills relevant to your target job.")

    if "docker" not in text_lower:
        suggestions.append("Learning Docker will improve your backend profile.")

    if "aws" not in text_lower:
        suggestions.append("Cloud skills like AWS are highly recommended.")

    if "linux" not in text_lower:
        suggestions.append("Mention Linux knowledge if you have it.")

    if "rest" not in text_lower:
        suggestions.append("Mention REST API development experience.")

        print("found skills:", found_skills)
        print("missing skills:", missing_skills)

    # Interview questions
    questions = []

    if "python" in found_skills:
        questions.extend([
            "Explain python decorators.",
            "What is the difference between Python and Java?",
            "What is the difference between list and tuple?",
            "What are lambda functions?",

        ])
    if "java" in found_skills:
        questions.extend([
            "Explain JVM, JDK and JRE.",
            "What is oop in java?",
            "Difference between Abstract class and Interface?",
        ])
    if "react" in found_skills:
        questions.extend([
            "What are React Hooks?",
            "Difference between State and Props?",
            "Explain Virtual DOM."
        ])

    if "sql" in found_skills:
        questions.extend([
            "Difference between DELETE, TRUNCATE and DROP.",
            "What is Normalization?",
            "Explain Joins with examples."
        ])

    if "javascript" in found_skills:
        questions.extend([
            "Explain Closures.",
            "Difference between var, let and const.",
            "What is Event Loop?"
        ])

    # Common HR Questions
    questions.extend([
        "Tell me about yourself.",
        "Why should we hire you?",
        "What are your strengths?",
        "Where do you see yourself in 5 years?"
    ])
    print(found_skills)
    print(questions)
    session["ats_score"] = ats_score
    session["rating"] = rating
    session["summary"] = summary
    session["skills"] = found_skills
    session["missing"] = missing_skills
    session["suggestions"] = suggestions
    session["email"] = email
    session["phone"] = phone
    session["linkedin"] = linkedin
    session["github"] = github
    session["resume_text"] = text
    session["jd_matched"] = jd_matched
    session["jd_score"] = jd_score
    session["questions"] = questions
    return redirect("/dashboard")


@app.route("/download")
def download_report():

    ats_score = session.get("ats_score", 0)
    rating = session.get("rating", "")
    summary = session.get("summary", "")
    found_skills = session.get("skills", [])
    missing_skills = session.get("missing", [])
    email = session.get("email", "Not Found")
    phone = session.get("phone", "Not Found")
    linkedin = session.get("linkedin", "Not Found")
    github = session.get("github", "Not Found")

    styles = getSampleStyleSheet()
    pdf = SimpleDocTemplate("InterviewAce_Report.pdf")
    story = []

    story.append(Paragraph("<b>InterviewAce AI Report</b>", styles["Title"]))
    story.append(Paragraph(f"ATS Score: {ats_score}%", styles["Normal"]))
    story.append(Paragraph(f"Resume Rating: {rating}", styles["Normal"]))
    story.append(Paragraph(f"Email: {email}", styles["Normal"]))
    story.append(Paragraph(f"Phone: {phone}", styles["Normal"]))
    story.append(Paragraph(f"LinkedIn: {linkedin}", styles["Normal"]))
    story.append(Paragraph(f"GitHub: {github}", styles["Normal"]))
    story.append(Paragraph(f"Skills: {', '.join(found_skills)}", styles["Normal"]))
    story.append(Paragraph(f"Missing Skills: {', '.join(missing_skills)}", styles["Normal"]))
    story.append(Paragraph(f"Summary: {summary}", styles["Normal"]))

    pdf.build(story)

    return send_file(
        "InterviewAce_Report.pdf",
        as_attachment=True
    )
@app.route("/rewrite", methods=["POST"])
def rewrite():

    resume = session.get("resume_text", "")

    if not resume:
        return redirect("/")

    prompt = f"""
You are a professional ATS Resume Writer.

Rewrite the following resume professionally.

Rules:
- Keep all information true.
- Do not invent any experience.
- Improve grammar.
- Improve formatting.
- Make it ATS Friendly.
- Use professional language.
- Add a Professional Summary.
- Improve project descriptions.
- Improve skills section.
- Keep it concise.

Resume:

{resume}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    print(response)

    rewritten_resume = response["message"]["content"]

    print(rewritten_resume)

    session["rewritten_resume"] = rewritten_resume

    return render_template(
        "rewrite.html",
        rewritten_resume=rewritten_resume
    )
@app.route("/resume_review", methods=["POST"])
def resume_review():

    resume = session.get("resume_text", "")

    if not resume:
        return redirect("/dashboard")

    prompt = f"""
You are an Expert ATS Resume Reviewer.

Review the following resume.

Give your response in this format only.

Overall Score : xx/100

Grammar
--------
★★★★★

Formatting
----------
★★★★★

Projects
--------
★★★★★

Skills
------
★★★★★

Experience
----------
★★★★★

Achievements
------------
★★★★★

Strengths
---------
- ...

Weaknesses
----------
- ...

Suggestions
-----------
- ...

Resume:

{resume}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    review = response["message"]["content"]

    return render_template(
        "review.html",
        review=review
    )
@app.route("/download_rewritten_resume")
def download_rewritten_resume():

    resume = session.get("rewritten_resume", "")

    if not resume:
        return redirect("/dashboard")

    pdf = SimpleDocTemplate("AI_Rewritten_Resume.pdf")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("<b>AI Rewritten Resume</b>", styles["Title"]))
    story.append(Paragraph(resume.replace("\n", "<br/>"), styles["Normal"]))

    pdf.build(story)

    return send_file(
        "AI_Rewritten_Resume.pdf",
        as_attachment=True
    )
@app.route("/evaluate", methods=["POST"])
def evaluate():

    answer = request.form["answer"]

    score = 0
    feedback = []

    if len(answer.split()) > 80:
        score += 30
    else:
        feedback.append("Try writing a more detailed answer.")

    if "experience" in answer.lower():
        score += 20
    else:
        feedback.append("Mention your experience.")

    if "skill" in answer.lower():
        score += 20
    else:
        feedback.append("Mention your technical skills.")

    if "project" in answer.lower():
        score += 20
    else:
        feedback.append("Mention your projects.")

    if "thank" in answer.lower():
        score += 10

    return render_template(
        "evaluation.html",
        score=score,
        feedback=feedback,
        answer=answer
    )
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        print(request.form)   # Debug

        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            return "Email or Password field missing"

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect("/")

        return "Invalid Email or Password"

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password)
            )

            conn.commit()

            return redirect("/login")

        except:

            return "Email already exists"

        finally:

            conn.close()

    return render_template("signup.html")



@app.route("/interview")
def interview():

    questions = [
        "Tell me about yourself.",
        "Why should we hire you?",
        "What are your strengths?",
        "Explain your final year project.",
        "Why do you want to join our company?",
        "Describe a challenge you faced.",
        "What is your biggest achievement?",
        "Where do you see yourself in five years?"
    ]

    return render_template(
        "interview.html",
        questions=questions
    )
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")
@app.route("/score_interview", methods=["POST"])
def score_interview():

    answers = request.form["answers"]

    prompt = f"""
You are a Senior HR Interviewer.

Evaluate the following interview answers.

Give response in this format only.

Score: xx/100

Strengths:
- ...

Weaknesses:
- ...

Suggestions:
- ...

Answers:
{answers}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response["message"]["content"]

    import re

    m = re.search(r"(\d+)", result)

    if m:
        score = int(m.group(1))
    else:
        score = 0

    return {
        "score": score,
        "feedback": result
    }
@app.route("/cover_letter", methods=["POST"])
def cover_letter():

    resume = session.get("resume_text", "")

    prompt = f"""
You are an expert HR recruiter.

Write a professional ATS-friendly Cover Letter using ONLY the information below.

Rules:
- Do not invent anything.
- Keep it professional.
- Keep it around 250 words.
- Start with "Dear Hiring Manager".
- End with "Sincerely".

Resume:

{resume}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    letter = response["message"]["content"]

    return render_template(
        "cover_letter.html",
        letter=letter
    )
@app.route("/recommended_jobs")
def recommended_jobs():

    resume = session.get("resume_text", "")

    prompt = f"""
You are an expert Career Coach.

Analyze the following resume and recommend the TOP 5 most suitable jobs.

For each job provide:

1. Job Title
2. Match Percentage
3. Why it matches
4. Missing Skills
5. Expected Salary (India)

Resume:

{resume}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    jobs = response["message"]["content"]

    return render_template(
        "recommended_jobs.html",
        jobs=jobs
    )
@app.route("/skill_gap", methods=["POST"])
def skill_gap():

    resume = session.get("resume_text", "")
    jd = request.form["job"]

    prompt = f"""
You are an Expert Technical Recruiter.

Compare this Resume with the Job Description.

Resume:
{resume}

Job Description:
{jd}

Return ONLY in this format.

Overall Match : xx%

Missing Skills
--------------
- ...

Learning Plan
-------------
Skill : Time

Resources
---------
Skill : Resource

Priority
--------
High
Medium
Low
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ]
    )

    return render_template(
        "skill_gap.html",
        result=response["message"]["content"]
    )
@app.route("/roadmap", methods=["POST"])
def roadmap():

    job = request.form.get("job", "").strip()

    if not job:
        return "Please enter a job role."

    prompt = f"""
You are an Expert Career Mentor.

Create a complete and practical career roadmap to become a {job}.

Include:

1. Skills
2. Technologies
3. Core concepts
4. Projects
5. Tools
6. Learning resources
7. Interview preparation
8. Timeline

Make the roadmap beginner-friendly and structured.

Job Role:
{job}
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    roadmap_result = response["message"]["content"]

    return render_template(
        "roadmap.html",
        roadmap=roadmap_result
    )


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",

        ats_score=session.get("ats_score", 0),
        rating=session.get("rating", ""),
        summary=session.get("summary", ""),

        skills=session.get("skills", []),
        missing_skills=session.get("missing", []),
        suggestions=session.get("suggestions", []),

        email=session.get("email", ""),
        phone=session.get("phone", ""),
        linkedin=session.get("linkedin", ""),
        github=session.get("github", ""),

        questions=session.get("questions", []),

        jd_score=session.get("jd_score", 0),
        jd_matched=session.get("jd_matched", []),
        jd_missing=session.get("jd_missing", [])
    )
if __name__ == "__main__":
    app.run(debug=True)