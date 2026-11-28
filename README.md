FitFusion AI
An AI-powered fitness and nutrition assistant built with Python, Streamlit and Retrieval-Augmented Generation (RAG).

FitFusion AI helps users explore fitness, workout planning and Indian nutrition through a conversational interface grounded in a local document knowledge base. It combines fast AI inference, personal chat history and practical fitness calculators.
Features
- Email/password registration and login, with Argon2 password hashing.
- Google OAuth authentication through Streamlit.
- RAG-based fitness and nutrition question answering with document sources when available.
- Live AI response streaming using Groq and GPT-OSS.
- Persistent chat history with rename, pin, individual deletion and text export.
- Six fitness tools: BMI calculator, calorie calculator, protein and macro calculator, workout generator, Indian diet planner and water intake calculator.
- Cached FAISS index and background embedding initialization to reduce first-query latency.
- Custom Streamlit interface with light/dark styling.
Technology stack
Layer	Technology
Application and UI	Python, Streamlit
UI customization	HTML, CSS, JavaScript
AI orchestration	LangChain
LLM inference	Groq, GPT-OSS 20B (configurable)
Embeddings	Sentence Transformers, all-MiniLM-L6-v2
Vector search	FAISS
Database	MongoDB Atlas
Authentication	Google OAuth, Argon2
Version control	Git, GitHub


Architecture
```mermaid
flowchart TD
    U[User] --> S[Streamlit application]
    S --> A[Authentication]
    A --> M[(MongoDB)]
    S --> H[Chat management]
    H --> M
    S --> T[Fitness tools]
    S --> R[RAG pipeline]
    R --> E[Query embeddings]
    E --> F[(FAISS index)]
    F --> C[Retrieved context and prompt]
    C --> G[Groq GPT-OSS]
    G --> S
    D[Fitness and nutrition documents] --> I[Document ingestion and chunking]
    I --> F
```
Project structure
FitFusion-AI/
├── app.py                     # Streamlit application
├── style.css                  # Custom UI styling
├── fitness_tools.py           # Fitness calculations
├── requirements.txt           # Python dependencies
├── .gitignore
├── .streamlit/
│   ├── config.toml            # Streamlit settings
│   └── secrets.toml           # Local only; never commit
├── .env                       # Local only; never commit
├── data/
│   └── raw/                   # Authorized knowledge-base documents
├── faiss_index/               # Generated vector index
└── src/
    ├── auth.py                # Authentication
    ├── database.py            # MongoDB operations
    ├── chat_manager.py        # Conversation management
    ├── document_manager.py    # Knowledge-base management
    ├── ingest.py              # Document ingestion
    ├── retrieval.py           # Embeddings and FAISS retrieval
    └── rag.py                 # Prompt construction and AI generation
Local installation (Windows PowerShell)
1. Clone the repository
git clone https://github.com/sugansinghks/FitFusion-AI.git
cd FitFusion-AI
2. Create and activate a virtual environment
Install a compatible Python version (Python 3.11 is a suggested starting point).
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
3. Configure environment variables
Create .env in the project root. Replace the placeholders with your own credentials.
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
MONGODB_URI=your_mongodb_connection_string
MONGODB_DATABASE=fitfusion_ai
Obtain a Groq API key from https://console.groq.com/ and configure a MongoDB Atlas database user and network access at https://www.mongodb.com/atlas. Grant only necessary database permissions and allow trusted IP addresses where possible.
4. Configure Google login
Create a Google OAuth web application client in https://console.cloud.google.com/. Configure the consent screen and register http://localhost:8501/oauth2callback as an authorized redirect URI.

Create .streamlit/secrets.toml locally:
[auth]
redirect_uri = "http://localhost:8501/oauth2callback"
cookie_secret = "replace_with_a_long_random_secret"

[auth.google]
client_id = "your_google_client_id"
client_secret = "your_google_client_secret"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
Generate a random cookie secret with python -c "import secrets; print(secrets.token_urlsafe(48))". For deployment, use the deployed HTTPS URL with /oauth2callback in both Streamlit and Google OAuth settings.
5. Prepare the knowledge base
Place documents you have permission to use in data/raw/. If a compatible, trusted FAISS index is already available, you can reuse it. Otherwise, generate the index from the project root:
python src/ingest.py
The initial embedding-model download may require internet access. Never load FAISS pickle metadata from an untrusted source.
6. Start the application
python -m streamlit run app.py
Open http://localhost:8501 in your browser. Allow background model initialization to finish before measuring warm response times.
How to use
1. Register or sign in with email/password or Google.
2. Start a new chat and ask a fitness or nutrition question.
3. Choose a fitness tool from the available options and enter the requested details.
4. Reopen, rename, pin, delete or export conversations as needed.
Example questions:
- What are affordable vegetarian protein sources in India?
- Create a beginner-friendly five-day workout plan.
- Suggest a balanced South Indian diet for muscle gain.
Testing checklist
- Verify registration, login, logout and Google OAuth.
- Check that different accounts cannot access each other's chats.
- Test all six fitness tools and input validation.
- Verify chat history, rename, pin, deletion and export.
- Check document retrieval, citations, unsupported questions and streaming.
- Compare first-query and subsequent response times after restarting the application.
Performance
The application uses cached embeddings, FAISS retrieval and background resource initialization. During local testing, response times of up to approximately 2.5 seconds were reported after optimization. This is an informal observation, not a guaranteed benchmark; latency depends on hardware, network, model initialization, prompt length and API availability.
Deployment and security
Streamlit Community Cloud is one possible deployment platform. Connect the GitHub repository, select app.py as the entry point, configure secrets through the hosting platform and update the Google OAuth callback URL. Verify dependency compatibility, MongoDB connectivity, resource limits and knowledge-base availability before public release.

Never commit .env, .streamlit/secrets.toml, private user data, credentials or unauthorized documents. Review test scripts for hardcoded secrets. Keep the generated index private if it contains private source material.
Limitations
FitFusion AI provides general fitness and nutrition information, not medical diagnosis or personalized medical treatment. Answers depend on the quality and coverage of the knowledge base and may be inaccurate. Fitness calculations are estimates. The current version includes custom HTML, CSS and JavaScript within Streamlit; a native-widget-only migration is a potential future improvement.
