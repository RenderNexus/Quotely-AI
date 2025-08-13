import streamlit as st
import requests
import json
import openai
from PIL import Image, ImageDraw, ImageFont
import io
import re
from typing import Optional, Tuple, Union
import os

# Page configuration
st.set_page_config(
    page_title="Quotely AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern social media aesthetic
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #0cc0df 0%, #764ba2 100%);
        font-size: 2.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        color: black;
        cursor: pointer;
    }
    .quote-display {
        text-align: center;
        font-size: 2rem;
        font-weight: 300;
        font-style: italic;
        margin: 2rem 0;
        padding: 2rem;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        backdrop-filter: blur(10px);
    }
    .mode-selector {
        background: rgba(255, 255, 255, 0.1);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    /* Simple metric cards */
    .metric-card {
        background: #f8f9fa;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 1.5rem;
        overflow: hidden;
        position: relative;
        cursor: pointer;
        user-select: none;
    }
     
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
        border-color: #ff6b9d;
        background: linear-gradient(135deg, #f0f4ff 0%, #f8f9fa 100%);
    }
     
    /* Selected card styling */
    .metric-card.selected {
        border-color: #ff6b9d;
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
        background: linear-gradient(135deg, #fff5f7 0%, #f8f9fa 100%);
    }
     
     /* Click indicator */
    .metric-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: transparent;
        border-radius: 12px;
        transition: all 0.3s ease;
    }
     
    .metric-card:hover::after {
        background: rgba(102, 126, 234, 0.05);
    }
    
    .metric-card h4 {
        margin: 0 0 0.5rem 0;
        color: #333333;
        font-weight: 600;
    }
    
    .metric-card p {
        margin: 0;
        color: #666666;
        line-height: 1.4;
    }
    
    /* Download button specific styling */
    .stDownloadButton > button {
        background: linear-gradient(45deg, #2ed573, #1e90ff);
        border: none;
        border-radius: 12px;
        color: white !important;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(46, 213, 115, 0.3);
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(46, 213, 115, 0.4);
        background: linear-gradient(45deg, #1e90ff, #2ed573);
        color: white !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #0cc0df 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 25px;
        font-size: 1rem;
        cursor: pointer;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #0cc0ff 0%, #764bc4 100%);
    }
</style>
""", unsafe_allow_html=True)

# Constants
UNSPLASH_API_KEY = "kGx9NECS-FG5rNs2fh-7jdhlT7jYdPk3QtYJY1l9d8o"  # Replace with your actual key
UNSPLASH_BASE_URL = "https://api.unsplash.com"
QUOTES_API_URL = "https://zenquotes.io/api/random"

def get_random_quote() -> tuple:
    """Fetch a random quote from the free quotes API."""
    try:
        response = requests.get(QUOTES_API_URL)
        if response.status_code == 200:
            data = response.json()
            quote = data[0]['q']
            author = data[0].get('a', 'Unknown')
            return quote, author
        else:
            return "The only way to do great work is to love what you do.", "Unknown"
    except Exception as e:
        st.error(f"Error fetching quote: {e}")
        return "Success is not final, failure is not fatal: it is the courage to continue that counts.", "Unknown"

def get_unsplash_image(keyword: str) -> Optional[Image.Image]:
    """Fetch a background image from Unsplash API using keywords."""
    try:
        headers = {"Authorization": f"Client-ID {UNSPLASH_API_KEY}"}
        params = {
            "query": keyword,
            "orientation": "landscape",
            "per_page": 1
        }
        
        response = requests.get(f"{UNSPLASH_BASE_URL}/search/photos", headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('results'):
                image_url = data['results'][0]['urls']['regular']
                img_response = requests.get(image_url)
                if img_response.status_code == 200:
                    return Image.open(io.BytesIO(img_response.content))
        
        # Fallback to a default image if API fails
        return create_default_image()
        
    except Exception as e:
        st.error(f"Error fetching image from Unsplash: {e}")
        return create_default_image()

def create_default_image() -> Image.Image:
    """Create a default gradient background image."""
    width, height = 1024, 1024
    image = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(image)
    
    # Create a gradient effect
    for y in range(height):
        r = int(102 + (y / height) * 153)  # 102 to 255
        g = int(51 + (y / height) * 204)   # 51 to 255
        b = int(153 + (y / height) * 102)  # 153 to 255
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    return image

def generate_quote_openai(api_key: str, topic: str) -> str:
    """Generate a custom quote using OpenAI GPT-4o-mini."""
    try:
        openai.api_key = api_key
        
        prompt = f"Generate an inspiring, motivational quote about '{topic}'. Make it concise, memorable, and suitable for social media. Return only the quote text, no additional formatting or explanation."
        
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a creative quote generator. Generate inspiring, motivational quotes that are perfect for social media."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.8
        )
        
        return response.choices[0].message.content.strip().strip('"')
        
    except Exception as e:
        st.error(f"Error generating quote with OpenAI: {e}")
        return f"Inspiration comes from within, especially when thinking about {topic}."

def generate_image_openai(api_key: str, prompt: str) -> Optional[Image.Image]:
    """Generate a background image using DALL-E 3."""
    try:
        openai.api_key = api_key
        
        # Create a prompt for DALL-E 3
        dalle_prompt = f"Create a beautiful, artistic background image that would complement this quote: '{prompt}'. The image should be abstract, inspirational, and suitable for social media. Use warm, vibrant colors and avoid text or words in the image."
        
        response = openai.Image.create(
            model="dall-e-3",
            prompt=dalle_prompt,
            n=1,
            size="1024x1024",
            quality="hd"
        )
        
        image_url = response['data'][0]['url']
        img_response = requests.get(image_url)
        
        if img_response.status_code == 200:
            return Image.open(io.BytesIO(img_response.content))
        else:
            return create_default_image()
            
    except Exception as e:
        st.error(f"Error generating image with DALL-E 3: {e}")
        return create_default_image()

def overlay_quote_on_image(image: Image.Image, quote: str) -> Image.Image:
    """Overlay quote text on the background image."""
    # Resize image to 1024x1024 if needed
    if image.size != (1024, 1024):
        image = image.resize((1024, 1024), Image.Resampling.LANCZOS)
    
    # Create a copy for drawing
    result_image = image.copy()
    draw = ImageDraw.Draw(result_image)
    
    # Try to use a nice font, fallback to default if not available
    try:
        # Try to use a larger font size
        font_size = 60
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", font_size)
        except:
            font = ImageFont.load_default()
            font_size = 40
    
    # Calculate text positioning
    bbox = draw.textbbox((0, 0), quote, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (1024 - text_width) // 2
    y = (1024 - text_height) // 2
    
    # Add a semi-transparent background for better text readability
    padding = 20
    background_bbox = [
        x - padding,
        y - padding,
        x + text_width + padding,
        y + text_height + padding
    ]
    
    # Create a semi-transparent overlay
    overlay = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rectangle(background_bbox, fill=(0, 0, 0, 100))
    
    # Composite the overlay
    result_image = Image.alpha_composite(result_image.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(result_image)
    
    # Draw the text
    draw.text((x, y), quote, fill=(255, 255, 255), font=font)
    
    return result_image

def extract_keywords(quote: str) -> str:
    """Extract keywords from a quote for image search."""
    # Remove common words and punctuation
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
    
    # Clean the quote
    clean_quote = re.sub(r'[^\w\s]', '', quote.lower())
    words = clean_quote.split()
    
    # Filter out stop words and short words
    keywords = [word for word in words if word not in stop_words and len(word) > 3]
    
    # Return the first few meaningful words
    return ' '.join(keywords[:3]) if keywords else 'inspiration'



def main():
    # Header
    st.markdown('<h1 class="main-header">Quotely AI</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.4rem; color: #666;">AI-powered quote generator and background image creator for social media</p>', unsafe_allow_html=True)


    st.markdown("---")
    
    # Mode selector as clickable metric cards
    st.subheader("🚀 Choose Your Plan")
    
    # Initialize mode in session state if not exists
    if 'selected_mode' not in st.session_state:
        st.session_state.selected_mode = "Free Mode"
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Free Mode Card
        free_selected = st.session_state.selected_mode == "Free Mode"
        
        # Create the card container with custom styling
        with st.container():
            st.markdown(f"""
            <div class="metric-card" style="
                border-color: {'#ff6b9d' if free_selected else '#e0e0e0'};
                transform: {'translateY(-2px)' if free_selected else 'none'};
                box-shadow: {'0 4px 16px rgba(0, 0, 0, 0.15)' if free_selected else '0 2px 8px rgba(0, 0, 0, 0.1)'};
                background: {'linear-gradient(135deg, #fff5f7 0%, #f8f9fa 100%)' if free_selected else '#f8f9fa'};
            ">
                <h4>🎁 Free Mode</h4>
                <p>Random inspirational quotes with beautiful Unsplash background images</p>
                <ul style="margin: 0.5rem 0; padding-left: 1.5rem;">
                    <li>No API keys required</li>
                    <li>Unlimited random quotes</li>
                    <li>High-quality stock photos</li>
                    <li>Ready to use immediately</li>
                </ul>
                <div style="text-align: center; margin-top: 1rem;">
                    <span style="
                        background: {'#ff6b9d' if free_selected else '#667eea'};
                        color: white;
                        padding: 0.5rem 1rem;
                        border-radius: 8px;
                        font-weight: 600;
                        display: inline-block;
                    ">{'✓ Selected' if free_selected else 'Click to Select'}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        if st.button("Select Free Mode", key="free_btn", use_container_width=True):
            st.session_state.selected_mode = "Free Mode"
            st.success("🎁 Free Mode selected! You can now generate random quotes and images.")
            st.rerun()
    
    with col2:
        # Pro Mode Card
        pro_selected = st.session_state.selected_mode == "Pro Mode"
        
        # Create the card container with custom styling
        with st.container():
            st.markdown(f"""
            <div class="metric-card" style="
                border-color: {'#ff6b9d' if pro_selected else '#e0e0e0'};
                transform: {'translateY(-2px)' if pro_selected else 'none'};
                box-shadow: {'0 4px 16px rgba(0, 0, 0, 0.15)' if pro_selected else '0 2px 8px rgba(0, 0, 0, 0.1)'};
                background: {'linear-gradient(135deg, #fff5f7 0%, #f8f9fa 100%)' if pro_selected else '#f8f9fa'};
            ">
                                 <h4>🚀 Pro Mode</h4>
                 <p>Custom GPT-4o-mini quotes with DALL-E 3 background images</p>
                <ul style="margin: 0.5rem 0; padding-left: 1rem;">
                    <li>OpenAI API key required</li>
                    <li>Personalized quotes</li>
                    <li>AI-generated backgrounds</li>
                    <li>Topic-based generation</li>
                </ul>
                <div style="text-align: center; margin-top: 1rem;">
                    <span style="
                        background: {'#ff6b9d' if pro_selected else '#667eea'};
                        color: white;
                        padding: 0.5rem 1rem;
                        border-radius: 8px;
                        font-weight: 600;
                        display: inline-block;
                    ">{'✓ Selected' if pro_selected else 'Click to Select'}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        if st.button("Select Pro Mode", key="pro_btn", use_container_width=True):
            st.session_state.selected_mode = "Pro Mode"
            st.success("🚀 Pro Mode selected! You can now generate custom quotes with GPT-4o-mini and DALL-E 3 images.")
            st.rerun()
    
    # Use the selected mode from session state
    mode = st.session_state.selected_mode
    
    # Show current selection
    # st.info(f"🎯 **Currently selected:** {mode}")
    
    # Initialize session state
    if 'current_quote' not in st.session_state:
        st.session_state.current_quote = ""
    if 'current_author' not in st.session_state:
        st.session_state.current_author = ""
    if 'current_image' not in st.session_state:
        st.session_state.current_image = None
    
    # Free Mode
    if mode == "Free Mode":
        st.subheader("🎁 Free Mode - Random Quotes & Unsplash Images")
        st.info("Get random inspirational quotes with beautiful background images from Unsplash.")
        
        if st.button("🎲 Generate Quote & Image", use_container_width=True):
            with st.spinner("Generating your quote and image..."):
                # Get random quote
                quote, author = get_random_quote()
                st.session_state.current_quote = quote
                st.session_state.current_author = author
                
                # Extract keywords and get image
                keywords = extract_keywords(quote)
                image = get_unsplash_image(keywords)
                st.session_state.current_image = image
    
    # Pro Mode
    else:
        st.subheader("🚀 Pro Mode - Custom Quotes & DALL-E 3 Images")
        st.info("Generate custom quotes with GPT-4o-mini and create unique background images using DALL-E 3.")
        
        # API key input
        api_key = st.text_input(
            "Enter your OpenAI API Key:",
            help="Your OpenAI API key is required for Pro Mode features"
        )
        
        # Topic input
        topic = st.text_input(
            "Enter a topic or word for your quote:",
            placeholder="e.g., success, motivation, creativity, love...",
            help="What would you like your quote to be about?"
        )
        
        if st.button("🎨 Generate Custom Quote & Image", use_container_width=True, disabled=not api_key or not topic):
            if not api_key or not topic:
                st.warning("Please enter both your OpenAI API key and a topic.")
            else:
                with st.spinner("Generating your custom quote and image..."):
                    # Generate custom quote
                    quote = generate_quote_openai(api_key, topic)
                    st.session_state.current_quote = quote
                    st.session_state.current_author = "AI Generated"
                    
                    # Generate custom image
                    image = generate_image_openai(api_key, quote)
                    st.session_state.current_image = image
    
    st.markdown("---")
    
    # Display results
    if st.session_state.current_quote:
        # Display quote in a copyable text box
        st.subheader("💬 Your Quote :")
        
        # Create a styled quote container
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border: 2px solid #667eea;
            border-radius: 15px;
            font-size: 1.75rem;
            padding: 2rem;
            margin: 1rem 0;
            box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        ">{st.session_state.current_quote}
        <p>- {st.session_state.current_author}</p>
        """, unsafe_allow_html=True)
        
        # Display the background image in a smaller, framed container
        if st.session_state.current_image:
            st.subheader("🖼️ Background Image :")
            
            # Create a container with custom styling for the image
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                # Display image with controlled size
                st.image(
                    st.session_state.current_image, 
                    width=500,  # Fixed width for better presentation
                    caption="Generated Image"
                )
                
                # st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Download options for the background image
            st.markdown("### 📥 Download Options")
            
            # Create a container for download buttons
            # st.markdown("""
            # <div style="
            #     background: #f8f9fa;
            #     border: 1px solid #e0e0e0;
            #     border-radius: 12px;
            #     padding: 1.5rem;
            #     margin: 1rem 0;
            # ">
            # """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Convert image to bytes for download
                img_buffer = io.BytesIO()
                resized_img = st.session_state.current_image.resize((1080, 1080), Image.Resampling.LANCZOS)
                resized_img.save(img_buffer, format='JPEG', quality=95)
                img_buffer.seek(0)
                
                st.download_button(
                    label="📱 Social Media",
                    data=img_buffer.getvalue(),
                    file_name="quotely_ai_social_media.jpg",
                    mime="image/jpeg",
                    use_container_width=True,
                    help="Download image optimized for social media"
                )
                st.markdown("*1080×1080 pixels*")
            
            with col2:
                # Convert image to bytes for download
                img_buffer = io.BytesIO()
                resized_img = st.session_state.current_image.resize((1920, 1080), Image.Resampling.LANCZOS)
                resized_img.save(img_buffer, format='JPEG', quality=95)
                img_buffer.seek(0)
                
                st.download_button(
                    label="🖥️ Desktop Wallpaper",
                    data=img_buffer.getvalue(),
                    file_name="quotely_ai_wallpaper.jpg",
                    mime="image/jpeg",
                    use_container_width=True,
                    help="Download image optimized for desktop wallpaper"
                )
                st.markdown("*1920×1080 pixels*")
            
            with col3:
                # Convert image to bytes for download
                img_buffer = io.BytesIO()
                print_width = int(8.5 * 300)  # 8.5 inches
                print_height = int(11 * 300)   # 11 inches
                resized_img = st.session_state.current_image.resize((print_width, print_height), Image.Resampling.LANCZOS)
                resized_img.save(img_buffer, format='JPEG', quality=95)
                img_buffer.seek(0)
                
                st.download_button(
                    label="📄 Print Quality",
                    data=img_buffer.getvalue(),
                    file_name="quotely_ai_print.jpg",
                    mime="image/jpeg",
                    use_container_width=True,
                    help="Download high-resolution image for printing"
                )
                st.markdown("*300 DPI resolution*")
            
            st.markdown("</div>", unsafe_allow_html=True)
    

if __name__ == "__main__":
    main()
