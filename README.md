# 🤖 AI-Powered Autonomous Desktop Agent

An intelligent, cross-functional desktop agent for Windows that understands natural language to control applications, automate tasks, and streamline your workflow. It features a modern dark-themed GUI and supports both text and voice commands.

## Features
- **Natural Language Parsing**: Translates human instructions into executable desktop actions.
- **Voice Control**: Integrated offline speech recognition for hands-free operations.
- **Application Management**: Open, close, minimize, and switch between applications.
- **System Automation**: Automate repetitive tasks such as web searching or folder navigation.
- **Visual Feedback**: A sleek, dark-themed CustomTkinter UI providing status updates and command logs.

## Architecture
The agent is divided into core modules:
- **IntentEngine**: Parses user input and determines the desired action using sentence embeddings.
- **CommandRouter**: Routes the resolved intent to the appropriate system or application handler.
- **VoiceEngine & TTSEngine**: Handles STT (Speech-to-Text) and TTS (Text-to-Speech).
- **UI**: A thread-safe, reactive CustomTkinter window (`AgentWindow`).

## Prerequisites
- Python 3.10+
- Windows 10/11

## Installation

1. Clone or download the project.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Download Vosk model for voice recognition:
   - Go to [Vosk Models](https://alphacephei.com/vosk/models)
   - Download the small English model (`vosk-model-small-en-us`)
   - Extract it into a `models/vosk` directory within the project root.
4. Run the application:
   ```bash
   python main.py
   ```

## Supported Commands

| Category | Example Commands |
| -------- | ---------------- |
| **System** | "Minimize all windows", "Take a screenshot" |
| **Apps** | "Open Calculator", "Switch to Chrome" |
| **Files** | "Open my Downloads folder" |
| **Web** | "Search Google for Python tutorials" |

## Project Structure
```
.
├── core/
│   ├── command_router.py
│   ├── intent_engine.py
│   └── voice_engine.py
├── ui/
│   └── app_window.py
├── utils/
│   ├── feedback.py
│   └── tts_engine.py
├── main.py
├── requirements.txt
└── README.md
```

## Configuration
To add application aliases or customize default behaviors, update the mapping dictionaries within the `core/intent_engine.py` or configuration files if available.

## License
MIT License
