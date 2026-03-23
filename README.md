# 🚀 CoFoundrAI – Intelligent Startup Validation & Automation Backend

CoFoundrAI is a scalable AI-powered backend system designed to analyze, validate, and enhance startup ideas using multi-agent intelligence, automated workflows, and multi-model LLM orchestration.

It combines modern backend engineering with AI-driven decision-making to help founders transform raw ideas into actionable insights, reports, and outreach campaigns.

---

## 🧠 Core Features

* 🤖 **Multi-Agent AI System**

  * Idea refinement agent
  * Critic agent for validation and improvement

* 🔀 **Smart LLM Routing (MCP System)**

  * Dynamically selects between providers like Gemini, Claude, and Groq
  * Optimized for performance, cost, and reliability

* 📊 **Startup Idea Analysis**

  * Validates feasibility, scalability, and innovation
  * Generates structured insights and recommendations

* 📄 **Automated PDF Report Generation**

  * Professional startup reports with charts and architecture diagrams

* 📧 **AI Email Automation**

  * Personalized email generation and sending

* 💼 **LinkedIn Automation**

  * AI-generated content and posting workflows

* 🧩 **Modular Architecture**

  * Clean separation of agents, services, schemas, and utilities

---

## 🏗️ Project Structure

```
startup-ai-backend/
│
├── main.py                  # FastAPI entry point
├── agents/                  # AI agents (critic, refiner)
├── orchestrator/            # Agent workflow management
├── services/                # Core services (LLM, email, PDF, LinkedIn)
│   ├── mcp/                 # Multi-provider AI routing
│   ├── email/               # Email automation
│   ├── linkedin/            # LinkedIn automation
│   ├── pdf/                 # Report generation
│
├── learning/                # Feedback & learning system
├── schemas/                 # Input validation schemas
├── utils/                   # Helper utilities
├── models/                  # Data models
├── cache/                   # Cached responses
├── reports/                 # Generated reports
├── images/                  # Generated assets
└── auth/                    # Authentication (Google OAuth)
```

---

## ⚙️ Tech Stack

* **Backend Framework:** FastAPI
* **Programming Language:** Python
* **AI Providers:** Gemini, Claude, Groq
* **Architecture:** Modular + Microservice-style
* **Data Storage:** SQLite (local), caching layer
* **Automation:** Email + LinkedIn APIs

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/cofoundrai-backend.git
cd cofoundrai-backend
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate      # (Windows)
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Configure Environment Variables

Create a `.env` file:

```
GOOGLE_API_KEY=your_key
GEMINI_API_KEY=your_key
CLAUDE_API_KEY=your_key
GROQ_API_KEY=your_key
```

### 5️⃣ Run the Server

```bash
uvicorn main:app --reload
```

---

## 📡 API Endpoints

| Endpoint       | Description             |
| -------------- | ----------------------- |
| `/`            | Health check            |
| `/mcp/metrics` | LLM performance metrics |

---

## 🧠 How It Works

1. User submits a startup idea
2. Multi-agent system analyzes and refines it
3. MCP router selects optimal AI provider
4. System generates:

   * Insights
   * Reports
   * Outreach content
5. Optional automation:

   * Email campaigns
   * LinkedIn posts

---

## 📈 Key Highlights

* Scalable backend architecture
* Intelligent AI routing system
* End-to-end startup validation pipeline
* Production-ready modular design

---

## 🤝 Contributing

Contributions are welcome!
Feel free to fork the repo and submit pull requests.

---

## 📜 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Gunaal R R**
AI Engineer & Full Stack Developer

Building intelligent systems that scale, adapt, and solve real-world problems.
