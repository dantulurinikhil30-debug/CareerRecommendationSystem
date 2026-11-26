"""
NLP Skill Extractor & Resume Analyzer.
Uses spaCy PhraseMatcher (300+ curated skills) and the trained SentenceTransformer +
CalibratedClassifierCV pipeline to produce top career predictions, skill gaps,
a 0-100 resume strength score, and actionable improvement suggestions.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import spacy
from spacy.matcher import PhraseMatcher

from train_model import CATEGORY_KNOWLEDGE_BASE, CATEGORY_SKILLS_PATH, clean_resume_text

# Comprehensive 320+ skill dictionary spanning technical, analytical, cloud,
# database, management, engineering, legal, creative, and domain skills.
SKILL_DICTIONARY: List[str] = [
    # Programming Languages
    "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript", "Go", "Golang",
    "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "MATLAB", "Perl",
    "Bash", "Shell Scripting", "PowerShell", "SQL", "PL/SQL", "T-SQL", "ABAP",
    "Solidity", "Dart", "Groovy", "Objective-C", "Assembly", "VBA",
    # Web & Frontend
    "HTML", "HTML5", "CSS", "CSS3", "SASS", "SCSS", "Bootstrap", "Tailwind CSS",
    "React", "React.js", "Next.js", "Angular", "Vue.js", "jQuery", "Redux",
    "Webpack", "Vite", "Responsive Design", "UI/UX", "Figma", "Adobe XD",
    "Sketch", "GraphQL", "WebSockets", "AJAX", "JSON", "XML",
    # Java & .NET & Backend Frameworks
    "Spring", "Spring Boot", "Spring MVC", "Spring Security", "Hibernate", "JPA",
    "Maven", "Gradle", "Jakarta EE", "Servlets", "JSP", "JUnit", "Mockito",
    "TestNG", ".NET", ".NET Core", "ASP.NET", "ASP.NET Core", "Entity Framework",
    "LINQ", "MVC", "WCF", "WPF", "Django", "Flask", "FastAPI", "Node.js",
    "Express.js", "NestJS", "Ruby on Rails", "Laravel", "REST API", "RESTful APIs",
    "Microservices", "gRPC", "SOAP", "Apache Tomcat", "Nginx",
    # Data Science, ML & AI
    "Machine Learning", "Deep Learning", "Natural Language Processing", "NLP",
    "Computer Vision", "Reinforcement Learning", "Generative AI", "LLMs",
    "Pandas", "NumPy", "SciPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    "XGBoost", "LightGBM", "CatBoost", "Hugging Face", "Transformers", "spaCy",
    "NLTK", "OpenCV", "Feature Engineering", "Model Deployment", "MLOps",
    "MLflow", "Statistics", "Statistical Modeling", "Hypothesis Testing",
    "A/B Testing", "Time Series", "Forecasting", "Recommender Systems",
    "Data Science", "Data Mining", "Predictive Modeling",
    # Data Engineering, Big Data & BI
    "ETL", "ELT", "Data Warehousing", "Data Modeling", "Data Pipeline",
    "Apache Spark", "PySpark", "Hadoop", "HDFS", "MapReduce", "Hive", "Pig",
    "Kafka", "Apache Kafka", "Airflow", "Apache Airflow", "Informatica", "Talend",
    "SSIS", "SSRS", "SSAS", "Snowflake", "Redshift", "BigQuery", "Databricks",
    "HBase", "Sqoop", "Flume", "Tableau", "Power BI", "Looker", "QlikView",
    "Data Visualization", "Matplotlib", "Seaborn", "Plotly", "Excel",
    "Advanced Excel", "Pivot Tables", "Data Analysis",
    # Databases
    "MySQL", "PostgreSQL", "Oracle", "SQL Server", "MS SQL Server", "MongoDB",
    "Redis", "Cassandra", "Elasticsearch", "DynamoDB", "Firebase", "SQLite",
    "MariaDB", "Neo4j", "Database Administration", "Performance Tuning",
    "Query Optimization", "Backup and Recovery", "Indexing",
    # Cloud & DevOps
    "AWS", "Amazon Web Services", "Azure", "Microsoft Azure", "GCP",
    "Google Cloud Platform", "Docker", "Kubernetes", "Jenkins", "GitLab CI",
    "GitHub Actions", "CI/CD", "Terraform", "Ansible", "Chef", "Puppet",
    "CloudFormation", "Helm", "Prometheus", "Grafana", "ELK Stack", "Splunk",
    "Datadog", "Linux", "Ubuntu", "CentOS", "Git", "GitHub", "GitLab",
    "Bitbucket", "SVN", "Serverless", "AWS Lambda", "EC2", "S3", "RDS", "IAM",
    # Testing & QA
    "Manual Testing", "Automation Testing", "Selenium", "Selenium WebDriver",
    "Cypress", "Playwright", "Appium", "Cucumber", "BDD", "TDD", "Postman",
    "REST Assured", "JMeter", "LoadRunner", "Test Cases", "Regression Testing",
    "Smoke Testing", "Sanity Testing", "Integration Testing", "Unit Testing",
    "API Testing", "Performance Testing", "Bug Tracking", "JIRA", "Bugzilla",
    "SDLC", "STLC", "Quality Assurance",
    # Security & Networking
    "Network Security", "Cybersecurity", "Information Security", "Firewalls",
    "VPN", "IDS/IPS", "SIEM", "TCP/IP", "DNS", "DHCP", "HTTP/HTTPS", "SSL/TLS",
    "Cisco", "CCNA", "CCNP", "Penetration Testing", "Vulnerability Assessment",
    "Ethical Hacking", "OWASP", "IAM", "OAuth2", "JWT", "Cryptography",
    "Incident Response", "SOC", "Wireshark", "Nmap", "Metasploit",
    # Blockchain
    "Blockchain", "Ethereum", "Smart Contracts", "Web3", "Web3.js", "Ethers.js",
    "Hyperledger", "Truffle", "Hardhat", "IPFS", "DeFi", "NFT",
    # SAP & ERP
    "SAP", "SAP HANA", "SAP S/4HANA", "SAP Fiori", "SAP SD", "SAP MM",
    "SAP FICO", "SAP PP", "ODATA", "IDoc", "BAPI", "ERP", "Salesforce",
    # Business, PMO, Operations, HR, Sales
    "Requirements Gathering", "BRD", "FRD", "User Stories", "Use Cases",
    "Agile", "Scrum", "Kanban", "Waterfall", "Project Management", "PMP",
    "Risk Management", "Budgeting", "Stakeholder Management", "MS Project",
    "Resource Planning", "KPIs", "Financial Modeling", "Gap Analysis",
    "Process Improvement", "Six Sigma", "Lean", "Lean Manufacturing",
    "Supply Chain", "Inventory Management", "Vendor Management",
    "Operations Management", "Logistics", "Procurement",
    "Recruitment", "Talent Acquisition", "Onboarding", "Employee Relations",
    "HRIS", "Workday", "Performance Management", "Payroll", "Training and Development",
    "B2B Sales", "B2C Sales", "Lead Generation", "CRM", "HubSpot",
    "Negotiation", "Account Management", "Pipeline Management", "Cold Calling",
    "Client Relationship", "Revenue Growth", "Business Development",
    # Engineering (Mechanical, Civil, Electrical)
    "AutoCAD", "SolidWorks", "CATIA", "ANSYS", "Creo", "Autodesk Inventor",
    "Revit", "STAAD Pro", "BIM", "MATLAB", "Simulink", "PLC", "SCADA",
    "AutoCAD Electrical", "Thermodynamics", "Fluid Mechanics", "GD&T",
    "CAD", "CAM", "FEA", "CFD", "Quality Control", "Structural Analysis",
    "Quantity Surveying", "Construction Management", "Concrete Design",
    "Circuit Design", "Power Systems", "Embedded Systems", "PCB Design",
    "Control Systems", "Microcontrollers", "Arduino", "Raspberry Pi", "VHDL", "Verilog",
    # Legal, Arts, Health & Fitness
    "Legal Research", "Litigation", "Contract Drafting", "Corporate Law",
    "Compliance", "Arbitration", "Legal Writing", "Due Diligence",
    "Case Management", "Graphic Design", "Adobe Photoshop", "Adobe Illustrator",
    "Adobe Premiere Pro", "After Effects", "InDesign", "Typography", "Branding",
    "Visual Storytelling", "Content Creation", "Video Editing", "Copywriting",
    "Personal Training", "Nutrition", "Strength and Conditioning", "CPR",
    "First Aid", "Workout Programming", "Client Assessment", "Rehabilitation",
    "Wellness Coaching", "Communication", "Team Leadership", "Problem Solving",
]

ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "configured", "created",
    "decreased", "delivered", "deployed", "designed", "developed", "drove",
    "engineered", "enhanced", "established", "executed", "generated", "implemented",
    "improved", "increased", "launched", "led", "managed", "migrated", "optimized",
    "orchestrated", "pioneered", "reduced", "refactored", "resolved", "scaled",
    "spearheaded", "streamlined", "tested", "trained",
}

SECTION_PATTERNS: Dict[str, List[str]] = {
    "Experience": [r"\b(experience|work history|employment|internship|professional experience)\b"],
    "Education": [r"\b(education|university|college|bachelor|master|b\.tech|m\.tech|b\.sc|m\.sc|mba|degree)\b"],
    "Projects": [r"\b(projects|academic projects|personal projects|key projects)\b"],
    "Skills": [r"\b(skills|technical skills|core competencies|technologies|proficiencies)\b"],
}


def _load_spacy_nlp() -> spacy.language.Language:
    """Load en_core_web_sm, downloading or falling back gracefully if unavailable."""
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        try:
            spacy.cli.download("en_core_web_sm")
            return spacy.load("en_core_web_sm")
        except Exception:
            return spacy.blank("en")


class ResumeAnalyzer:
    """Performs semantic career classification, spaCy skill extraction, and scoring."""

    def __init__(self, classifier: Any, embedder: Any) -> None:
        self.classifier = classifier
        self.embedder = embedder
        self.nlp = _load_spacy_nlp()
        self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")

        # Deduplicate while preserving canonical casing
        self.canonical_skills: Dict[str, str] = {}
        patterns = []
        for skill in SKILL_DICTIONARY:
            key = skill.lower()
            if key not in self.canonical_skills:
                self.canonical_skills[key] = skill
                patterns.append(self.nlp.make_doc(skill))
        self.matcher.add("SKILLS", patterns)

        if CATEGORY_SKILLS_PATH.exists():
            with CATEGORY_SKILLS_PATH.open("r", encoding="utf-8") as f:
                self.category_kb: Dict[str, Dict[str, List[str]]] = json.load(f)
        else:
            self.category_kb = CATEGORY_KNOWLEDGE_BASE

    def extract_skills(self, raw_text: str) -> List[str]:
        """Extract canonical skills using spaCy PhraseMatcher."""
        doc = self.nlp(raw_text)
        matches = self.matcher(doc)
        found: Dict[str, str] = {}
        for _, start, end in matches:
            span_text = doc[start:end].text.strip().lower()
            canonical = self.canonical_skills.get(span_text, doc[start:end].text.strip())
            found[canonical.lower()] = canonical

        # Also check special tech tokens that tokenizers sometimes split (C++, C#, .NET, CI/CD)
        lower_text = raw_text.lower()
        special_tokens = [
            ("c++", "C++"),
            ("c#", "C#"),
            (".net", ".NET"),
            ("ci/cd", "CI/CD"),
            ("node.js", "Node.js"),
            ("react.js", "React.js"),
            ("ui/ux", "UI/UX"),
        ]
        for token, canonical in special_tokens:
            if re.search(rf"(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])", lower_text):
                found[canonical.lower()] = canonical

        return sorted(found.values(), key=str.lower)

    def _detect_sections(self, raw_text: str) -> Tuple[List[str], List[str]]:
        lower_text = raw_text.lower()
        present: List[str] = []
        missing: List[str] = []
        for section, patterns in SECTION_PATTERNS.items():
            if any(re.search(pat, lower_text) for pat in patterns):
                present.append(section)
            else:
                missing.append(section)
        return present, missing

    def _compute_resume_score(
        self,
        raw_text: str,
        extracted_skills: List[str],
        core_skills: List[str],
        missing_sections: List[str],
    ) -> Tuple[int, int, int]:
        """
        Compute Resume Strength Score (0-100):
        - Skill coverage vs top category core skills + breadth (max 45 pts)
        - Section completeness across Experience, Education, Projects, Skills (max 30 pts)
        - Quantified achievements (numbers/%) & action verbs (max 25 pts)
        """
        extracted_lower = {s.lower() for s in extracted_skills}
        core_lower = [s.lower() for s in core_skills]

        if core_lower:
            matched_core = sum(1 for s in core_lower if s in extracted_lower)
            core_ratio = matched_core / len(core_lower)
        else:
            core_ratio = min(1.0, len(extracted_skills) / 10.0)

        breadth_bonus = min(1.0, len(extracted_skills) / 12.0)
        skill_points = round(30 * core_ratio + 15 * breadth_bonus)

        present_sections = len(SECTION_PATTERNS) - len(missing_sections)
        section_points = round(30 * (present_sections / len(SECTION_PATTERNS)))

        # Quantified metrics (percentages, dollar amounts, numbers with units/counts)
        quant_matches = re.findall(r"\b\d+(?:\.\d+)?%|\$\d+|\b\d+\+?\s*(?:users|clients|projects|months|years|x|ms|gb|tb|k)\b", raw_text.lower())
        quant_count = len(quant_matches)

        words = set(re.findall(r"[a-z]+", raw_text.lower()))
        verb_count = len(words.intersection(ACTION_VERBS))

        quant_points = min(13, quant_count * 3)
        verb_points = min(12, verb_count * 2)
        impact_points = quant_points + verb_points

        total_score = max(15, min(100, skill_points + section_points + impact_points))
        return total_score, quant_count, verb_count

    def analyze(self, resume_text: str) -> Dict[str, Any]:
        """Run full career prediction, skill gap, scoring, and suggestion pipeline."""
        cleaned = clean_resume_text(resume_text)
        if not cleaned:
            cleaned = resume_text.strip()

        embedding = self.embedder.encode([cleaned], normalize_embeddings=True)
        probs = self.classifier.predict_proba(embedding)[0]
        classes = self.classifier.classes_

        top_indices = np.argsort(probs)[::-1][:3]
        top_careers: List[Dict[str, Any]] = []
        for idx in top_indices:
            cat = str(classes[idx])
            conf = round(float(probs[idx]) * 100.0, 1)
            cat_info = self.category_kb.get(cat, {})
            roles = cat_info.get("roles", [f"{cat} Specialist", f"Senior {cat}"])
            top_careers.append({
                "category": cat,
                "confidence": conf,
                "roles": roles,
            })

        top_category = top_careers[0]["category"] if top_careers else "General"
        top_info = self.category_kb.get(top_category, {})
        core_skills = top_info.get("core_skills", [])

        extracted_skills = self.extract_skills(resume_text)
        extracted_lower = {s.lower() for s in extracted_skills}

        missing_skills = [s for s in core_skills if s.lower() not in extracted_lower]

        _, missing_sections = self._detect_sections(resume_text)
        resume_score, quant_count, verb_count = self._compute_resume_score(
            resume_text, extracted_skills, core_skills, missing_sections
        )

        suggestions: List[str] = []
        if missing_skills:
            top_gaps = ", ".join(missing_skills[:5])
            suggestions.append(
                f"To strengthen your fit for {top_category}, consider gaining or highlighting: {top_gaps}."
            )
        if missing_sections:
            suggestions.append(
                f"Add clearly labeled section(s) for {', '.join(missing_sections)} to improve ATS readability."
            )
        if quant_count < 2:
            suggestions.append(
                "Add measurable metrics (e.g., percentages, latency/cost reductions, user counts) to project and work outcomes."
            )
        if verb_count < 4:
            suggestions.append(
                "Start bullet points with strong action verbs such as Architected, Automated, Optimized, or Delivered."
            )
        for tip in top_info.get("tips", []):
            if len(suggestions) < 5:
                suggestions.append(tip)

        return {
            "top_careers": top_careers,
            "extracted_skills": extracted_skills,
            "missing_skills": missing_skills,
            "resume_score": resume_score,
            "suggestions": suggestions,
        }
