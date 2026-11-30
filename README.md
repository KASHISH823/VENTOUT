# VENTOUT – Voice-First Emotional Expression Platform

This update adds optional multilingual speech-to-text to the existing Streamlit voice-post flow. It uses `faster-whisper` locally on the app server (CPU / int8), so no API key is required.

## Features added
- Record a voice post with Streamlit's microphone input.
- Choose automatic language detection, Hindi, Bengali, or English.
- Transcribe the recording into editable text.
- Keep the original audio available if transcription fails.
- Save the edited transcript in the post caption when the user publishes.
- Cache the transcription model after its first load.
- Persist the downloaded model cache in Docker Compose.

## Local installation
Activate your existing virtual environment, then run:

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

The first transcription downloads the `base` multilingual model. This requires an internet connection and can take time. Later transcriptions reuse the downloaded model. You can set `VENTOUT_WHISPER_MODEL` to `small` for a larger model, but it uses more memory and may run more slowly on CPU.

For Hinglish, choose Auto-detect. Code-switching accuracy is not guaranteed; users must review and edit the transcript before posting.

## Docker

```powershell
docker compose config
docker compose up --build
```

Open http://localhost:8501. The app starts without API keys. The speech model downloads only when the user clicks **Transcribe my recording**. Docker needs internet access for the first model download. A named volume stores downloaded model files between container rebuilds.

Stop with Ctrl+C, then:

```powershell
docker compose down
```

Do not use `docker compose down -v` unless you intend to delete the persistent application data and model cache.

## Important limitations
- This prototype uses nicknames, not verified anonymous accounts.
- Audio is stored locally or in the configured Docker volume; do not use real sensitive recordings in the demo.
- A voice can identify a speaker. Warn users before publishing audio.
- Whisper transcription is imperfect, especially with noisy audio, strong accents, and Hindi-English code-switching. The editable transcript and original audio must remain available.
- The feature transcribes completed recordings; it is not live streaming transcription.
