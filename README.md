<div align="center">

# 🧠 ArchAItect

<img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&weight=600&size=28&duration=3000&pause=1000&color=6366F1&center=true&vCenter=true&random=false&width=600&lines=Design+System+Architectures+with+AI;Visualize+%E2%80%A2+Analyze+%E2%80%A2+Optimize;From+Requirements+to+Architecture" alt="Typing SVG" />

<br/>

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)

<br/>


[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg?style=flat-square)](https://github.com/yourusername/ai-architecture-designer/graphs/commit-activity)

<br/>

<p align="center">
  <strong>🚀 An AI-powered web platform to design, analyze, version, score, and improve system architectures automatically from project requirements.</strong>
</p>

<p align="center">
  <em>Perfect for developers, architects, and students who want to visualize system designs, compare architectural versions, estimate cloud costs, and continuously improve system quality using AI.</em>
</p>

<br/>

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">

</div>

<br/>

## ✨ Features

<table>
<tr>
<td width="50%">

### 📁 Project Management
- ✅ Create and manage multiple projects
- ✅ Define system requirements in natural language
- ✅ View all projects in a centralized dashboard

### 🧠 AI Architecture Generation
- ✅ Auto-generate architectures from requirements
- ✅ AI-powered explanations for each design
- ✅ Mermaid-based visual architecture diagrams

### 🔄 Architecture Versioning
- ✅ Maintain multiple versions per project
- ✅ View and compare specific versions
- ✅ Track added/removed/modified components

</td>
<td width="50%">

### ⭐ Quality Scoring
- ✅ **Scalability** analysis
- ✅ **Security** evaluation
- ✅ **Cost Efficiency** metrics
- ✅ **Reliability** assessment
- ✅ **Maintainability** scoring
- ✅ Visual dashboards with Chart.js

### 💰 Cloud Cost Estimation
- ✅ AI-based infrastructure cost estimation
- ✅ Early cost visibility to prevent over-provisioning

### 📄 Reports & Exports
- ✅ Download diagrams as SVG
- ✅ Generate detailed architecture reports
- ✅ Export AI explanations and evaluations

</td>
</tr>
</table>

<br/>

<div align="center">
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">
</div>

<br/>

## 🏗️ Tech Stack

<div align="center">

### Backend
[![Python](https://skillicons.dev/icons?i=python)](https://python.org)
[![FastAPI](https://skillicons.dev/icons?i=fastapi)](https://fastapi.tiangolo.com)
[![SQLite](https://skillicons.dev/icons?i=sqlite)](https://sqlite.org)

| Technology | Purpose |
|:----------:|:--------|
| **FastAPI** | High-performance API framework |
| **SQLAlchemy** | Database ORM |
| **JWT** | Secure authentication |
| **LangChain** | AI orchestration |
| **Groq (GPT-OSS-20B)** | Fast AI inference |
| **Mermaid** | Diagram generation |
| **LangGraph** | Agent pipeline test harness |

<br/>

### Frontend
[![HTML5](https://skillicons.dev/icons?i=html)](https://developer.mozilla.org/en-US/docs/Web/HTML)
[![CSS3](https://skillicons.dev/icons?i=css)](https://developer.mozilla.org/en-US/docs/Web/CSS)
[![JavaScript](https://skillicons.dev/icons?i=js)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)

| Technology | Purpose |
|:----------:|:--------|
| **HTML/CSS/JS** | Core web technologies |
| **Chart.js** | Interactive visualizations |
| **Mermaid.js** | Architecture diagrams |

</div>

<br/>

## 📁 Project Structure

```
🧠 ArchAItect/
│
├── 🔧 backend/
│   ├── 📂 app/
│   │   ├── 🔐 auth/          # Authentication logic
│   │   ├── 📋 projects/      # Project management
│   │   ├── 🤖 agents/        # AI agents
│   │   ├── ⚙️ core/          # Config and security (JWT, password hashing)
│   │   ├── 💾 db/            # Database models
│   │   └── 🚀 main.py        # FastAPI entry point
│   ├── 🧪 langgraph_pipeline_test.py   # LangGraph harness: runs all agents end to end
│   ├── 📊 run_pipeline_batch.py        # Runs the harness on 10 prompts and summarizes
│   └── 📜 requirements.txt
│
├── 🎨 frontend/
│   ├── 🏠 index.html         # Landing page
│   ├── 📂 html/
│   │   ├── 🔑 login.html
│   │   ├── 📝 register.html
│   │   ├── 📊 dashboard.html
│   │   └── 🏗️ project.html
│   ├── 🎨 css/
│   └── ⚡ js/
│
├── 🙈 .gitignore
└── 📖 README.md
```

<br/>

<div align="center">
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">
</div>

<br/>

## ⚙️ Installation & Setup

### Prerequisites

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![Node](https://img.shields.io/badge/HTTP_Server-Required-339933?style=flat-square)

<br/>

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/sagnik7081/ArchAItect.git
cd ArchAItect
```

### 2️⃣ Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3️⃣ Environment Configuration

Create a `.env` file in the backend directory:

```env
SECRET_KEY=your_super_secret_key_here
GROQ_API_KEY=your_groq_api_key_here
```

> 💡 Get your Groq API key from [console.groq.com](https://console.groq.com)

### 4️⃣ Run the Backend

```bash
uvicorn app.main:app --reload
```

🟢 **Backend running at:** `http://127.0.0.1:8000`

### 5️⃣ Frontend Setup

```bash
# In a new terminal, navigate to frontend
cd frontend

# Start HTTP server
python -m http.server 3000
```

🟢 **Frontend running at:** `http://127.0.0.1:3000/frontend`

<br/>

<div align="center">
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">
</div>

<br/>

## 🧪 Usage Flow

<div align="center">

```mermaid
graph LR
    A[🏠 Homepage] --> B[🔐 Login/Register]
    B --> C[📊 Dashboard]
    C --> D[➕ Create Project]
    D --> E[📝 Enter Requirements]
    E --> F[🧠 Generate Architecture]
    F --> G[📈 View & Score]
    G --> H[🔄 Improve with AI]
    H --> I[📥 Export Reports]
    
    style A fill:#6366f1,stroke:#4f46e5,color:#fff
    style F fill:#10b981,stroke:#059669,color:#fff
    style I fill:#f59e0b,stroke:#d97706,color:#fff
```

</div>

<br/>

| Step | Action | Description |
|:----:|:-------|:------------|
| 1️⃣ | **Open Homepage** | Navigate to `index.html` |
| 2️⃣ | **Authenticate** | Register or Login to your account |
| 3️⃣ | **Create Project** | Start a new architecture project |
| 4️⃣ | **Enter Requirements** | Describe your system in natural language |
| 5️⃣ | **Generate** | Let AI create your architecture |
| 6️⃣ | **Analyze** | View diagrams, explanations & quality scores |
| 7️⃣ | **Iterate** | Improve architecture using AI suggestions |
| 8️⃣ | **Compare** | Review different architecture versions |
| 9️⃣ | **Export** | Download reports, diagrams & documentation |

<br/>

## 📊 Evaluation

<div align="center">

| Metric | Result |
|:------:|:-------|
| 🧪 **Test Harness** | LangGraph graph chaining the agents as nodes |
| 📝 **Prompts Tested** | 10 varied project descriptions |
| ✅ **Completed** | 9 of 10 ran all 7 stages with valid output |
| ⏱️ **Median Time** | 47 s end to end |
| ⚠️ **Failure** | 1 run stopped at Groq's free-tier daily token limit |

</div>

The harness records per-stage latency and output validity. To reproduce:

```bash
cd backend
python langgraph_pipeline_test.py          # one run
python run_pipeline_batch.py --pause 20    # 10 prompts
```

## 🔐 Security

<div align="center">

| Feature | Implementation |
|:-------:|:---------------|
| 🔑 **Authentication** | JWT-based secure tokens |
| 🛡️ **API Security** | Protected routes via FastAPI dependencies |
| 💾 **Token Storage** | Browser localStorage |
| 🔒 **Password** | Secure hashing with bcrypt |

</div>

<br/>

<div align="center">
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">
</div>

<br/>

## 🚀 Roadmap

<div align="center">

| Status | Feature |
|:------:|:--------|
| 🔲 | Role-based access control (RBAC) |
| 🔲 | Multi-cloud cost estimation (AWS, GCP, Azure) |
| 🔲 | Export diagrams as PNG/PDF |
| 🔲 | Real-time team collaboration |
| 🔲 | Docker containerization |
| 🔲 | Cloud deployment guides |
| 🔲 | API rate limiting |
| 🔲 | Architecture templates library |

</div>

<br/>

## 🤝 Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<br/>

## 📬 Contact

<div align="center">

### 👨‍💻 Sagnik Ghosh

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/sagnik-ghosh-a8a57b2a9/)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/sagnik7081)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:sagnik7081@gmail.com)

<br/>

**🎓 B.Tech – Electronics & Computer Science Engineering**

*Focused on AI systems, backend development, and scalable architectures*

</div>

<br/>

<div align="center">
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%">
</div>

<br/>

## ⭐ Show Your Support

<div align="center">

If this project helped you, please consider giving it a ⭐!

<br/>

[![Star History Chart](https://api.star-history.com/svg?repos=sagnik7081/ArchAItect&type=Date)](https://star-history.com/#yourusername/ai-architecture-designer&Date)

</div>

<br/>

---

<div align="center">

**Made with ❤️ and 🧠 AI**

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=100&section=footer" width="100%"/>

</div>
