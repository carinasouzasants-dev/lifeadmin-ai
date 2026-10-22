# ✦ LifeAdmin AI

<p align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:120B1F,45:6B3FA0,100:9B5FC4&height=230&section=header&text=LifeAdmin%20AI&fontSize=48&fontColor=FFFFFF&animation=fadeIn&fontAlignY=35&desc=Organize%20%7C%20Investigate%20%7C%20Understand&descAlignY=58&descSize=18" width="100%" />

</p>

<p align="center">

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=19&duration=2800&pause=700&color=C88AE8&center=true&vCenter=true&width=900&lines=AI-powered+personal+information+workspace;Documents+%7C+Data+%7C+AI+Investigation;From+scattered+information+to+useful+context;Built+with+Python+%7C+Streamlit+%7C+Google+Gemini" alt="Typing animation" />

</p>

<p align="center">

<img src="https://img.shields.io/badge/Python-3.x-9B5FC4?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Streamlit-App-9B5FC4?style=for-the-badge&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Google%20Gemini-GenAI-9B5FC4?style=for-the-badge&logo=google&logoColor=white" />
<img src="https://img.shields.io/badge/Pytest-Tests-9B5FC4?style=for-the-badge&logo=pytest&logoColor=white" />
<img src="https://img.shields.io/badge/Status-Active-9B5FC4?style=for-the-badge" />

</p>

<p align="center">

<a href="https://github.com/carin asouzasants-dev/lifeadmin-ai">

<img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white" />

</a>

</p>

---

## 🔎 Overview

**LifeAdmin AI** is an AI-powered personal information workspace designed to help users **organize, investigate and understand information from their own documents and data**.

The project combines a conversational interface, document processing and Generative AI to transform scattered information into useful context.

Instead of treating an LLM as only a chatbot, LifeAdmin AI explores a more practical workflow:

> **Your information becomes the context for your AI assistant.**

The application is being developed with a focus on:

- Software Engineering
- Clean Code
- Modular Architecture
- Generative AI
- Document Processing
- Data Processing
- Automated Testing
- Information Retrieval

---

# 🎯 Project Goals

LifeAdmin AI aims to provide a workspace where users can:

- 📄 Upload documents
- 📊 Work with structured data
- 🔎 Investigate information through natural language
- 🤖 Ask an AI assistant questions about their sources
- 🧠 Transform raw information into useful context
- 🗂️ Organize different information workflows
- 🧪 Use maintainable and testable software engineering practices

The central idea is:

> **Make personal information easier to understand and act on.**

---

# ⚡ Core Features

## 💬 AI Investigation

LifeAdmin AI provides a conversational interface where users can ask questions about the information available to the application.

The assistant uses the available source context to generate responses instead of treating every conversation as an isolated question.

---

## 📄 Document Processing

The application supports multiple document formats.

| Format | Purpose |
|:---:|---|
| `.txt` | Plain-text documents |
| `.pdf` | PDF documents |
| `.csv` | Structured datasets |
| `.xlsx` | Excel spreadsheets |

A document router identifies the file type and sends it to the appropriate reader.

```text
                    Uploaded File
                         │
                         ▼
                 Document Router
                         │
             ┌───────────┼───────────┐
             │           │           │
             ▼           ▼           ▼
            TXT         PDF        Data
             │           │        ┌──┴──┐
             │           │        ▼     ▼
             │           │       CSV   XLSX
             │           │        │     │
             └───────────┴────────┴─────┘
                         │
                         ▼
                  Processed Content
```

---

# 🧭 How It Works

The application follows a layered workflow:

```text
                       USER
                         │
                         ▼
                ┌─────────────────┐
                │   Streamlit UI  │
                └────────┬────────┘
                         │
              ┌──────────┴──────────┐
              │                     │
              ▼                     ▼
       ┌──────────────┐      ┌──────────────┐
       │  Documents   │      │     Data     │
       │ TXT / PDF    │      │ CSV / XLSX   │
       └──────┬───────┘      └──────┬───────┘
              │                     │
              └──────────┬──────────┘
                         │
                         ▼
               ┌────────────────────┐
               │  Context Building  │
               └──────────┬─────────┘
                          │
                          ▼
               ┌────────────────────┐
               │ Prompt Construction│
               └──────────┬─────────┘
                          │
                          ▼
               ┌────────────────────┐
               │   Google Gemini    │
               └──────────┬─────────┘
                          │
                          ▼
               ┌────────────────────┐
               │ AI Investigation   │
               │     Response       │
               └────────────────────┘
```

---

# 🧬 Investigation Pipeline

```text
User Question
      │
      ▼
Available Sources
      │
      ▼
Document / Data Processing
      │
      ▼
Relevant Context
      │
      ▼
Prompt Construction
      │
      ▼
Google Gemini
      │
      ▼
Generated Response
      │
      ▼
User
```

The goal is to keep the generated response grounded in the information available to the system.

---

# 🧠 AI Architecture

The AI layer is separated from the Streamlit interface so that AI logic can evolve independently.

The architecture is designed around responsibilities such as:

```text
AI Layer
│
├── Configuration
│
├── Gemini Client
│
├── AI Service
│
├── Prompt Builder
│
├── Chunking
│
├── Retrieval
│
└── Response Generation
```

This prevents the entire AI implementation from becoming one large block inside `main.py`.

---

# 🏗️ Project Architecture

The project is organized into different layers so each part of the system has a clear responsibility.

```text
lifeadmin-ai/
│
├── app/
│   └── main.py
│
├── src/
│   │
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── ai_service.py
│   │   ├── chunking.py
│   │   ├── prompt_builder.py
│   │   ├── retrieval.py
│   │   └── config.py
│   │
│   ├── data/
│   │
│   ├── documents/
│   │   ├── __init__.py
│   │   ├── readers/
│   │   ├── document_router.py
│   │   ├── reader.py
│   │   └── service.py
│   │
│   ├── tasks/
│   │
│   └── ui/
│
├── tests/
│   ├── unit/
│   └── support.py
│
├── data/
│
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Main responsibilities

| Layer | Responsibility |
|---|---|
| `app/` | Application entry point |
| `src/ai/` | Artificial Intelligence logic |
| `src/documents/` | Document processing |
| `src/data/` | Data-related operations |
| `src/tasks/` | Task-related functionality |
| `src/ui/` | Interface components |
| `tests/` | Automated testing |
| `data/` | Local project data |
| `.streamlit/` | Streamlit configuration |

---

# 📁 Document Architecture

Document processing is intentionally separated from the interface.

```text
src/documents/
│
├── readers/
│   │
│   ├── text_reader.py
│   ├── pdf_reader.py
│   └── spreadsheet_reader.py
│
├── document_router.py
├── reader.py
└── service.py
```

The router determines which reader should process a document.

This makes it easier to introduce additional formats in the future without rewriting the entire application.

---

# 🤖 AI Layer

The AI layer is responsible for communication with the language model and preparation of the information sent to it.

```text
src/ai/
│
├── config.py
├── ai_service.py
├── chunking.py
├── prompt_builder.py
└── retrieval.py
```

### Configuration

Centralizes AI-related configuration.

### AI Service

Handles communication with the selected AI model.

### Chunking

Splits large pieces of information into smaller units when necessary.

### Prompt Builder

Creates structured instructions for the AI.

### Retrieval

Identifies relevant information that should be used as context.

---

# 🧼 Clean Code

Clean Code is part of the project's architecture, not an afterthought.

## Separation of Concerns

The interface, document processing, AI logic, data operations and tests are separated into different areas.

## Single Responsibility

Functions and modules should have one clear responsibility.

## Reusability

Repeated logic should be centralized instead of duplicated.

## Testability

Core behavior should be testable independently from the interface.

## Maintainability

The project should remain understandable as new features are added.

## Scalability

The architecture should allow new document formats, AI capabilities and workflows to be added without rebuilding the entire application.

---

# 🧪 Testing

Testing is part of the engineering foundation of LifeAdmin AI.

The test suite validates important parts of the document-processing layer.

```text
tests/
│
├── test_document_router.py
├── test_pdf_reader.py
├── test_spreadsheet_reader.py
└── test_text_reader.py
```

Run the test suite with:

```bash
pytest
```

The objective is to make changes safer and prevent regressions as the project evolves.

---

# 🔐 Security

API credentials should never be stored directly in source code.

The project uses environment variables:

```env
GEMINI_API_KEY=your_api_key_here
```

The real `.env` file remains local and is excluded through `.gitignore`.

```text
.env
 │
 ├── Local development
 ├── Contains secrets
 └── NEVER commit to GitHub
```

This protects credentials from being accidentally exposed in the public repository.

---

# 🛠️ Technology Stack

<p align="center">

<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Google%20Gemini-4285F4?style=flat-square&logo=google&logoColor=white" />
<img src="https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white" />
<img src="https://img.shields.io/badge/PyPDF-Processing-9B5FC4?style=flat-square" />
<img src="https://img.shields.io/badge/OpenPyXL-Excel-9B5FC4?style=flat-square" />
<img src="https://img.shields.io/badge/Pytest-Testing-9B5FC4?style=flat-square&logo=pytest&logoColor=white" />
<img src="https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white" />

</p>

| Technology | Role |
|---|---|
| **Python** | Main programming language |
| **Streamlit** | Application interface |
| **Google Gemini** | Generative AI |
| **Pandas** | Data processing |
| **PyPDF** | PDF text extraction |
| **OpenPyXL** | Excel processing |
| **Pytest** | Automated testing |
| **python-dotenv** | Environment configuration |
| **Git** | Version control |
| **GitHub** | Repository and collaboration |

---

# 🚀 Getting Started

## 1. Clone the repository

```bash
git clone https://github.com/carin asouzasants-dev/lifeadmin-ai.git
cd lifeadmin-ai
```

## 2. Create a virtual environment

```bash
python -m venv .venv
```

### macOS / Linux

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure the environment

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

## 5. Run the application

```bash
streamlit run app/main.py
```

---

# 🗺️ Development Roadmap

## ✅ Foundation

- [x] Streamlit application
- [x] Conversational interface
- [x] Google Gemini integration
- [x] Environment configuration
- [x] TXT processing
- [x] PDF processing
- [x] CSV processing
- [x] XLSX processing
- [x] Document routing
- [x] Modular architecture
- [x] Automated tests
- [x] Git version control
- [x] GitHub repository

## 🚧 In Development

- [ ] Improved retrieval
- [ ] Better document understanding
- [ ] More advanced data analysis
- [ ] Expanded task management
- [ ] Improved source handling

## 🔮 Future

- [ ] Semantic embeddings
- [ ] Vector database
- [ ] Advanced semantic search
- [ ] Persistent conversations
- [ ] Source citations
- [ ] Authentication
- [ ] Production deployment
- [ ] Observability
- [ ] Performance optimization

---

# 🔭 Vision

LifeAdmin AI is being built around a larger idea:

> **Personal information should be useful, searchable and understandable.**

The long-term vision is to bring documents, data and everyday tasks into one intelligent workspace.

```text
                  ┌────────────────┐
                  │   Documents    │
                  └───────┬────────┘
                          │
                          ▼
┌──────────────┐   ┌───────────────┐   ┌──────────────┐
│     Data     │──▶│ LifeAdmin AI  │◀──│    Tasks     │
└──────────────┘   └───────┬───────┘   └──────────────┘
                           │
                           ▼
                  ┌────────────────┐
                  │  Intelligent   │
                  │   Assistance   │
                  └────────────────┘
```

---

# 📚 Engineering Principles

LifeAdmin AI follows an iterative engineering workflow:

```text
Understand
    ↓
Design
    ↓
Implement
    ↓
Test
    ↓
Evaluate
    ↓
Refactor
    ↓
Improve
```

The objective is not simply to make an AI application work.

The objective is to build an **AI application with solid Software Engineering foundations**.

---

# 🌱 Project Evolution

```text
              AI Chat
                 │
                 ▼
          Document Upload
                 │
                 ▼
       Document Processing
                 │
                 ▼
        Contextual Analysis
                 │
                 ▼
        AI Investigation
                 │
                 ▼
      Intelligent Workspace
                 │
                 ▼
         Personal AI System
```

The project is designed to evolve incrementally while maintaining a clean and understandable codebase.

---

# 💡 What This Project Demonstrates

```text
GENERATIVE AI
│
├── LLM Integration
├── Prompt Engineering
├── Contextual Generation
├── Retrieval Concepts
└── AI Application Design


SOFTWARE ENGINEERING
│
├── Clean Code
├── Modular Architecture
├── Separation of Concerns
├── Testing
└── Version Control


DATA & DOCUMENTS
│
├── Text Processing
├── PDF Processing
├── Spreadsheet Processing
├── Structured Data
└── Information Retrieval
```

---

# 🎓 Learning & Development

This project is also a practical environment for developing skills in:

- Python
- Software Architecture
- Generative AI
- Prompt Engineering
- LLM Applications
- Data Processing
- Document Processing
- Testing
- Git and GitHub
- Clean Code
- AI Engineering

---

# 👩🏻‍💻 About the Author

## Carina de Souza Santana

**Software Engineering Student · AI Engineering**

Interested in:

```text
Artificial Intelligence
Generative AI
AI Engineering
Python
Data
Software Engineering
Intelligent Systems
```

LifeAdmin AI is part of a practical journey toward building real-world AI systems with strong software engineering foundations.

---

# 🔗 Connect

<p align="center">

<a href="https://github.com/carin asouzasants-dev">

<img src="https://img.shields.io/badge/GitHub-Carina%20Souza-181717?style=for-the-badge&logo=github&logoColor=white" />

</a>

</p>

---

<p align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:9B5FC4,50:6B3FA0,100:120B1F&height=140&section=footer" width="100%" />

</p>

<p align="center">

### ✦ Organize. Investigate. Understand.

**Built with Python · Streamlit · Google Gemini**

</p>
