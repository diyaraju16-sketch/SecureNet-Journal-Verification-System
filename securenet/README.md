# SecureNet – Advanced Phishing Detection

## I. Project Overview
### 1.1 Project Title
**SecureNet – Advanced Phishing Detection**

### 1.2 Problem Statement
Phishing attacks exploit users and organizations by tricking them into visiting malicious URLs or sharing sensitive information. The impact includes financial loss, identity theft, data breaches, and reputational damage. Many users lack tools that quickly assess risk and provide clear guidance. SecureNet addresses this by delivering an accessible, web-based phishing detection system with transparent results and user history.

### 1.3 Project Objectives (SMART)
- Detect and classify submitted URLs as safe or phishing with at least 90% accuracy on a held-out validation set by the end of Sprint 3.
- Provide prediction results within 2 seconds for 95% of user submissions under normal load.
- Enable secure user registration, login, and profile management by the end of Sprint 1.
- Maintain a complete prediction history for each user by the end of Sprint 2.
- Deliver a working prototype with end-to-end flow (submit → predict → history) by the end of Sprint 3.

### 1.4 Scope of Work
**Included**
- Web application for user authentication, URL submission, and prediction display.
- Prediction history and user dashboard.
- Admin management of users and model-related records.
- Basic security controls (session management, input validation, access control).

**Excluded**
- Full email gateway integration or enterprise SOC tooling.
- Real-time browser extension deployment.
- Multi-language UI and mobile apps (future work).

### 1.5 Course Outcomes Mapping
- **CO1 (Understand):** Identify a real-life cybersecurity problem (phishing) that affects society/industry.
- **CO2 (Apply):** Gather and apply requirements from users and stakeholders.
- **CO3 (Apply):** Use Agile/Scrum methodology to plan and execute development.
- **CO4 (Analyze):** Analyze requirements and design system artifacts (ER/class/activity diagrams, wireframes).
- **CO5 (Evaluate):** Test modules across development stages.
- **CO6 (Create):** Build and integrate multiple modules into a working product.
- **CO7 (Apply):** Document and prepare the project for deployment.

---

## II. Requirements Gathering and Analysis
### 2.1 Stakeholder Analysis
**Stakeholders & Needs**
- **End Users/Students:** Simple URL check, clear results, privacy, and history.
- **Security Analysts/Faculty:** Reliable detection and explainable outcomes.
- **Project Team:** Maintainable codebase and reproducible experiments.
- **Administrators:** User management and system monitoring.

**Requirement Gathering Methods**
- Short interviews with potential users and faculty.
- Survey feedback on phishing awareness.
- Review of academic literature and public phishing datasets.

### 2.2 Requirements Lists and Definition
**User Stories (Functional Flow)**
1. As a user, I want to register and log in so I can access the system.
2. As a user, I want to submit a URL for analysis so I can know if it is phishing.
3. As a user, I want to see the prediction result with confidence so I can decide what to do.
4. As a user, I want a history of my submissions so I can track past checks.
5. As an admin, I want to view user activity and submissions for oversight.

**Functional Requirements**
- User registration, login, logout, and profile management.
- URL submission and validation.
- Phishing prediction service and result display.
- Prediction history and detail view.
- Admin oversight of users and submissions.

**Non‑Functional Requirements**
- Response time under 2 seconds for typical requests.
- Secure session handling and access control.
- Usability: clear UI and straightforward workflow.
- Reliability: 99% uptime during normal usage.

**Prioritization (MoSCoW)**
- **Must:** Authentication, URL submission, prediction results, history.
- **Should:** Confidence scores, admin dashboard.
- **Could:** Model explanations and risk tips.
- **Won’t (now):** Browser extension, email gateway integration.

### 2.3 Use Case Diagrams
- **Primary Use Cases:** Register/Login, Submit URL, View Result, View History.
- **Admin Use Cases:** Manage Users, Review Submissions.
(Use case diagrams are prepared as part of Sprint 2 design artifacts.)

---

## III. Project Planning and Execution
### 3.1 Project Methodology
**Agile Scrum** was chosen to allow iterative delivery, fast feedback, and continuous improvement of the phishing detection workflow.

### 3.2 Role Definition
- **Product Owner:** Defines requirements, validates deliverables.
- **Scrum Master:** Facilitates sprint activities and removes blockers.
- **Developers:** Implement backend, frontend, and ML integration.
- **Tester/QA:** Plans and executes testing at each stage.

### 3.3 Sprint Planning
- **Sprint Duration:** 2 weeks each.
- **Sprint Goals:** Defined during sprint planning with user story acceptance criteria.
- **Backlog Creation:** Product backlog created from user stories; sprint backlog refined each sprint.

**Initial Sprint Plan (First 3 Sprints)**
- **Sprint 1:** Authentication, basic UI, database models.
- **Sprint 2:** URL submission, prediction flow, history storage.
- **Sprint 3:** UI polish, admin views, testing, prototype demo.

### 3.4 Sprint Backlog Management
Backlog items are prioritized by value, risk, and dependencies. Refinement sessions are held weekly to update estimates and acceptance criteria.

### 3.5 Burn‑Down Charts
- Completed sprint burn‑down charts are maintained to visualize progress.
- An ideal burn‑down chart is prepared for the full project plan.

### 3.6 Task Division
Tasks are assigned based on skill strengths (backend, UI, data/model integration) with pair reviews for quality.

---

## IV. Design and Development (After 3 Sprints)
### 4.1 Design Artifacts
- ER diagram for users, submissions, and prediction history.
- Class and activity diagrams for the submission‑prediction workflow.
- Wireframes for login, dashboard, submission, and history pages.

### 4.2 Technology Stack
- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript (templated UI)
- **Database:** SQLite (development)
- **Tools:** Git, VS Code

**Rationale:** Django enables rapid development, built‑in security features, and scalable MVC structure.

### 4.3 Development Progress
- Authentication and user management completed.
- Submission and prediction pipeline integrated with history tracking.
- UI refined for dashboard and detail views.
- Challenges: dataset consistency and input validation; resolved by data cleaning and robust validation.

---

## V. Project Artifacts & Deliverables (After 3 Sprints)
### 5.1 Expected Deliverables
- Completed user stories for authentication, submission, result, and history.
- Working web prototype with core functionality.
- Design documents (ER/class/activity diagrams, wireframes).
- Test cases and test reports.

### 5.2 Project Timeline (Preliminary)
- **Week 1–2:** Sprint 1 (auth, base UI, models)
- **Week 3–4:** Sprint 2 (submission, prediction, history)
- **Week 5–6:** Sprint 3 (admin, testing, demo)

---

## VI. Project Demonstration (if applicable)
A working prototype demonstrates:
- Login/registration
- URL submission
- Prediction results
- User prediction history

---

## VII. Questions and Answers
Be prepared to discuss:
- Scope and requirements choices
- Scrum planning and sprint outcomes
- Testing strategy and results
- Challenges and mitigations

---

## Key Considerations
- Use clear and concise language in presentations.
- Include visual aids such as diagrams and charts.
- Maintain a Scrum book with meeting notes and outcomes.
- Rehearse the demo to ensure smooth delivery.
