"""
Training script for the AI Career Recommendation System classifier.
Loads UpdatedResumeDataSet.csv, cleans text, encodes resumes with
SentenceTransformer('all-MiniLM-L6-v2'), trains a calibrated LogisticRegression
classifier, and persists model artifacts + domain skill knowledge base.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "UpdatedResumeDataSet.csv"
MODELS_DIR = BASE_DIR / "models"
CLASSIFIER_PATH = MODELS_DIR / "career_classifier.joblib"
METADATA_PATH = MODELS_DIR / "metadata.json"
CATEGORY_SKILLS_PATH = MODELS_DIR / "category_skills.json"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


CATEGORY_KNOWLEDGE_BASE: Dict[str, Dict[str, List[str]]] = {
    "Data Science": {
        "core_skills": [
            "Python", "SQL", "Machine Learning", "Deep Learning", "Pandas",
            "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Statistics",
            "Data Visualization", "NLP", "AWS", "Docker", "Git",
        ],
        "roles": ["Data Scientist", "Machine Learning Engineer", "AI Engineer", "Applied Scientist"],
        "tips": [
            "Quantify model performance improvements (e.g., F1-score, AUC, latency reduction).",
            "Highlight end-to-end ML deployment experience with Docker, FastAPI, or cloud platforms.",
        ],
    },
    "Java Developer": {
        "core_skills": [
            "Java", "Spring Boot", "Spring", "Hibernate", "JPA", "REST API",
            "Microservices", "SQL", "MySQL", "Maven", "Git", "Docker", "JUnit", "HTML", "CSS",
        ],
        "roles": ["Java Backend Developer", "Software Engineer (Java)", "Full Stack Java Developer"],
        "tips": [
            "Detail microservices architecture, API throughput, or database query optimizations.",
            "Include unit/integration testing frameworks such as JUnit 5 and Mockito.",
        ],
    },
    "Python Developer": {
        "core_skills": [
            "Python", "Django", "Flask", "FastAPI", "REST API", "SQL", "PostgreSQL",
            "Docker", "Git", "Linux", "Unit Testing", "Pytest", "AWS", "CI/CD",
        ],
        "roles": ["Python Backend Developer", "Software Engineer (Python)", "API Developer"],
        "tips": [
            "Showcase asynchronous API design, caching strategies, and automated test coverage.",
            "Include containerization (Docker) and cloud deployment workflows.",
        ],
    },
    "DevOps Engineer": {
        "core_skills": [
            "Docker", "Kubernetes", "AWS", "CI/CD", "Jenkins", "Terraform",
            "Ansible", "Linux", "Bash", "Git", "Prometheus", "Grafana", "Python", "Azure",
        ],
        "roles": ["DevOps Engineer", "Site Reliability Engineer (SRE)", "Cloud Infrastructure Engineer"],
        "tips": [
            "Quantify deployment frequency, MTTR reduction, or infrastructure cost savings.",
            "Highlight Infrastructure-as-Code (Terraform/Ansible) and observability stacks.",
        ],
    },
    "Web Designing": {
        "core_skills": [
            "HTML", "CSS", "JavaScript", "React", "Angular", "Bootstrap",
            "Tailwind CSS", "UI/UX", "Figma", "Responsive Design", "TypeScript", "Git",
        ],
        "roles": ["Frontend Developer", "UI/UX Designer", "Web Designer"],
        "tips": [
            "Link to live portfolios and highlight accessibility (WCAG) and Core Web Vitals.",
            "Include modern component frameworks (React/Angular) and design systems.",
        ],
    },
    "DotNet Developer": {
        "core_skills": [
            "C#", ".NET", "ASP.NET", ".NET Core", "SQL Server", "Entity Framework",
            "LINQ", "REST API", "JavaScript", "Azure", "Git", "MVC",
        ],
        "roles": [".NET Developer", "C# Backend Engineer", "Full Stack .NET Developer"],
        "tips": [
            "Highlight migration experience to .NET Core / .NET 8 and Azure cloud services.",
            "Include database tuning with SQL Server and Entity Framework Core.",
        ],
    },
    "Database": {
        "core_skills": [
            "SQL", "MySQL", "PostgreSQL", "Oracle", "SQL Server", "MongoDB",
            "Database Administration", "Performance Tuning", "PL/SQL", "Backup and Recovery", "ETL", "Linux",
        ],
        "roles": ["Database Administrator (DBA)", "Data Engineer", "Database Developer"],
        "tips": [
            "Quantify query latency improvements, indexing strategies, and high-availability setups.",
            "Include replication, partitioning, and disaster recovery metrics.",
        ],
    },
    "ETL Developer": {
        "core_skills": [
            "ETL", "SQL", "Informatica", "Talend", "SSIS", "Data Warehousing",
            "Python", "Apache Spark", "Snowflake", "Oracle", "PL/SQL", "Airflow",
        ],
        "roles": ["ETL Developer", "Data Warehouse Engineer", "BI Data Engineer"],
        "tips": [
            "Specify data volume processed daily and pipeline SLA reliability.",
            "Highlight cloud data warehouse tools such as Snowflake, Redshift, or BigQuery.",
        ],
    },
    "Hadoop": {
        "core_skills": [
            "Hadoop", "Apache Spark", "Hive", "HDFS", "MapReduce", "Kafka",
            "Scala", "Python", "SQL", "HBase", "Sqoop", "Flume",
        ],
        "roles": ["Big Data Engineer", "Hadoop Developer", "Spark Data Engineer"],
        "tips": [
            "Detail cluster scale, Spark job optimization, and real-time streaming with Kafka.",
            "Include cloud big-data equivalents (EMR, Databricks) if applicable.",
        ],
    },
    "Blockchain": {
        "core_skills": [
            "Blockchain", "Solidity", "Ethereum", "Smart Contracts", "Web3",
            "JavaScript", "Node.js", "Cryptography", "Hyperledger", "Truffle", "Hardhat", "Git",
        ],
        "roles": ["Blockchain Developer", "Smart Contract Engineer", "Web3 Developer"],
        "tips": [
            "Highlight smart contract security audits, gas optimization, and testnets deployed.",
            "Include decentralized storage (IPFS) and Web3 frontend integration.",
        ],
    },
    "Testing": {
        "core_skills": [
            "Manual Testing", "Test Cases", "Regression Testing", "JIRA", "SQL",
            "API Testing", "Postman", "Agile", "Bug Tracking", "SDLC", "STLC", "Selenium",
        ],
        "roles": ["QA Engineer", "Software Test Engineer", "Quality Analyst"],
        "tips": [
            "Include defect escape rate, test coverage metrics, and API testing experience.",
            "Transitioning into automation (Selenium/Playwright/Cypress) boosts marketability.",
        ],
    },
    "Automation Testing": {
        "core_skills": [
            "Selenium", "Java", "Python", "TestNG", "JUnit", "Cucumber",
            "CI/CD", "Jenkins", "REST Assured", "Postman", "Git", "Appium",
        ],
        "roles": ["SDET", "Automation Test Engineer", "QA Automation Lead"],
        "tips": [
            "Quantify regression cycle time saved by automated test suites.",
            "Highlight CI/CD pipeline integration and API + UI automation frameworks.",
        ],
    },
    "Network Security Engineer": {
        "core_skills": [
            "Network Security", "Firewalls", "VPN", "IDS/IPS", "SIEM",
            "TCP/IP", "Cisco", "Penetration Testing", "Vulnerability Assessment", "Linux", "AWS", "CCNA",
        ],
        "roles": ["Network Security Engineer", "Cybersecurity Analyst", "SOC Engineer"],
        "tips": [
            "List security certifications (CISSP, CEH, CompTIA Security+, CCNA Security).",
            "Quantify incident response times and vulnerabilities remediated.",
        ],
    },
    "SAP Developer": {
        "core_skills": [
            "SAP", "ABAP", "SAP HANA", "SAP Fiori", "SAP S/4HANA", "ODATA",
            "SAP SD", "SAP MM", "SQL", "IDoc", "BAPI",
        ],
        "roles": ["SAP ABAP Developer", "SAP Technical Consultant", "SAP S/4HANA Developer"],
        "tips": [
            "Specify SAP modules implemented and S/4HANA or Fiori migration deliverables.",
            "Include performance tuning of ABAP reports and custom OData services.",
        ],
    },
    "Business Analyst": {
        "core_skills": [
            "Requirements Gathering", "SQL", "Excel", "Tableau", "Power BI",
            "JIRA", "Agile", "Scrum", "BRD", "FRD", "User Stories", "Data Analysis", "Stakeholder Management",
        ],
        "roles": ["Business Analyst", "Product Analyst", "Systems Business Analyst"],
        "tips": [
            "Quantify business impact (cost savings, process cycle reduction, revenue lift).",
            "Showcase SQL querying and BI dashboarding (Power BI / Tableau).",
        ],
    },
    "PMO": {
        "core_skills": [
            "Project Management", "PMP", "Agile", "Scrum", "Risk Management",
            "Budgeting", "Stakeholder Management", "MS Project", "JIRA", "Resource Planning", "KPIs",
        ],
        "roles": ["Project Manager", "PMO Lead", "Program Coordinator"],
        "tips": [
            "Highlight on-time/on-budget delivery rates and portfolio size managed.",
            "Include governance frameworks, RAID logs, and executive reporting.",
        ],
    },
    "Operations Manager": {
        "core_skills": [
            "Operations Management", "Supply Chain", "Process Improvement", "Six Sigma",
            "Lean", "KPIs", "Budgeting", "Vendor Management", "Excel", "Team Leadership", "Inventory Management",
        ],
        "roles": ["Operations Manager", "Supply Chain Manager", "Process Excellence Lead"],
        "tips": [
            "Quantify SLA improvements, throughput gains, and operational cost reductions.",
            "Highlight Lean / Six Sigma certifications and cross-functional leadership.",
        ],
    },
    "HR": {
        "core_skills": [
            "Recruitment", "Talent Acquisition", "Onboarding", "Employee Relations",
            "HRIS", "Performance Management", "Payroll", "Compliance", "Training and Development", "Communication",
        ],
        "roles": ["HR Generalist", "Talent Acquisition Specialist", "HR Business Partner"],
        "tips": [
            "Include hiring metrics such as time-to-fill, offer acceptance rate, and retention.",
            "Highlight HRIS platforms (Workday, SAP SuccessFactors) and labor compliance.",
        ],
    },
    "Sales": {
        "core_skills": [
            "B2B Sales", "Lead Generation", "CRM", "Salesforce", "Negotiation",
            "Account Management", "Pipeline Management", "Cold Calling", "Client Relationship", "Revenue Growth",
        ],
        "roles": ["Account Executive", "Business Development Manager", "Sales Manager"],
        "tips": [
            "Lead with quota attainment percentages, ARR/MRR closed, and deal sizes.",
            "Mention CRM proficiency (Salesforce, HubSpot) and territory growth.",
        ],
    },
    "Mechanical Engineer": {
        "core_skills": [
            "AutoCAD", "SolidWorks", "CATIA", "ANSYS", "Thermodynamics",
            "Manufacturing", "GD&T", "CAD", "FEA", "Lean Manufacturing", "Quality Control",
        ],
        "roles": ["Mechanical Engineer", "CAD Design Engineer", "Manufacturing Engineer"],
        "tips": [
            "Highlight CAD/FEA projects with measurable tolerance, weight, or cost reductions.",
            "Include GD&T standards, prototyping, and DFM (Design for Manufacturability).",
        ],
    },
    "Civil Engineer": {
        "core_skills": [
            "AutoCAD", "STAAD Pro", "Revit", "Structural Analysis", "Project Management",
            "Quantity Surveying", "Construction Management", "Concrete Design", "MS Project", "BIM",
        ],
        "roles": ["Civil Engineer", "Structural Engineer", "Site Project Engineer"],
        "tips": [
            "Specify project scale, building codes followed, and on-site execution milestones.",
            "Include BIM/Revit and estimation/BOQ preparation experience.",
        ],
    },
    "Electrical Engineering": {
        "core_skills": [
            "MATLAB", "PLC", "SCADA", "AutoCAD Electrical", "Circuit Design",
            "Power Systems", "Embedded Systems", "PCB Design", "Control Systems", "Testing",
        ],
        "roles": ["Electrical Engineer", "Control Systems Engineer", "Power Systems Engineer"],
        "tips": [
            "Detail hardware/PLC commissioning, schematic design, and safety compliance.",
            "Quantify energy efficiency gains or system uptime improvements.",
        ],
    },
    "Advocate": {
        "core_skills": [
            "Legal Research", "Litigation", "Contract Drafting", "Corporate Law",
            "Compliance", "Arbitration", "Legal Writing", "Due Diligence", "Negotiation", "Case Management",
        ],
        "roles": ["Legal Counsel", "Advocate", "Corporate Legal Associate"],
        "tips": [
            "Highlight types of cases/contracts handled, win rates, or regulatory filings.",
            "Include legal research databases and specialized practice areas.",
        ],
    },
    "Arts": {
        "core_skills": [
            "Graphic Design", "Adobe Photoshop", "Adobe Illustrator", "Creativity",
            "Visual Storytelling", "Content Creation", "Typography", "Branding", "Video Editing", "Communication",
        ],
        "roles": ["Graphic Designer", "Creative Director", "Visual Artist"],
        "tips": [
            "Include a portfolio link showcasing published campaigns or exhibitions.",
            "Highlight client/audience engagement metrics and cross-media proficiency.",
        ],
    },
    "Health and fitness": {
        "core_skills": [
            "Personal Training", "Nutrition", "Strength and Conditioning", "CPR",
            "First Aid", "Workout Programming", "Client Assessment", "Rehabilitation", "Wellness Coaching",
        ],
        "roles": ["Fitness Trainer", "Wellness Coach", "Strength & Conditioning Specialist"],
        "tips": [
            "List accredited certifications (NASM, ACE, ISSA, CPR/AED).",
            "Quantify client retention, transformation milestones, or group class sizes.",
        ],
    },
}


def clean_resume_text(text: str) -> str:
    """
    Clean resume text by removing URLs, non-ASCII noise, and redundant whitespace
    while preserving technical tokens such as C++, C#, .NET, and Node.js.
    """
    if not isinstance(text, str):
        return ""
    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    # Remove email addresses
    text = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w+\b", " ", text)
    # Remove RT / cc / social handles
    text = re.sub(r"\b(RT|cc)\b", " ", text)
    text = re.sub(r"@\S+", " ", text)
    # Remove non-ASCII characters while keeping printable ASCII
    text = text.encode("ascii", errors="ignore").decode("ascii")
    # Remove punctuation noise except characters meaningful in tech terms (+, #, ., /, -, _)
    text = re.sub(r"[^\w\s\+\#\.\-/]", " ", text)
    # Collapse redundant whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_category_skills_file() -> None:
    """Save the domain-specific skill knowledge base to models/category_skills.json."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with CATEGORY_SKILLS_PATH.open("w", encoding="utf-8") as f:
        json.dump(CATEGORY_KNOWLEDGE_BASE, f, indent=2)
    print(f"Saved category knowledge base to {CATEGORY_SKILLS_PATH}")


def train_and_save() -> None:
    """Train the calibrated career classifier and persist all model artifacts."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Training dataset not found at {DATA_PATH}")

    print(f"Loading dataset from {DATA_PATH}...")
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["Category", "Resume"]).copy()
    df["Category"] = df["Category"].astype(str).str.strip()
    df["cleaned_resume"] = df["Resume"].apply(clean_resume_text)
    df = df[df["cleaned_resume"].str.len() > 20].reset_index(drop=True)

    print(f"Loaded {len(df)} resumes across {df['Category'].nunique()} categories.")

    print(f"Loading SentenceTransformer '{EMBEDDING_MODEL_NAME}'...")
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)

    print("Generating dense semantic embeddings...")
    embeddings = embedder.encode(
        df["cleaned_resume"].tolist(),
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    )
    labels = df["Category"].values

    X_train, X_val, y_train, y_val = train_test_split(
        embeddings,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    print("Training CalibratedClassifierCV(LogisticRegression)...")
    base_lr = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42)
    clf = CalibratedClassifierCV(base_lr, cv=5, method="sigmoid")
    clf.fit(X_train, y_train)

    val_preds = clf.predict(X_val)
    val_acc = accuracy_score(y_val, val_preds)
    print(f"\nValidation Accuracy: {val_acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_val, val_preds, zero_division=0))

    # Refit on full dataset for production artifact
    print("Refitting calibrated classifier on full dataset...")
    full_clf = CalibratedClassifierCV(
        LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42),
        cv=5,
        method="sigmoid",
    )
    full_clf.fit(embeddings, labels)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(full_clf, CLASSIFIER_PATH)
    print(f"Saved trained classifier to {CLASSIFIER_PATH}")

    metadata = {
        "embedding_model": EMBEDDING_MODEL_NAME,
        "num_samples": int(len(df)),
        "num_categories": int(df["Category"].nunique()),
        "categories": sorted(df["Category"].unique().tolist()),
        "validation_accuracy": round(float(val_acc), 4),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved metadata to {METADATA_PATH}")

    build_category_skills_file()


if __name__ == "__main__":
    train_and_save()
