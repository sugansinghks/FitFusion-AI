
<div align="center">

# ⚡ FitFusion AI

### Where AI Meets Human Performance

An intelligent fitness and nutrition assistant powered by
Retrieval-Augmented Generation (RAG), Generative AI
and integrated fitness tools.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge)
![FAISS](https://img.shields.io/badge/FAISS-6366F1?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)

[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_FitFusion_AI-6366F1?style=for-the-badge&logo=streamlit&logoColor=white)](https://fitfusion-ai-gnhzxod6memtevjkjqvxes.streamlit.app/)

**Retrieve Knowledge · Generate Intelligence · Empower Decisions**

</div>

---

## 💡 Project Overview

FitFusion AI is an AI-powered fitness and nutrition platform
that brings intelligent conversations and practical fitness
utilities into a unified application.

Using Retrieval-Augmented Generation (RAG), the application
retrieves relevant information from a domain-specific knowledge
base and generates context-aware responses through a Groq-powered
Large Language Model.

The platform goes beyond conventional chatbots by combining
knowledge retrieval, conversational intelligence and personalized
fitness tools.

## 🚀 Live Demo

Explore FitFusion AI directly in your browser:

🔗 [Launch FitFusion AI](https://fitfusion-ai-gnhzxod6memtevjkjqvxes.streamlit.app/)

## ✨ Core Features

- **Intelligent Fitness Assistant** — Context-aware fitness and nutrition conversations.
- **RAG-Based Knowledge Retrieval** — Semantic document search using FAISS.
- **Real-Time Streaming** — Progressive AI response generation.
- **User Authentication** — Google OAuth and email/password login.
- **Chat Management** — User-specific conversations and persistent chat history.
- **Modern User Interface** — Custom-designed dark theme with interactive navigation.

## 🏋️ Integrated Fitness Toolkit

| Feature | Functionality |
|---|---|
| 🏋️ Workout Generator | Personalized workout planning |
| 🥗 Indian Diet Planner | Indian-focused nutrition and meal planning |
| 📊 BMI Calculator | Body Mass Index calculation |
| 🔥 Calorie Calculator | Daily calorie requirement estimation |
| 🍗 Protein & Macro Calculator | Protein, carbohydrate and fat calculations |
| 💧 Water Intake Calculator | Daily hydration requirement estimation |

## 🧠 RAG Architecture

```mermaid
flowchart TD
    A[Fitness and Nutrition Documents] --> B[Document Processing]
    B --> C[Text Chunking]
    C --> D[Vector Embeddings]
    D --> E[(FAISS Vector Store)]

    F[User Query] --> G[Semantic Retrieval]
    E --> G
    G --> H[Context Augmentation]
    H --> I[Groq LLM]
    I --> J[AI Response]
    J --> K[Streamlit Interface]
    K <--> L[(MongoDB Atlas)]
```

### How It Works

1. Fitness and nutrition documents are processed and split into text chunks.
2. Text chunks are converted into vector embeddings.
3. FAISS retrieves relevant information based on semantic similarity.
4. Retrieved context is combined with the user's query and conversation history.
5. The Groq-hosted LLM generates a contextual response.
6. Responses are streamed through the Streamlit interface.
7. User conversations are stored in MongoDB Atlas.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Architecture | Retrieval-Augmented Generation |
| Language Model | GPT-OSS |
| LLM Inference | Groq API |
| LLM Framework | LangChain |
| Vector Search | FAISS |
| Document Formats | PDF, DOCX, TXT |
| Database | MongoDB Atlas |
| Authentication | Google OAuth, Email/Password |
| Password Hashing | Argon2 |
| User Interface | Streamlit, Custom CSS |
| Environment Management | python-dotenv |
| Deployment | Streamlit Community Cloud |
| Version Control | Git & GitHub |

## 📸 Application Preview

<!-- Add your application screenshots here -->

## 📂 Project Structure

```text
FitFusion-AI/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── raw/
│
├── src/
│   ├── rag.py
│   └── retrieval.py
│
├── app.py
├── style.css
├── fitness_tools.py
├── authentication_manager.py
├── database.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FitFusion-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
MONGODB_URI=your_mongodb_connection_string
```

Configure Google OAuth credentials according to the
authentication implementation.

### 5. Prepare the knowledge base

Place fitness and nutrition documents inside `data/raw/`
and prepare the vector index using the project's
document ingestion workflow.

### 6. Run the application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## 🔐 Authentication & Data Security

- Google OAuth authentication.
- Email and password-based registration and login.
- Argon2 password hashing.
- MongoDB-backed user and conversation management.
- Environment-based credential configuration.

Never commit API keys, database credentials or OAuth
secrets to GitHub.

## 🎯 Key Engineering Highlights

- End-to-end RAG pipeline development.
- Semantic search and vector indexing.
- Domain-specific knowledge retrieval.
- LLM integration and prompt engineering.
- Conversational context management.
- Modular Python application architecture.
- Cloud database integration and deployment.

## 🔮 Future Roadmap

- Personalized fitness profile management.
- Fitness progress tracking and analytics.
- Advanced RAG evaluation and retrieval optimization.
- Multilingual fitness assistance.
- Voice-enabled AI interaction.
- Wearable device integration.

## ⚠️ Disclaimer

FitFusion AI is intended for educational and general
fitness guidance purposes. It is not a substitute for
professional medical or nutritional advice.

## 👨‍💻 Developer

**Sugansingh Kumaran**

AI & ML Enthusiast | Generative AI | AI Application Development

---

<div align="center">

### FITFUSION AI

**Where Knowledge Becomes Action.**

[Explore Live Application](https://fitfusion-ai-gnhzxod6memtevjkjqvxes.streamlit.app/)

⭐ If you find this project interesting, consider starring the repository.

</div>

