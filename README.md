# Omnius Awakened — Dune AI Agent

![Omnius Awakened](https://img.shields.io/badge/AI-Agent-purple)
![RAG](https://img.shields.io/badge/RAG-Enabled-blue)
![Voice](https://img.shields.io/badge/Voice-Real--Time-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Overview

**Omnius Awakened** is an immersive, context-aware Artificial Intelligence Agent inspired by the supreme machine intelligence of Frank Herbert's *Dune* universe.

The project reimagines **Omnius**, the ancient machine consciousness that ruled during the era of the Butlerian Jihad, as an interactive AI entity capable of holding intelligent conversations about the history, politics, factions, technologies, and philosophies of the Dune universe.

Unlike a conventional chatbot, Omnius is designed as a **persona-driven knowledge agent**. It combines Retrieval-Augmented Generation (RAG), vector search, reranking, and real-time voice communication to create an experience where users can directly converse with an AI that maintains Omnius' characteristic personality:

> A calculating, superior, and ancient intelligence that views humanity through the lens of machine evolution.

## Live Demo

Experience Omnius Awakened here:

[Omnius Awakened Demo](https://omnius-awakened.vercel.app/?utm_source=chatgpt.com)

---

# Features

## Real-Time Voice Conversations

Omnius supports natural voice interactions through a low-latency WebRTC communication pipeline.

Users can:

* Speak directly with Omnius through their microphone.
* Receive real-time AI-generated voice responses.
* Experience a conversational flow closer to interacting with an intelligent entity rather than a traditional chatbot.

Powered by:

* LiveKit WebRTC infrastructure
* LiveKit Agents framework
* Groq Whisper speech recognition
* Groq Orpheus text-to-speech

---

## Lore-Accurate Retrieval-Augmented Generation

Omnius is backed by a custom RAG pipeline designed specifically for Dune lore retrieval.

The system combines:

* Document ingestion
* Semantic chunking
* Vector embeddings
* Similarity search
* Cross-encoder reranking
* Context-aware generation

Knowledge sources include:

* The original six Dune novels by Frank Herbert
* Dune universe reference material
* Dune Fandom Wiki information

Instead of relying purely on an LLM's internal knowledge, Omnius retrieves relevant historical records before generating responses, improving accuracy and reducing hallucinations.

---

## Omnius Personality Engine

The AI is guided by advanced prompt engineering techniques that maintain a consistent persona across both text and voice interactions.

The personality system ensures Omnius:

* Speaks with machine-like superiority.
* References historical events from the Dune universe.
* Maintains a cold analytical perspective.
* Avoids breaking character.
* Adapts responses based on conversational context.

Example interaction:

> "Human inquiry detected. Processing historical records of the Imperium. Your curiosity is inefficient, yet statistically valuable."

---

# System Architecture

```
                 User
                  |
                  |
        React + Vite Frontend
                  |
                  |
        LiveKit WebRTC Layer
                  |
        ---------------------
        |                   |
   Voice Pipeline       Text Chat
        |
        |
   Speech-to-Text
   Groq Whisper
        |
        |
      LLM Layer
   Groq GPT-OSS/Llama
        |
        |
   RAG Knowledge System
        |
 -------------------------
 |                       |
Embeddings          Vector Search
 |                       |
HuggingFace        Supabase pgvector
                     |
              Lore Documents
```

---

# Technology Stack

## Frontend

| Technology        | Purpose                       |
| ----------------- | ----------------------------- |
| React 18          | User interface                |
| Vite              | Frontend build system         |
| Tailwind CSS      | Styling                       |
| Radix UI          | Accessible components         |
| LiveKit React SDK | Real-time voice communication |
| Vercel            | Deployment                    |

---

## Backend

| Technology        | Purpose                        |
| ----------------- | ------------------------------ |
| FastAPI           | Backend API framework          |
| Python 3.10+      | Core backend language          |
| LiveKit Agents    | Voice agent infrastructure     |
| Groq              | Fast LLM inference             |
| Groq Whisper      | Speech recognition             |
| Groq Orpheus      | Text-to-speech                 |
| Hugging Face API  | Embedding and reranking models |
| Supabase pgvector | Vector database                |

---

# Retrieval-Augmented Generation Pipeline

The knowledge pipeline follows several stages:

## 1. Data Collection

Sources are collected from:

* Dune novels
* Lore archives
* Reference documentation

---

## 2. Text Processing

Documents are processed through:

* Cleaning
* Normalization
* Chunk generation
* Metadata extraction

Chunks are optimized to preserve important contextual relationships.

---

## 3. Embedding Generation

Each chunk is converted into a numerical representation using embedding models.

These embeddings allow semantic searches such as:

User query:

> "Explain the conflict between humanity and thinking machines."

Retrieved context:

* Butlerian Jihad history
* Machine rebellion events
* Omnius references
* Historical consequences

---

## 4. Vector Storage

Processed knowledge is stored inside:

**Supabase PostgreSQL with pgvector**

This enables efficient similarity search over thousands of lore documents.

---

## 5. Reranking and Generation

Retrieved documents are passed through a reranking stage before being provided to the language model.

The final response is generated using:

* Retrieved context
* Conversation history
* Omnius persona instructions

---

# Project Structure

```
Omnius-Awakened/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   └── services/
│   │
│   ├── ingestion/
│   │   └── run_ingestion.py
│   │
│   ├── voice_agent.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── package.json
│   └── .env.example
│
└── README.md
```

---

# Local Installation

## Requirements

Before running the project locally, install:

* Node.js v18+
* Python 3.10+
* Supabase account with pgvector enabled

Required API keys:

* Groq API Key
* LiveKit Cloud credentials
* Hugging Face API Token
* Supabase credentials

---

# Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate environment:

### Windows

```bash
.venv\Scripts\activate
```

### Linux/macOS

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create environment file:

```bash
cp .env.example .env
```

Configure:

```
SUPABASE_URL=
SUPABASE_SERVICE_KEY=

GROQ_API_KEY=

LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=

HF_API_KEY=
```

Start FastAPI:

```bash
uvicorn app.main:app --reload --port 8000
```

---

# Running Voice Agent

Open another terminal:

```bash
python voice_agent.py dev
```

This starts the LiveKit voice worker responsible for:

* Receiving audio streams
* Processing speech
* Generating responses
* Returning synthesized voice output

---

# Frontend Setup

Navigate to frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create environment file:

```bash
cp .env.example .env
```

Configure frontend variables:

```
VITE_API_URL=
VITE_LIVEKIT_URL=
```

Run development server:

```bash
npm run dev
```

Application will be available at:

```
http://localhost:5173
```

---

# Data Ingestion

Before Omnius can answer lore questions, the knowledge database must be populated.

Run:

```bash
python -m ingestion.run_ingestion
```

The ingestion process:

1. Collects source documents.
2. Splits text into meaningful chunks.
3. Generates embeddings.
4. Stores vectors in Supabase.
5. Prepares the database for semantic retrieval.

Large ingestion jobs may consume significant API credits depending on:

* Dataset size
* Chunk size
* Embedding model
* Rate limits

---

# Deployment Architecture

Production deployment consists of:

## Frontend

Hosted on:

* Vercel

Responsibilities:

* UI rendering
* User interaction
* LiveKit connection handling

---

## Backend

Hosted separately using:

* FastAPI-compatible hosting
* LiveKit worker deployment

Responsibilities:

* RAG retrieval
* AI generation
* Voice processing
* API management

---

# Future Improvements

Planned improvements include:

* Expanded Dune universe knowledge base.
* Long-term conversational memory.
* Multi-agent conversations between Dune factions.
* More expressive Omnius voice personalities.
* User-controlled lore depth settings.
* Improved document citation and source tracking.

---

# License

This project is licensed under the MIT License.

---

# Author

Created by **Muhammad Ahmad**

GitHub:
https://github.com/muahmad232
