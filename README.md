
<div align="center">

# ⚡ FitFusion AI

### Where AI Meets Human Performance

**An intelligent fitness and nutrition ecosystem powered by Retrieval-Augmented Generation.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-6366F1?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-LLM_Inference-F55036?style=for-the-badge)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white)

**Retrieve Knowledge · Generate Intelligence · Empower Decisions**

[Live Application](YOUR_LIVE_APP_URL) · [Explore Features](#-the-fitfusion-experience) · [Getting Started](#-getting-started)

</div>

---

## 🌐 The Vision

Fitness information is everywhere, but finding relevant, contextual and actionable guidance can be challenging.

**FitFusion AI** bridges the gap between fitness knowledge and practical decision-making by combining Generative AI, semantic information retrieval and interactive fitness utilities in a single application.

Unlike conventional chatbots that depend entirely on pretrained model knowledge, FitFusion AI leverages a domain-specific knowledge base through **Retrieval-Augmented Generation (RAG)** to deliver context-aware fitness and nutrition guidance.

The platform brings together three core capabilities:

- **Knowledge Intelligence** — Retrieve relevant fitness and nutrition information.
- **Conversational Intelligence** — Generate contextual responses using a Large Language Model.
- **Practical Intelligence** — Transform information into actionable fitness calculations and plans.

---

## ✨ The FitFusion Experience

### 🧠 AI Fitness Assistant

An intelligent conversational assistant designed to answer fitness, workout and nutrition-related questions using retrieved domain-specific knowledge.

- Context-aware AI conversations
- Semantic document retrieval
- Conversation history integration
- Real-time response streaming
- Fitness and nutrition-focused responses

### 🏋️ Integrated Fitness Toolkit

FitFusion AI extends beyond conversational assistance by integrating six dedicated fitness utilities.

| Module | Functionality |
| :--- | :--- |
| 🏋️ Workout Generator | Generates workout plans based on user requirements and fitness goals. |
| 🥗 Indian Diet Planner | Provides meal-planning guidance focused on Indian food preferences. |
| 📊 BMI Calculator | Calculates Body Mass Index using height and weight. |
| 🔥 Calorie Calculator | Estimates daily calorie requirements. |
| 🍗 Protein & Macro Calculator | Calculates protein, carbohydrate and fat requirements. |
| 💧 Water Intake Calculator | Estimates daily hydration requirements. |

### 👤 Personalized Workspace

- Email and password authentication
- Google OAuth authentication
- User-specific conversation history
- Multiple chat sessions
- Conversation management
- Persistent data storage using MongoDB Atlas

### 🎨 Application Experience

- Custom-designed dark interface
- Dedicated fitness feature navigation
- Responsive conversational layout
- Integrated FitFusion branding
- Interactive fitness tools
- Streamlined user experience

---

## 🏗️ Intelligence Architecture

FitFusion AI follows a retrieval-augmented architecture that connects document knowledge, vector search and generative intelligence.

```mermaid
flowchart TD
    A[Fitness Knowledge Base] --> B[Document Processing]
    B --> C[Text Chunking]
    C --> D[Embedding Generation]
    D --> E[(FAISS Vector Index)]

    U[User] --> F[Streamlit Interface]
    F --> G[Authentication Layer]
    G --> H{Application Features}

    H --> I[AI Fitness Assistant]
    H --> J[Fitness Toolkit]

    I --> K[Semantic Retrieval]
    E --> K
    K --> L[Context Augmentation]
    L --> M[Groq LLM]
    M --> N[Response Streaming]
    N --> F

    J --> O[Fitness Calculations and Plans]
    O --> F

    G --> P[(MongoDB Atlas)]
    I <--> P
```

### Knowledge Processing Pipeline

```text
Raw Documents
      ↓
Document Extraction
      ↓
Text Cleaning and Chunking
      ↓
Vector Embedding Generation
      ↓
FAISS Vector Index
```

### AI Response Pipeline

```text
User Query
      ↓
Semantic Similarity Search
      ↓
Relevant Context Retrieval
      ↓
Prompt Augmentation
      ↓
Groq LLM Inference
      ↓
Context-Aware AI Response
```

---

## ⚙️ Behind the Intelligence

### 01 — Knowledge Ingestion

Fitness and nutrition documents are processed and divided into smaller text chunks to support efficient information retrieval.

### 02 — Semantic Representation

Text chunks are converted into numerical vector embeddings that capture their semantic meaning.

### 03 — Vector Retrieval

FAISS performs similarity-based retrieval to identify document chunks relevant to the user's question.

### 04 — Context Augmentation

Retrieved knowledge is combined with the user query and relevant conversation context to construct an augmented prompt.

### 05 — Generative Intelligence

The augmented prompt is processed by a Groq-hosted Large Language Model to generate contextual fitness and nutrition responses.

### 06 — Conversation Persistence

MongoDB Atlas manages user information and conversation history, enabling personalized access to previous interactions.

---

## 🛠️ Technology Ecosystem

| Layer | Technology |
| :--- | :--- |
| Programming | Python |
| Application Framework | Streamlit |
| Interface Styling | Custom CSS |
| AI Architecture | Retrieval-Augmented Generation |
| LLM Orchestration | LangChain |
| Inference Provider | Groq |
| Language Model | GPT-OSS |
| Vector Search | FAISS |
| Document Formats | PDF, DOCX, TXT |
| Cloud Database | MongoDB Atlas |
| Authentication | Google OAuth, Email/Password |
| Password Hashing | Argon2 |
| Environment Management | python-dotenv |
| Version Control | Git & GitHub |

---

## 🔍 Engineering Highlights

- **Domain-Specific RAG:** Retrieves relevant fitness and nutrition knowledge before response generation.

- **Semantic Search:** Uses vector similarity rather than relying exclusively on keyword matching.

- **Configurable LLM Integration:** Supports model configuration through environment variables.

- **Conversation-Aware Responses:** Incorporates relevant conversation history into the generation pipeline.

- **Streaming Inference:** Displays generated responses progressively for an interactive conversational experience.

- **Modular Application Design:** Separates retrieval, generation, authentication, database operations and fitness utilities.

- **Persistent User Experience:** Maintains user-specific conversations through cloud database integration.

- **Credential Protection:** Uses environment-based configuration and password hashing.

---

## 📸 Application Showcase

### Authentication

<!-- Add your login page screenshot here -->

### AI Fitness Assistant

<!-- Add your main chatbot screenshot here -->

### Fitness Toolkit

<!-- Add screenshots of your fitness tools here -->

### Personalized Conversations

<!-- Add your chat history screenshot here -->

---

## 📁 Repository Overview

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

| Module | Responsibility |
| :--- | :--- |
| `app.py` | Main application and interface management |
| `style.css` | Custom application styling |
| `src/rag.py` | RAG orchestration and response generation |
| `src/retrieval.py` | Semantic search and document retrieval |
| `fitness_tools.py` | Integrated fitness utilities |
| `authentication_manager.py` | User authentication and password management |
| `database.py` | MongoDB integration and data persistence |
| `data/raw/` | Fitness and nutrition knowledge documents |

---

## 🚀 Getting Started

### Prerequisites

Ensure that the following are available:

- Python
- Git
- Groq API key
- MongoDB Atlas account
- Google OAuth credentials for Google sign-in

### Step 01 — Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FitFusion-AI
```

### Step 02 — Create a Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### Step 03 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 04 — Configure Credentials

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
MONGODB_URI=your_mongodb_connection_string
```

Configure Google OAuth credentials according to the application's authentication implementation.

### Step 05 — Prepare the Knowledge Base

Place supported fitness and nutrition documents inside:

```text
data/raw/
```

Prepare the vector index using the project's document ingestion workflow before running retrieval.

### Step 06 — Launch FitFusion AI

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

---

## 🔐 Authentication & Data Management

FitFusion AI integrates authentication and persistent data management to provide a personalized application experience.

### Authentication Layer

- Email-based user registration
- Password authentication using Argon2 hashing
- Google OAuth integration
- User-specific application access

### Database Layer

MongoDB Atlas supports:

- User account information
- Conversation records
- Chat session management
- Persistent conversation history

### Security Practices

Sensitive credentials must be stored outside the public repository.

Never commit:

- `.env`
- `.streamlit/secrets.toml`
- Groq API keys
- MongoDB connection strings
- Google OAuth client secrets

---

## ☁️ Cloud Deployment

FitFusion AI is designed for deployment using Streamlit Community Cloud.

Deployment workflow:

```text
Local Development
       ↓
GitHub Repository
       ↓
Streamlit Community Cloud
       ↓
Environment and Secret Configuration
       ↓
Application Deployment
```

Configure the required credentials through the deployment platform's secrets management interface.

Verify authentication, retrieval, response generation, fitness tools and database connectivity after deployment.

---

## 🎯 Application Scenarios

FitFusion AI can assist users with:

- Understanding fitness and nutrition concepts
- Exploring workout routines
- Planning Indian-style meals
- Estimating daily calorie requirements
- Calculating protein and macronutrient needs
- Understanding Body Mass Index
- Estimating hydration requirements
- Maintaining personalized fitness conversations

---

## 🧩 Technical Learning Outcomes

Developing FitFusion AI provided practical experience in:

- End-to-end Generative AI application development
- Retrieval-Augmented Generation architecture
- Unstructured document processing
- Vector embeddings and semantic search
- FAISS vector indexing
- LLM integration and prompt engineering
- Conversational context management
- Authentication and cloud database integration
- Modular Python application development
- AI-focused UI/UX engineering

---

## 🔭 Product Roadmap

Potential future enhancements include:

- Personalized fitness profile management
- Progress tracking and fitness analytics
- Adaptive workout recommendations
- Advanced RAG evaluation
- Hybrid retrieval and reranking
- Improved document source attribution
- Multilingual fitness assistance
- Voice-enabled AI interaction
- Wearable device integration

---

## ⚠️ Disclaimer

FitFusion AI is designed for educational and general fitness guidance purposes.

AI-generated responses, nutrition plans and fitness calculations should not be considered medical advice or a replacement for qualified healthcare professionals.

---

## 👨‍💻 Developer

### Sugansingh Kumaran

Passionate about Artificial Intelligence, Machine Learning,
Generative AI and building practical intelligent applications.

- GitHub: YOUR_GITHUB_PROFILE_URL
- LinkedIn: YOUR_LINKEDIN_PROFILE_URL
- Portfolio: YOUR_PORTFOLIO_URL

---

<div align="center">

### FITFUSION AI

**Where Knowledge Becomes Action.**

Built with Python, Generative AI and a passion for intelligent technology.

⭐ Support the project by starring this repository.

</div>
