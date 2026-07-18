# 🎨 Conversational AI Image Editor

A stateful, AI-driven image editing pipeline built for the Inter IIT Mock Problem Statement. This application allows users to edit images using natural language commands, maintaining a continuous "Edit Tree" to track the history of modifications.

## 🚀 Features
- **Natural Language Parsing:** Uses Google's Gemini 1.5 Flash API to translate messy human text into structured JSON commands, complete with an offline failsafe.
- **Edit Tree (State Management):** Implements a Node-based memory system so sequential edits stack correctly and allow for branching from intermediate steps.
- **Background Removal:** Utilizes `rembg` (u2net) for precise, local subject isolation.
- **Color Grading:** Uses `Pillow` to apply instant black & white filtering.
- **Interactive UI:** Built with Gradio featuring a "Time Machine" dropdown for exploring and branching edit history.

## 🛠️ Installation & Setup
1. Clone this repository.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt