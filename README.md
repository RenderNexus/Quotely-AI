# Quotely AI 🚀

> **⚠️ IMPORTANT: Pro version is currently disabled due to OpenAI API rate limits and model access restrictions. Free mode works perfectly! ⚠️**

An AI-powered quote generator and background image creator for social media platforms (Instagram, Twitter, LinkedIn). Currently optimized for **Free Mode** with random quotes and Unsplash images.

## ✨ Features

### 🆓 **Free Mode (Currently Active)**
- **Random Quotes**: Fetches inspiring quotes from ZenQuotes API
- **Background Images**: Generates beautiful backgrounds from Unsplash API
- **Smart Keywords**: Automatically extracts keywords from quotes for relevant image selection
- **No API Keys Required**: Works out of the box

### 🔒 **Pro Mode (Currently Disabled)**
- **Custom Quote Generation**: AI-powered quotes based on user topics (OpenAI GPT models)
- **AI-Generated Images**: DALL-E 3 image creation based on quotes
- **Personalized Content**: Tailored to your specific themes and interests

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Conda environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd Quotely-AI
   ```

2. **Activate conda environment**
   ```bash
   conda activate quotely
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## 🎯 Usage

### Free Mode
1. Select **Free Mode** from the mode selector
2. Click **"Generate Quote & Image"**
3. Get a random inspirational quote with a matching background
4. Download the image for your social media posts

### Pro Mode (When Available)
1. Select **Pro Mode**
2. Enter your OpenAI API key
3. Type a topic or word
4. Generate custom AI-powered quotes and images

## 🏗️ Architecture

### Core Functions
- `get_random_quote()` - Fetches random quotes from ZenQuotes
- `get_unsplash_image(keyword)` - Gets relevant background images
- `extract_keywords(quote)` - Extracts keywords for image matching
- `create_default_image()` - Fallback image creation

### Technologies Used
- **Frontend**: Streamlit
- **Image Processing**: Pillow (PIL)
- **APIs**: ZenQuotes, Unsplash
- **Styling**: Custom CSS with modern social media aesthetic

## 📁 Project Structure

```
Quotely-AI/
├── app.py              # Main Streamlit application
├── config.py           # Configuration and constants
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── quotely/           # Conda environment
```

## 🔧 Configuration

### API Keys
- **Unsplash**: Hardcoded free API key (included)
- **OpenAI**: User-provided (for Pro Mode when available)

### Customization
Edit `config.py` to modify:
- Quote API endpoints
- Image dimensions
- Default styling

## 🎨 UI Features

- **Modern Design**: Social media aesthetic with gradient backgrounds
- **Responsive Layout**: Works on desktop and mobile
- **Interactive Elements**: Clickable mode selection cards
- **Copyable Quotes**: Text boxes for easy quote copying
- **Framed Images**: Professional image presentation
- **Download Buttons**: One-click image downloads

## 🚫 Current Limitations

- **Pro Mode Disabled**: Due to OpenAI API rate limits and model access restrictions
- **Image Resolution**: Fixed at 1024x1024 for consistency
- **Quote Length**: Optimized for social media (under 280 characters)

## 🔮 Future Enhancements

When Pro Mode is re-enabled:
- Multiple AI model options
- Custom image styles and themes
- Batch quote generation
- Social media scheduling integration
- Advanced image editing tools

## 🐛 Troubleshooting

### Common Issues
1. **Streamlit not found**: `pip install streamlit`
2. **Pillow import error**: `pip install Pillow`
3. **API rate limits**: Wait and try again later

### Getting Help
- Check the console for error messages
- Verify your conda environment is activated
- Ensure all dependencies are installed

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

**Note**: This app is designed for social media content creators, influencers, and anyone looking to generate inspirational content quickly and easily. The Free Mode provides excellent functionality without requiring any API keys or subscriptions.
