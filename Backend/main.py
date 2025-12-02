import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import requests
import tempfile
import wikipedia
import re
from wikipedia.exceptions import DisambiguationError
import time
from urllib.parse import urlparse
from typing import Optional, Dict, Any

app = FastAPI()

PIXABAY_API_KEY = "52847543-c9a6f98487734de5ba0d32de1"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PPTConfig(BaseModel):
    template: str = "modern"
    theme: str = "modern"
    font: str = "inter"
    slideCount: int = 5

class TopicRequest(BaseModel):
    topic: str
    config: Optional[PPTConfig] = None

# Fallback images in case Pixabay fails
FALLBACK_IMAGES = [
    "https://images.unsplash.com/photo-1498050108023-c5249f4df085?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2072&q=80",
    "https://images.unsplash.com/photo-1451187580459-43490279c0fa?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2072&q=80",
    "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2074&q=80",
    "https://images.unsplash.com/photo-1551288049-bebda4e38f71?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2070&q=80",
    "https://images.unsplash.com/photo-1559028012-481c04fa702d?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2070&q=80"
]

# Theme configurations
THEME_CONFIGS = {
    "modern": {
        "primary_color": RGBColor(76, 175, 80),  # Green
        "secondary_color": RGBColor(33, 150, 243),  # Blue
        "accent_color": RGBColor(255, 87, 34),  # Orange
        "background_color": RGBColor(255, 255, 255),
        "text_color": RGBColor(51, 51, 51),
        "header_color": RGBColor(76, 175, 80)
    },
    "corporate": {
        "primary_color": RGBColor(44, 62, 80),  # Dark Blue
        "secondary_color": RGBColor(52, 152, 219),  # Light Blue
        "accent_color": RGBColor(231, 76, 60),  # Red
        "background_color": RGBColor(255, 255, 255),
        "text_color": RGBColor(51, 51, 51),
        "header_color": RGBColor(44, 62, 80)
    },
    "creative": {
        "primary_color": RGBColor(255, 154, 158),  # Pink
        "secondary_color": RGBColor(254, 207, 239),  # Light Pink
        "accent_color": RGBColor(155, 81, 224),  # Purple
        "background_color": RGBColor(255, 255, 255),
        "text_color": RGBColor(51, 51, 51),
        "header_color": RGBColor(255, 154, 158)
    },
    "professional": {
        "primary_color": RGBColor(0, 184, 148),  # Teal
        "secondary_color": RGBColor(0, 206, 201),  # Light Teal
        "accent_color": RGBColor(253, 203, 110),  # Yellow
        "background_color": RGBColor(255, 255, 255),
        "text_color": RGBColor(51, 51, 51),
        "header_color": RGBColor(0, 184, 148)
    }
}

# Font configurations
FONT_CONFIGS = {
    "inter": "Inter",
    "roboto": "Roboto",
    "montserrat": "Montserrat",
    "poppins": "Poppins",
    "open-sans": "Open Sans"
}

# --- Get Wikipedia content as bullet points ---
def get_wikipedia_points(topic: str, max_points=50):
    try:
        wikipedia.set_lang("en")
        try:
            content = wikipedia.summary(topic, sentences=max_points)
        except DisambiguationError as e:
            content = wikipedia.summary(e.options[0], sentences=max_points)
        except:
            content = wikipedia.page(topic).content

        # Clean content
        content = re.sub(r'\n+', '\n', content)
        content = re.sub(r'==.*?==', '', content)
        content = re.sub(r'\[[0-9]+\]', '', content)

        # Split into sentences for bullet points
        sentences = re.split(r'(?<=[.!?]) +', content)
        points = [s.strip() for s in sentences if len(s.strip()) > 10]
        return points if points else [f"Information about {topic} could not be found."]
    except Exception as e:
        print("Wikipedia fetch failed:", e)
        return [f"Information about {topic} could not be found."]

# --- Download image with retry logic ---
def download_image_with_retry(img_url, max_retries=2, timeout=10):
    for attempt in range(max_retries):
        try:
            response = requests.get(img_url, timeout=timeout, stream=True)
            if response.status_code == 200 and "image" in response.headers.get("Content-Type", ""):
                return response.content
            else:
                print(f"Invalid response for {img_url}: {response.status_code}")
        except requests.exceptions.Timeout:
            print(f"Timeout attempt {attempt + 1} for {img_url}")
        except requests.exceptions.RequestException as e:
            print(f"Request failed attempt {attempt + 1} for {img_url}: {e}")
        
        # Wait before retry
        if attempt < max_retries - 1:
            time.sleep(1)
    
    return None

# --- Get multiple images from Pixabay with better error handling ---
def get_image_urls(topic, max_images=15):
    query = topic.replace(' ', '+')
    url = f"https://pixabay.com/api/?key={PIXABAY_API_KEY}&q={query}&image_type=photo&per_page={max_images}"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        if data["hits"]:
            image_urls = []
            for hit in data["hits"][:max_images]:
                # Prefer webformatURL which is smaller and faster to download
                img_url = hit.get("webformatURL") or hit.get("largeImageURL")
                if img_url:
                    image_urls.append(img_url)
            print(f"Found {len(image_urls)} images from Pixabay")
            return image_urls
        else:
            print("No images found on Pixabay, using fallback")
            return FALLBACK_IMAGES
    except Exception as e:
        print("Pixabay API request failed:", e)
        return FALLBACK_IMAGES

# --- Create professional PPT template with theme ---
def create_professional_template(theme_config: Dict[str, Any]):
    prs = Presentation()
    
    # Set slide dimensions (16:9 aspect ratio)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    return prs

# --- Add title slide with theme ---
def add_title_slide(prs, topic, theme_config, font_family):
    slide_layout = prs.slide_layouts[0]  # Title slide layout
    slide = prs.slides.add_slide(slide_layout)
    
    # Title
    title_shape = slide.shapes.title
    title_shape.text = topic.upper()
    title_frame = title_shape.text_frame
    title_frame.paragraphs[0].font.size = Pt(44)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = theme_config["primary_color"]
    title_frame.paragraphs[0].font.name = font_family
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Subtitle
    subtitle_shape = slide.placeholders[1]
    subtitle_shape.text = "Professional Presentation"
    subtitle_frame = subtitle_shape.text_frame
    subtitle_frame.paragraphs[0].font.size = Pt(24)
    subtitle_frame.paragraphs[0].font.color.rgb = theme_config["secondary_color"]
    subtitle_frame.paragraphs[0].font.name = font_family
    subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# --- Add content slide with professional formatting and theme ---
def add_content_slide(prs, slide_info, slide_number, total_slides, theme_config, font_family, image_urls=None):
    # Use blank layout
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Add background rectangle for header
    header_left = Inches(0)
    header_top = Inches(0)
    header_width = prs.slide_width
    header_height = Inches(1)
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, header_left, header_top, header_width, header_height
    )
    header.fill.solid()
    header.fill.fore_color.rgb = theme_config["header_color"]
    header.line.fill.background()
    
    # Add slide title in header
    title_left = Inches(0.5)
    title_top = Inches(0.2)
    title_width = prs.slide_width - Inches(1)
    title_height = Inches(0.6)
    title_box = slide.shapes.add_textbox(title_left, title_top, title_width, title_height)
    title_frame = title_box.text_frame
    title_frame.text = slide_info["title"]
    title_frame.paragraphs[0].font.size = Pt(28)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    title_frame.paragraphs[0].font.name = font_family
    title_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
    
    # Add slide number
    slide_num_left = prs.slide_width - Inches(1.5)
    slide_num_top = Inches(0.3)
    slide_num_width = Inches(1)
    slide_num_height = Inches(0.4)
    slide_num_box = slide.shapes.add_textbox(slide_num_left, slide_num_top, slide_num_width, slide_num_height)
    slide_num_frame = slide_num_box.text_frame
    slide_num_frame.text = f"{slide_number}/{total_slides}"
    slide_num_frame.paragraphs[0].font.size = Pt(16)
    slide_num_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    slide_num_frame.paragraphs[0].font.name = font_family
    slide_num_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    
    # Content area
    content_left = Inches(0.5)
    content_top = Inches(1.5)
    content_width = prs.slide_width / 2 - Inches(1)
    content_height = prs.slide_height - Inches(2.5)
    
    content_box = slide.shapes.add_textbox(content_left, content_top, content_width, content_height)
    content_frame = content_box.text_frame
    content_frame.word_wrap = True
    content_frame.vertical_anchor = MSO_ANCHOR.TOP
    
    # Add bullet points with proper formatting and theme
    for i, point in enumerate(slide_info["content"]):
        if i == 0:
            paragraph = content_frame.paragraphs[0]
        else:
            paragraph = content_frame.add_paragraph()
        
        paragraph.text = point
        paragraph.level = 0
        paragraph.font.size = Pt(18)
        paragraph.font.color.rgb = theme_config["text_color"]
        paragraph.space_after = Pt(12)
        paragraph.space_before = Pt(6)
        paragraph.font.name = font_family
    
    # Image area
    if image_urls and len(image_urls) > 0:
        img_left = prs.slide_width / 2 + Inches(0.25)
        img_top = Inches(1.5)
        img_width = prs.slide_width / 2 - Inches(0.75)
        img_height = prs.slide_height - Inches(2)
        
        # Create image container with border
        img_container = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, img_left, img_top, img_width, img_height
        )
        img_container.fill.background()
        img_container.line.width = Pt(2)
        img_container.line.color.rgb = theme_config["secondary_color"]
        
        # Add images inside container
        num_images = min(2, len(image_urls))
        if num_images > 0:
            individual_img_height = (img_height - Inches(0.2 * (num_images - 1))) / num_images
            
            successful_images = 0
            for idx, img_url in enumerate(image_urls[:num_images]):
                try:
                    current_img_top = img_top + (individual_img_height + Inches(0.2)) * successful_images
                    
                    # Download image with retry logic
                    img_content = download_image_with_retry(img_url)
                    
                    if img_content:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                            tmp.write(img_content)
                            # Add slight padding inside container
                            slide.shapes.add_picture(
                                tmp.name, 
                                img_left + Inches(0.1), 
                                current_img_top + Inches(0.1), 
                                img_width - Inches(0.2), 
                                individual_img_height - Inches(0.2)
                            )
                        successful_images += 1
                        print(f"Successfully added image {successful_images} for slide {slide_number}")
                    else:
                        print(f"Failed to download image after retries: {img_url}")
                        
                except Exception as e:
                    print(f"Image processing failed for {img_url}: {e}")
            
            # If no images were successfully downloaded, add a placeholder text
            if successful_images == 0:
                placeholder_left = img_left + Inches(0.5)
                placeholder_top = img_top + img_height/2 - Inches(0.5)
                placeholder_width = img_width - Inches(1)
                placeholder_height = Inches(1)
                placeholder_box = slide.shapes.add_textbox(placeholder_left, placeholder_top, placeholder_width, placeholder_height)
                placeholder_frame = placeholder_box.text_frame
                placeholder_frame.text = "Images not available"
                placeholder_frame.paragraphs[0].font.size = Pt(16)
                placeholder_frame.paragraphs[0].font.color.rgb = RGBColor(128, 128, 128)
                placeholder_frame.paragraphs[0].font.name = font_family
                placeholder_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# --- Create PPT with professional design and customization ---
def create_ppt(topic: str, slides: list, images: list, config: PPTConfig):
    # Get theme and font configurations
    theme_config = THEME_CONFIGS.get(config.theme, THEME_CONFIGS["modern"])
    font_family = FONT_CONFIGS.get(config.font, FONT_CONFIGS["inter"])
    
    prs = create_professional_template(theme_config)
    
    # Add title slide
    add_title_slide(prs, topic, theme_config, font_family)
    
    # Add content slides
    for i, slide_info in enumerate(slides, 1):
        # Get images for this slide (rotate through available images)
        if images:
            start_idx = (i * 2) % len(images)
            slide_images = images[start_idx:start_idx + 2]
        else:
            slide_images = []
            
        add_content_slide(prs, slide_info, i + 1, len(slides) + 1, theme_config, font_family, slide_images)
    
    file_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pptx").name
    prs.save(file_path)
    return file_path

# --- Endpoint ---
@app.post("/generate_ppt/")
async def generate_ppt(data: TopicRequest):
    topic = data.topic.strip()
    config = data.config or PPTConfig()  # Use default config if none provided
    
    print(f"Generating PPT for topic: {topic}")
    print(f"Configuration: {config.dict()}")
    
    points = get_wikipedia_points(topic, max_points=50)
    print(f"Found {len(points)} content points")
    
    images = get_image_urls(topic, max_images=15)
    print(f"Using {len(images)} images")

    # Split points into specified number of content slides
    num_content_slides = max(3, min(10, config.slideCount - 1))  # -1 for title slide
    points_per_slide = max(1, len(points) // num_content_slides)
    slides = []
    
    for i in range(num_content_slides):
        chunk = points[i * points_per_slide: (i + 1) * points_per_slide]
        if not chunk and i == 0:
            chunk = ["Key information about this topic will be presented across multiple slides."]
        elif not chunk:
            chunk = [f"Additional aspects of {topic} are covered in this presentation."]
            
        slides.append({
            "title": f"{topic} - Part {i + 1}",
            "content": chunk
        })

    print(f"Created {len(slides)} content slides")
    ppt_path = create_ppt(topic, slides, images, config)
    print(f"PPT saved to: {ppt_path}")
    
    return FileResponse(
        ppt_path,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=f"{topic.replace(' ', '_')}_presentation.pptx"
    )

@app.get("/")
async def home():
    return JSONResponse({
        "message": "✅ Enhanced AI PPT Maker Running",
        "features": [
            "Custom templates and themes",
            "Multiple font options", 
            "Adjustable slide count",
            "Professional formatting"
        ]
    })

# Health check endpoint
@app.get("/health")
async def health_check():
    return JSONResponse({"status": "healthy", "service": "AI PPT Maker"})