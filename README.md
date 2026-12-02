
<div align="center">

# ⚡ FitFusion AI

### Where AI Meets Human Performance

A RAG-powered fitness and nutrition assistant combining
Generative AI, domain-specific knowledge and interactive fitness tools.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square)
![FAISS](https://img.shields.io/badge/FAISS-6366F1?style=flat-square)
![Groq](https://img.shields.io/badge/Groq-F55036?style=flat-square)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white)

[Live Application](https://fitfusion-ai-gnhzxod6memtevjkjqvxes.streamlit.app/)

</div>

---

## 💡 About FitFusion AI

FitFusion AI is an intelligent fitness and nutrition platform
that combines Retrieval-Augmented Generation (RAG) with
practical fitness utilities.

The application retrieves relevant information from a dedicated
knowledge base and generates contextual responses using a
Groq-powered Large Language Model.

Its goal is to transform fitness information into accessible,
personalized and actionable guidance.

## 🚀 Live Demo

🔗 **Try the Application:** https://fitfusion-ai-gnhzxod6memtevjkjqvxes.streamlit.app/

## ✨ Core Capabilities

- **AI Fitness Assistant** — Context-aware fitness and nutrition conversations.
- **Semantic Retrieval** — FAISS-based knowledge retrieval.
- **Streaming Responses** — Real-time AI-generated answers.
- **Authentication** — Google OAuth and email/password login.
- **Conversation Management** — Persistent, user-specific chat history.
- **Modern Interface** — Custom-designed Streamlit application.

### Integrated Fitness Toolkit

| Module | Purpose |
|---|---|
| 🏋️ Workout Generator | Personalized workout plans |
| 🥗 Indian Diet Planner | Indian-focused meal planning |
| 📊 BMI Calculator | Body Mass Index calculation |
| 🔥 Calorie Calculator | Daily energy requirements |
| 🍗 Protein & Macro Calculator | Macronutrient requirements |
| 💧 Water Intake Calculator | Daily hydration estimation |

## 🧠 RAG Architecture

```mermaid
flowchart LR
    A[Knowledge Base] --> B[Text Chunking]
    B --> C[Embeddings]
    C --> D[(FAISS)]
    E[User Query] --> F[Semantic Retrieval]
    D --> F
    F --> G[Context Augmentation]
    G --> H[Groq LLM]
    H --> I[AI Response]
```

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Language | Python |
| AI Architecture | RAG |
| LLM | GPT-OSS |
| Inference | Groq |
| Orchestration | LangChain |
| Vector Search | FAISS |
| Database | MongoDB Atlas |
| Authentication | Google OAuth, Argon2 |
| Interface | Streamlit, CSS |
| Documents | PDF, DOCX, TXT |

## 📸 Application Preview

<!-- Add application screenshots here -->

## 📂 Project Structure

```text
FitFusion-AI/
├── .streamlit/
├── data/
│   └── raw/
├── src/
│   ├── rag.py
│   └── retrieval.py
├── app.py
├── style.css
├── fitness_tools.py
├── authentication_manager.py
├── database.py
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FitFusion-AI
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your `.env` file:

```env
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-20b
MONGODB_URI=your_connection_string
```

Configure Google OAuth credentials and prepare the knowledge
base using the project's ingestion workflow.

Launch the application:

```bash
streamlit run app.py
```

## 🔒 Security

- Argon2 password hashing
- Google OAuth authentication
- User-specific conversation storage
- Environment-based credential management

Never commit API keys or authentication secrets.

## 🔮 Roadmap

- Personalized fitness profiles
- Fitness progress tracking
- Advanced RAG evaluation
- Multilingual assistance
- Voice-enabled interaction

## ⚠️ Disclaimer

FitFusion AI provides general fitness and nutrition guidance
and is not a substitute for professional medical advice.

## 👨‍💻 Developer

**Sugansingh Kumaran**

[GitHub](https://github.com/sugansinghks?tab=repositories) |
[LinkedIn](https://www.linkedin.com/in/sugansingh-kumaran-998161218/) |
[Portfolio](http://127.0.0.1:5500/My_Portfolio-main/index.html)

---

<div align="center">

**FitFusion AI — Where Knowledge Becomes Action.**

⭐ Star this repository if you find it useful.

</div>
