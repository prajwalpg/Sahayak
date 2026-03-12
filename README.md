# Sahayak AI Teaching Assistant

**Empowering Teachers in Multi-Grade Classrooms**

Sahayak is an AI-powered teaching assistant designed specifically for teachers in multi-grade, low-resource environments across India. It helps create localized content, differentiated materials, and provides instant educational support in regional languages.

## 🎯 Features

### 🌍 Hyper-Local Content Generation
- Generate culturally relevant stories and explanations in 12+ Indian languages
- Create content with local context (festivals, foods, animals, crops)
- Adapt content for multiple grade levels simultaneously

### 📚 Smart Worksheet Creator
- Upload textbook page images
- Generate differentiated worksheets for multiple grade levels
- Automatic content extraction and adaptation

### 🧠 Instant Knowledge Base
- Get simple explanations for complex student questions
- Receive answers with easy-to-understand analogies
- Support for regional languages with cultural context

### 🎨 Visual Aid Generator
- Create simple line drawings and charts
- Generate blackboard-friendly diagrams
- Step-by-step drawing instructions for teachers

### 🔊 Audio Features (Coming Soon)
- Audio-based reading assessments
- Text-to-speech in regional languages
- Pronunciation practice tools

### 🎮 Educational Games (Coming Soon)
- On-the-fly educational game generation
- Interactive learning activities
- Grade-appropriate content

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Google Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sahayak
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   copy .env.example .env   # Windows PowerShell: Copy-Item .env.example .env
   # Edit .env and add your Google Gemini API key
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Open your browser**
   Navigate to `http://localhost:8000`

## 🛠️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google Gemini API key | Required |
| `DEBUG` | Enable debug mode | `True` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEFAULT_LANGUAGE` | Default language | `en` |

### Supported Languages

- English (en)
- Hindi (hi)
- Marathi (mr)
- Gujarati (gu)
- Tamil (ta)
- Telugu (te)
- Kannada (kn)
- Malayalam (ml)
- Bengali (bn)
- Punjabi (pa)
- Odia (or)
- Assamese (as)

## 📖 API Documentation

### Content Generation
```http
POST /api/v1/content/generate
Content-Type: application/json

{
  "prompt": "Create a story about farmers to explain soil types",
  "language": "hi",
  "grade_levels": [3, 4, 5],
  "subject": "science",
  "content_type": "story"
}
```

### Image Analysis
```http
POST /api/v1/multimodal/analyze-textbook
Content-Type: multipart/form-data

file: <image-file>
```

### Knowledge Base
```http
POST /api/v1/knowledge/ask
Content-Type: application/json

{
  "question": "Why is the sky blue?",
  "language": "hi",
  "grade_level": 5
}
```

## 🏗️ Project Structure

```
sahayak/
├── app/
│   ├── api/              # API endpoints
│   ├── core/             # Core configuration
│   ├── services/         # Business logic services
│   ├── static/           # Static files (CSS, JS, images)
│   └── templates/        # HTML templates
├── uploads/              # File uploads
├── temp/                 # Temporary files
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🧪 Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black app/
flake8 app/
```

