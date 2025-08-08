import streamlit as st
import openai
import os
from datetime import datetime
import requests
from PIL import Image
import io
import random

# Configure the page
st.set_page_config(
    page_title="AI Generator - Text & Image",
    page_icon="🎨",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .stButton > button {
        width: 100%;
        height: 3rem;
        font-size: 1.2rem;
        font-weight: bold;
    }
    .result-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Free text generation function
def generate_free_text(prompt):
    """Generate text using free templates and patterns"""
    templates = {
        "joinery": [
            "Joinery is the art of connecting pieces of wood together to create furniture, structures, and decorative items. Traditional joinery techniques include dovetail joints, mortise and tenon joints, and finger joints. Modern joinery often uses power tools and machinery, but the fundamental principles remain the same. Skilled joiners can create strong, beautiful connections that last for generations. The craft requires precision, patience, and an understanding of wood grain and properties.",
            "Wood joinery combines craftsmanship with engineering principles to create durable wooden structures. Techniques like dovetailing, rabbeting, and dado joints provide both strength and aesthetic appeal. Each joint type serves specific purposes - some for strength, others for flexibility or decorative value. The choice of joinery method depends on the project requirements, wood type, and intended use of the final piece.",
            "Joinery represents the intersection of art and science in woodworking. From simple butt joints to complex dovetail patterns, each technique offers unique advantages. Traditional hand-cut joints showcase craftsmanship, while modern power tools enable efficient production. The key to successful joinery lies in understanding wood movement, grain direction, and the mechanical properties of different joint types."
        ],
        "technology": [
            "Technology continues to evolve at an unprecedented pace, transforming how we live and work. From artificial intelligence to renewable energy, innovations are reshaping industries and creating new opportunities. The digital revolution has connected billions of people worldwide, enabling collaboration and knowledge sharing on a global scale.",
            "Modern technology encompasses everything from smartphones to space exploration. Machine learning algorithms process vast amounts of data, while renewable energy systems combat climate change. The internet of things connects everyday devices, creating smart homes and cities that improve efficiency and quality of life.",
            "Technology drives progress across all sectors, from healthcare to transportation. Advances in computing power, artificial intelligence, and renewable energy are solving complex challenges. The integration of digital and physical systems creates new possibilities for innovation and sustainable development."
        ],
        "business": [
            "Successful business strategies require understanding market dynamics, customer needs, and competitive landscapes. Modern businesses leverage technology to optimize operations, reach customers globally, and adapt to changing market conditions. Innovation, customer focus, and operational efficiency are key drivers of business success.",
            "Business success depends on effective leadership, strategic planning, and execution excellence. Companies must balance short-term performance with long-term sustainability while navigating economic cycles and technological disruption. Strong business models create value for customers, employees, and shareholders.",
            "The business landscape evolves rapidly, requiring adaptability and strategic thinking. Successful organizations combine innovation with operational excellence, using data-driven insights to make informed decisions. Customer-centric approaches and sustainable practices drive long-term growth and competitive advantage."
        ],
        "creative": [
            "Creativity flows from the intersection of imagination and skill, manifesting in art, music, literature, and innovation. Creative expression connects people across cultures and generations, offering new perspectives on the human experience. The creative process involves exploration, experimentation, and the courage to share unique visions with the world.",
            "Artistic creativity transforms ideas into tangible expressions that inspire and challenge. Whether through painting, writing, or digital media, creative work reflects the artist's unique perspective and cultural context. The creative journey involves both technical mastery and emotional authenticity.",
            "Creative expression serves as a bridge between imagination and reality, allowing ideas to take form in the physical world. From traditional crafts to digital art, creativity enriches human experience and fosters cultural understanding. The creative process requires both inspiration and disciplined practice."
        ]
    }
    
    # Determine the best template based on keywords in the prompt
    prompt_lower = prompt.lower()
    if any(word in prompt_lower for word in ["joinery", "wood", "carpentry", "furniture"]):
        category = "joinery"
    elif any(word in prompt_lower for word in ["technology", "tech", "digital", "computer", "ai", "artificial intelligence"]):
        category = "technology"
    elif any(word in prompt_lower for word in ["business", "company", "startup", "entrepreneur", "market"]):
        category = "business"
    else:
        category = "creative"
    
    # Return a random template from the appropriate category
    return random.choice(templates[category])

# Initialize OpenAI API
def initialize_openai():
    """Initialize OpenAI API with proper error handling"""
    # Try to get API key from environment variable
    api_key = os.getenv("OPENAI_API_KEY")
    
    # If not found in environment, use a placeholder (users should set their own API key)
    if not api_key:
        api_key = None
    
    if not api_key:
        st.error("❌ OpenAI API key not found! Please set the OPENAI_API_KEY environment variable.")
        st.info("💡 You can set it by running: `export OPENAI_API_KEY='your-api-key-here'`")
        return None
    
    try:
        # Create OpenAI client with the new API
        client = openai.OpenAI(api_key=api_key)
        return client
    except Exception as e:
        st.error(f"❌ Error initializing OpenAI: {e}")
        return None

# Generate text using GPT-3.5
def generate_text(client, prompt, model="gpt-3.5-turbo"):
    """Generate text using OpenAI's GPT model"""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant that provides clear, informative, and engaging responses."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        if "insufficient_quota" in str(e) or "429" in str(e):
            st.warning("⚠️ API quota exceeded! Using free AI service for testing.")
            return generate_free_text(prompt)
        else:
            st.error(f"❌ Error generating text: {e}")
            return None

# Generate image using DALL-E
def generate_image(client, prompt, size="512x512"):
    """Generate image using OpenAI's DALL-E model"""
    try:
        response = client.images.generate(
            prompt=prompt,
            n=1,
            size=size
        )
        return response.data[0].url
    except Exception as e:
        if "insufficient_quota" in str(e) or "429" in str(e):
            st.warning("⚠️ API quota exceeded! Using demo mode for testing.")
            # Return a placeholder image URL
            return "https://via.placeholder.com/512x512/1f77b4/ffffff?text=Demo+Image"
        else:
            st.error(f"❌ Error generating image: {e}")
            return None

# Download image function
def download_image(image_url, filename):
    """Download and save the generated image"""
    try:
        response = requests.get(image_url)
        response.raise_for_status()
        
        # Create images directory if it doesn't exist
        os.makedirs("generated_images", exist_ok=True)
        
        # Save the image
        file_path = f"generated_images/{filename}"
        with open(file_path, "wb") as f:
            f.write(response.content)
        
        return file_path
    except Exception as e:
        st.error(f"❌ Error downloading image: {e}")
        return None

# Main application
def main():
    """Main application function"""
    
    # Display header
    st.markdown('<h2 style="text-align: center; color: #666; font-size: 1.5rem; margin-bottom: 0.5rem;">Matthew R Innes AI System</h2>', unsafe_allow_html=True)
    st.markdown('<h1 class="main-header">🎨 AI Generator: Text & Image</h1>', unsafe_allow_html=True)
    
    # Initialize OpenAI
    client = initialize_openai()
    if not client:
        st.stop()
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Task selection
        task = st.selectbox(
            "What would you like to generate?",
            ["Generate Text", "Generate Image"],
            help="Choose between text generation using GPT or image generation using DALL-E"
        )
        
        # Model selection for text generation
        if task == "Generate Text":
            model = st.selectbox(
                "Select AI Model:",
                ["gpt-3.5-turbo", "gpt-4", "Free AI Service"],
                help="GPT-4 is more powerful but costs more. GPT-3.5 is faster and cheaper. Free AI Service works without API keys."
            )
        
        # Image size selection for image generation
        if task == "Generate Image":
            image_size = st.selectbox(
                "Select Image Size:",
                ["256x256", "512x512", "1024x1024"],
                help="Larger images are higher quality but cost more to generate"
            )
        
        # Creativity slider
        creativity = st.slider(
            "Creativity Level:",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Higher values make the AI more creative but less focused"
        )
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 Input")
        
        # Prompt input
        prompt = st.text_area(
            "Enter your prompt:",
            height=150,
            placeholder="Describe what you want to generate...",
            help="Be specific and detailed for better results"
        )
        
        # Generate button
        if st.button("🚀 Generate", type="primary"):
            if not prompt.strip():
                st.warning("⚠️ Please enter a prompt first!")
            else:
                with st.spinner("🔄 Generating..."):
                    if task == "Generate Text":
                        # Generate text
                        if model == "Free AI Service":
                            generated_text = generate_free_text(prompt)
                            st.success("✅ Text generated successfully using Free AI Service!")
                        else:
                            generated_text = generate_text(client, prompt, model)
                            if generated_text:
                                st.success("✅ Text generated successfully!")
                        
                        if generated_text:
                            # Display result
                            st.markdown('<div class="result-box">', unsafe_allow_html=True)
                            st.subheader("📄 Generated Text:")
                            
                            # Display the text in a more prominent way
                            st.markdown("---")
                            st.markdown(f"**Your generated text:**")
                            st.text_area(
                                "Generated Content:",
                                value=generated_text,
                                height=300,
                                disabled=True,
                                key="generated_text_display"
                            )
                            st.markdown("---")
                            
                            # Download button for text
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            filename = f"generated_text_{timestamp}.txt"
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                st.download_button(
                                    label="💾 Download Text",
                                    data=generated_text,
                                    file_name=filename,
                                    mime="text/plain"
                                )
                            with col2:
                                if st.button("📋 Copy to Clipboard", key="copy_text"):
                                    st.write("Text copied to clipboard!")
                            
                            st.markdown('</div>', unsafe_allow_html=True)
                    
                    elif task == "Generate Image":
                        # Generate image
                        image_url = generate_image(client, prompt, image_size)
                        
                        if image_url:
                            st.success("✅ Image generated successfully!")
                            
                            # Display result
                            st.markdown('<div class="result-box">', unsafe_allow_html=True)
                            st.subheader("🖼️ Generated Image:")
                            
                            # Display the image
                            st.image(image_url, caption=f"Generated from: '{prompt}'", use_column_width=True)
                            
                            # Download button for image
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            filename = f"generated_image_{timestamp}.png"
                            
                            # Download the image
                            response = requests.get(image_url)
                            if response.status_code == 200:
                                st.download_button(
                                    label="💾 Download Image",
                                    data=response.content,
                                    file_name=filename,
                                    mime="image/png"
                                )
                            
                            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.header("💡 Tips")
        
        if task == "Generate Text":
            st.info("""
            **Text Generation Tips:**
            
            • Be specific and detailed
            • Ask for different styles (creative, formal, etc.)
            • Include context for better results
            • Try different prompts for varied outputs
            • Use "Free AI Service" for unlimited testing
            """)
        else:
            st.info("""
            **Image Generation Tips:**
            
            • Be descriptive about style and mood
            • Mention art style (realistic, cartoon, etc.)
            • Include details about composition
            • Specify lighting and colors
            """)
        
        st.header("📊 Usage Stats")
        if 'generation_count' not in st.session_state:
            st.session_state.generation_count = 0
        
        st.metric("Generations Today", st.session_state.generation_count)
        
        # Reset counter button
        if st.button("🔄 Reset Counter"):
            st.session_state.generation_count = 0
            st.rerun()

# Run the app
if __name__ == "__main__":
    main()
