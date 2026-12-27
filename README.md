# 🎓 Student Performance Analyzer

**An intelligent academic performance analysis system that transforms student results into meaningful insights and personalized improvement strategies.**

## 📌 About the Project

Student Performance Analyzer is a Python-based desktop application designed to help students understand, evaluate, and improve their academic performance.

The application extracts academic data from result PDFs and Excel files, calculates GPA and grades, generates visual performance reports, and provides personalized study planning and career recommendations.

It combines data processing, visualization, database management, and AI-assisted functionality to make academic performance tracking easier and more insightful.

## ✨ Key Features

### 1. 🔐 User Authentication
- User registration and login system.
- Password validation and password visibility controls.
- Email OTP verification during registration.
- Individual student data management.

### 2. 📄 Result Upload & Processing
- Upload academic results in PDF or XLSX format.
- Convert PDF results into Excel spreadsheets.
- Extract subject-wise academic information.
- Process marks, credits, and subject details automatically.

### 3. 📊 Academic Performance Dashboard
- Automatic GPA and grade calculation.
- Subject-wise performance table.
- Identification of strongest and weakest subjects.
- Interactive visual representation of academic performance.

**Visualizations include:**
- Bar Chart – Marks per Subject.
- Pie Chart – Grade Distribution.
- Radar Chart – Subject Performance.
- Heatmap – Performance Consistency.
- Line Chart – GPA per Subject.
- Bullet Chart – Target vs Actual Performance.

### 4. 📅 Smart Study Planner
- Automatically generates a personalized 7-day study plan.
- Prioritizes subjects requiring improvement.
- Provides suggested topics and study tips.
- Includes relevant learning resources and video links.

### 5. 💼 Career Recommender
- Recommends potential career paths based on academic performance.
- Displays career compatibility scores.
- Highlights relevant subjects and skills.
- Provides suggested courses and learning resources.

### 6. 🧠 Motivation Lab – GPA Simulator
- Simulates GPA improvements based on hypothetical score increases.
- Allows students to set individual subject improvement percentages.
- Includes a target GPA feature.
- Visualizes the difference between current and projected GPA.
- Highlights skills associated with improved subjects.

### 7. 📋 Subject-Wise Detailed Analysis
- View individual subject performance by selecting it from the dashboard.
- Analyze theory, practical, and other assessment components.
- View percentage and performance visualizations.
- Receive AI-assisted academic improvement suggestions.

### 8. 💾 Database & Data Persistence
- SQLite database integration.
- Stores user information and academic results.
- Retrieves previously saved academic records.
- Supports persistent student performance tracking.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Tkinter | Desktop graphical user interface |
| SQLite | Database management |
| Matplotlib | Charts and visualizations |
| NumPy | Numerical computations |
| Pandas / Excel libraries | Spreadsheet data processing |
| PyMuPDF | PDF processing |
| Pillow (PIL) | Image processing |
| OpenAI API | AI-assisted academic suggestions |

## 🏗️ Project Architecture

The project follows a modular structure, separating the user interface, academic calculations, database operations, and supporting utilities.

```text
StudentPerformanceAnalyzer/
│
├── main.py
│
├── gui/
│   └── gui.py
│
├── core/
│   ├── pdf_csv_reader.py
│   ├── analyzer.py
│   ├── planner.py
│   ├── career.py
│   └── score_booster.py
│
├── db/
│   └── db.py
│
├── utils/
│   ├── chart_generator.py
│   ├── helpers.py
│   └── security.py
│
├── config/
│   └── constants.py
│
└── assets/
    └── images/
```

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or later.
- pip package manager.
- OpenAI API key for AI-assisted functionality.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project

```bash
cd StudentPerformanceAnalyzer
```

### Step 3: Install Dependencies

If a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

Otherwise, install the dependencies specified by the project.

### Step 4: Configure API Credentials

Configure your OpenAI API key in the application's configuration.

For security, avoid committing API keys or other sensitive credentials to GitHub.

### Step 5: Run the Application

```bash
python main.py
```

## 🔄 Application Workflow

1. **Register / Login:** Students create an account and access their dashboard.
2. **Upload Results:** Upload an academic result PDF or Excel file.
3. **Data Extraction:** Convert and extract subject-wise academic information.
4. **Performance Analysis:** Calculate grades, GPA, and subject performance.
5. **Visualization:** Generate charts and performance summaries.
6. **Personalized Guidance:** Access the study planner and career recommender.
7. **GPA Improvement:** Use the Motivation Lab to simulate academic improvements.
8. **Detailed Analysis:** Explore individual subject performance and suggestions.

## 🎯 Project Objectives

- Simplify academic performance tracking.
- Automate GPA and grade calculations.
- Identify academic strengths and weaknesses.
- Encourage structured and personalized learning.
- Help students explore suitable career opportunities.
- Motivate students to set and achieve academic goals.

## 🚀 Future Scope

- Comprehensive multi-semester performance comparison.
- Advanced academic trend analysis.
- Exportable PDF performance reports.
- Improved career recommendations using machine learning.
- More personalized AI-based learning recommendations.
- Integration with additional university result formats.

## 👨‍💻 Project Information

**Project Name:** Student Performance Analyzer  
**Category:** Desktop Application | Academic Analytics | AI-Assisted Learning  
**Language:** Python

---

*Student Performance Analyzer aims to bridge the gap between academic results and actionable learning insights, helping students make better academic decisions through data-driven analysis.*
