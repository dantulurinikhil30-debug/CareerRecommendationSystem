# AI Career Recommendation System

A decoupled, full-stack **AI Career Recommendation & Resume Analysis System** combining a **Java 17 / Jakarta EE 10** web application on **Apache Tomcat 10.1** with a **Python FastAPI** NLP/ML microservice.

---

## Architecture Overview

```text
+-----------------------------------+       HTTP/1.1 JSON       +--------------------------------------+
|   career-web-app (Tomcat 10.1)    | ------------------------> |    ml-service (FastAPI :8000)        |
|                                   |  POST /api/analyze        |                                      |
| - Jakarta EE 10 Servlets & Filter | <------------------------ | - SentenceTransformer (all-MiniLM)   |
| - Apache Tika Universal Parser    |  Predictions, Skills,     | - Calibrated LogisticRegression      |
| - Hibernate 6 + MySQL 8           |  Score & Suggestions      | - spaCy PhraseMatcher (300+ skills)  |
| - JSP + Bootstrap 5 + Chart.js    |                           | - Resume Strength Scoring (0-100)    |
+-----------------------------------+                           +--------------------------------------+
```

### Key Features
- **Universal Resume Parsing**: Extracts plain text from `.pdf`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt`, and `.html` resumes using **Apache Tika**.
- **Semantic Career Matching**: Generates dense embeddings via `SentenceTransformer('all-MiniLM-L6-v2')` and predicts top 3 career categories with calibrated probabilities (`CalibratedClassifierCV(LogisticRegression)`).
- **Skill-Gap & Resume Scoring**: Uses **spaCy `PhraseMatcher`** with 300+ curated skills to identify matched skills, missing core skills, a 0–100 Resume Strength Score, and actionable improvement tips.
- **Interactive Dashboard & History**: Secure **BCrypt** authentication, drag-and-drop upload zone, **Chart.js** visualizations, and persistent scan history in **MySQL 8**.

---

## Prerequisites

- **Java 17+** & **Maven 3.8+**
- **Apache Tomcat 10.1** (Jakarta EE 10)
- **MySQL 8.0+**
- **Python 3.10+**

---

## Local Setup Instructions

### 1. Create the MySQL Database
```sql
CREATE DATABASE career_recommendation_db;
```

### 2. Configure Hibernate Credentials
Copy the example configuration template and set your local MySQL username/password:
```powershell
Copy-Item career-web-app/src/main/resources/hibernate.cfg.example.xml career-web-app/src/main/resources/hibernate.cfg.xml
```
Edit `career-web-app/src/main/resources/hibernate.cfg.xml` and replace `YOUR_MYSQL_PASSWORD` with your MySQL password. Hibernate (`hbm2ddl.auto=update`) will automatically create the `users` and `resume_analyses` tables on first startup.

### 3. Set Up & Run the Python ML Microservice (`ml-service/`)
```powershell
cd ml-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Optional: pre-train the classifier (also auto-trains on first startup if missing)
python train_model.py

# Start the FastAPI server on port 8000
uvicorn main:app --host 127.0.0.1 --port 8000
```
Verify the service is ready at `http://127.0.0.1:8000/health`.

### 4. Build & Deploy the Java Web Application (`career-web-app/`)
```powershell
cd career-web-app
mvn clean package
```
Copy `career-web-app/target/career-web-app.war` into your Apache Tomcat 10.1 `webapps/` directory, start Tomcat, and open:
```text
http://localhost:8080/career-web-app/
```

---

## Project Structure
- `ml-service/` — FastAPI app (`main.py`), NLP analyzer (`analyzer.py`), training pipeline (`train_model.py`), dataset (`data/UpdatedResumeDataSet.csv`), and trained artifacts (`models/`).
- `career-web-app/` — Maven WAR project (`pom.xml`), Hibernate entities/DAOs (`com.career.model`, `com.career.dao`), Tika & ML client services (`com.career.service`), Jakarta servlets/filters (`com.career.servlet`, `com.career.filter`), and Bootstrap 5 + Chart.js JSP views (`src/main/webapp/`).
