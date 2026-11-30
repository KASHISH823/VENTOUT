# VENTOUT – Voice-First Emotional Expression Platform

> **Not every expression needs a solution. Sometimes, it just needs a space.**

VENTOUT is an individual project developed for the **Scaler Competition**. It is a voice-first emotional expression platform designed to give people a comfortable space to express their thoughts and feelings without the pressure of judgement or unwanted advice.

The idea is simple: sometimes people don't need someone to solve their problems. They just need a place where they can speak freely and let their thoughts out.

## 🌐 Live Demo

**Try VENTOUT:** https://ventout-demo.streamlit.app/

**GitHub Repository:** https://github.com/KASHISH823/VENTOUT

**Demo Video:** https://youtu.be/-sPWBbOlQuw?si=t_en6vmdyiJPjiyF

## ✨ Features

- **Voice Recording:** Record your thoughts directly through the application.
- **Speech-to-Text:** Convert spoken words into text using Faster-Whisper.
- **Editable Transcription:** Review and edit the generated transcript.
- **Local Data Storage:** Uses SQLite and local storage for application data.
- **Simple Interface:** A calm, minimal interface designed to keep the focus on expression.
- **Docker Support:** Run the application in a container using Docker Compose.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Application interface |
| Faster-Whisper | Speech-to-text transcription |
| SQLite | Local database |
| Docker | Application containerization |
| Docker Compose | Application setup and execution |

## 🚀 Run Locally

### Prerequisites

- Python 3.10 or compatible version
- Git
- Internet connection for the initial speech model download

### 1. Clone the repository

```bash
git clone https://github.com/KASHISH823/VENTOUT.git
```

### 2. Navigate to the project folder

```bash
cd VENTOUT
```

### 3. Create a virtual environment

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## 🐳 Run with Docker

VENTOUT also supports Docker Compose, making it easier to run the application without manually installing its Python dependencies.

### Prerequisites

- Docker Desktop installed and running.
- Docker Compose available through the Docker CLI.

### Start the application

From the project directory, run:

```bash
docker compose up --build
```

Once the container starts, open:

```text
http://localhost:8501
```

To stop the application:

```bash
docker compose down
```

The Docker configuration includes persistent volumes for application data and the speech model cache.

## ⚙️ Configuration

The repository includes an `.env.example` file with the available configuration placeholder.

The speech model can be configured using:

```env
VENTOUT_WHISPER_MODEL=base
```

No external API key is required for the default application setup.

On the first run, Faster-Whisper may need an internet connection to download the selected model. Subsequent runs can reuse the cached model.

## 🔒 Privacy and Limitations

VENTOUT is an early-stage prototype.

- Audio and application data are stored locally in the configured application storage.
- The current transcription workflow is not real-time streaming.
- Transcription quality may vary depending on language, pronunciation and background noise.
- The application is an expression platform, not a replacement for professional mental health support.

Users should be mindful of the information they choose to share.

## 🔮 Future Vision

VENTOUT aims to grow beyond a simple voice-recording application.

Some possible future directions include:

- Support for multiple Indian languages.
- Creative expression through poetry, stories and personal reflections.
- A community where people can listen, relate and connect.
- User-controlled interactions without pressure to give advice.
- More accessible ways to express different emotions.

These are part of the broader vision and are not all implemented in the current prototype.

## 👩‍💻 Project Information

| Detail | Information |
|---|---|
| Project Name | VENTOUT |
| Project Type | Individual / Solo Project |
| Competition | Scaler Competition |
| Developer | Kashish Kumari |
| Contact | kashishkumari823@gmail.com |

## 💭 Our Philosophy

*“Not every expression needs a solution. Sometimes, it just needs a space.”*

VENTOUT is built around the belief that every thought deserves a space and every voice deserves to be heard.

---

**Developed independently by Kashish Kumari.**
