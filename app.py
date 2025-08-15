# =============================================================================
# HUGGING FACE SPACES APP: Text-to-Speech (TTS) Web Interface
# AI Application Engineer Course - Assignment 07
# Author: ThangND8
# Date: 2024
# =============================================================================

"""
HUGGING FACE SPACES IMPLEMENTATION:
- Web interface cho TTS model sử dụng Gradio
- Hỗ trợ cả Tiếng Việt và Tiếng Anh
- Upload text hoặc nhập trực tiếp
- Download audio files
- Real-time audio preview
"""

import gradio as gr
import torch
import soundfile as sf
import numpy as np
import os
import tempfile
from transformers import VitsModel, AutoTokenizer
import time

# =============================================================================
# GLOBAL VARIABLES
# =============================================================================
MODELS = {
    'vietnamese': {
        'name': 'facebook/mms-tts-vie',
        'language': 'Tiếng Việt',
        'description': 'Vietnamese Text-to-Speech Model'
    },
    'english': {
        'name': 'facebook/mms-tts-eng',
        'language': 'English',
        'description': 'English Text-to-Speech Model'
    }
}

# Cache cho models đã load
loaded_models = {}
loaded_tokenizers = {}

# =============================================================================
# MODEL LOADING FUNCTIONS
# =============================================================================
def load_model(language):
    """
    Load model và tokenizer cho ngôn ngữ được chọn
    
    Args:
        language (str): 'vietnamese' hoặc 'english'
    """
    if language not in MODELS:
        raise ValueError(f"Language '{language}' not supported")
    
    # Kiểm tra xem model đã được load chưa
    if language in loaded_models:
        return loaded_models[language], loaded_tokenizers[language]
    
    model_info = MODELS[language]
    print(f"Loading {model_info['language']} model: {model_info['name']}")
    
    # Load model và tokenizer
    model = VitsModel.from_pretrained(model_info['name'])
    tokenizer = AutoTokenizer.from_pretrained(model_info['name'])
    
    # Cache models
    loaded_models[language] = model
    loaded_tokenizers[language] = tokenizer
    
    return model, tokenizer

# =============================================================================
# TTS GENERATION FUNCTION
# =============================================================================
def generate_tts(text, language, progress=gr.Progress()):
    """
    Tạo TTS audio từ text input
    
    Args:
        text (str): Input text
        language (str): Ngôn ngữ ('vietnamese' hoặc 'english')
        progress: Gradio progress bar
        
    Returns:
        tuple: (audio_file_path, audio_info)
    """
    try:
        if not text.strip():
            return None, "❌ Vui lòng nhập text để chuyển đổi thành âm thanh"
        
        progress(0.2, desc="Loading model...")
        
        # Load model và tokenizer
        model, tokenizer = load_model(language)
        
        progress(0.4, desc="Tokenizing text...")
        
        # Tokenize text
        inputs = tokenizer(text, return_tensors="pt")
        
        progress(0.6, desc="Generating audio...")
        
        # Generate audio
        with torch.no_grad():
            output = model(**inputs).waveform
        
        progress(0.8, desc="Processing audio...")
        
        # Process audio tensor
        audio_data = output.squeeze().cpu().numpy()
        
        # Normalize audio
        if np.max(np.abs(audio_data)) > 1.0:
            audio_data = audio_data / np.max(np.abs(audio_data))
        
        # Convert to proper format
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        progress(0.9, desc="Saving audio...")
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            sf.write(tmp_file.name, audio_data, model.config.sampling_rate, 
                    format='WAV', subtype='PCM_16')
            audio_path = tmp_file.name
        
        # Audio info
        duration = len(audio_data) / model.config.sampling_rate
        audio_info = f"""
        ✅ **Audio Generated Successfully!**
        
        📝 **Input Text:** {text}
        🌍 **Language:** {MODELS[language]['language']}
        ⏱️ **Duration:** {duration:.2f} seconds
        📊 **Sampling Rate:** {model.config.sampling_rate} Hz
        🎵 **Audio Shape:** {audio_data.shape}
        📁 **File:** {os.path.basename(audio_path)}
        """
        
        progress(1.0, desc="Completed!")
        
        return audio_path, audio_info
        
    except Exception as e:
        error_msg = f"❌ **Error generating audio:** {str(e)}"
        return None, error_msg

# =============================================================================
# GRADIO INTERFACE
# =============================================================================
def create_interface():
    """Tạo Gradio interface cho TTS app"""
    
    # CSS styling
    css = """
    .gradio-container {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .header {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .language-tabs {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 15px;
    }
    .output-box {
        background: #e8f5e8;
        border-radius: 10px;
        padding: 15px;
        border-left: 5px solid #28a745;
    }
    """
    
    with gr.Blocks(css=css, title="TTS Model Demo - AI Application Engineer") as demo:
        
        # Header
        gr.HTML("""
        <div class="header">
            <h1>🎵 Text-to-Speech Model Demo</h1>
            <h3>AI Application Engineer Course - Assignment 07</h3>
            <p>Chuyển đổi text thành âm thanh sử dụng Hugging Face Models</p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                # Language selection
                gr.HTML("<h3>🌍 Chọn Ngôn Ngữ / Select Language</h3>")
                language_radio = gr.Radio(
                    choices=[
                        ("🇻🇳 Tiếng Việt (Vietnamese)", "vietnamese"),
                        ("🇺🇸 English", "english")
                    ],
                    value="vietnamese",
                    label="Language Selection"
                )
                
                # Text input
                gr.HTML("<h3>📝 Nhập Text / Enter Text</h3>")
                text_input = gr.Textbox(
                    label="Input Text",
                    placeholder="Nhập text bạn muốn chuyển đổi thành âm thanh...",
                    lines=4,
                    max_lines=8
                )
                
                # Generate button
                generate_btn = gr.Button(
                    "🎵 Generate Audio",
                    variant="primary",
                    size="lg"
                )
                
                # Sample texts
                gr.HTML("<h3>💡 Sample Texts</h3>")
                with gr.Row():
                    vietnamese_sample = gr.Button("🇻🇳 Tiếng Việt Sample")
                    english_sample = gr.Button("🇺🇸 English Sample")
                
                # Instructions
                gr.HTML("""
                <div style="background: #fff3cd; padding: 15px; border-radius: 10px; border-left: 5px solid #ffc107;">
                    <h4>📋 Hướng Dẫn / Instructions:</h4>
                    <ol>
                        <li>Chọn ngôn ngữ (Vietnamese hoặc English)</li>
                        <li>Nhập text bạn muốn chuyển đổi</li>
                        <li>Nhấn "Generate Audio"</li>
                        <li>Chờ model xử lý và tạo âm thanh</li>
                        <li>Nghe preview và download file</li>
                    </ol>
                </div>
                """)
            
            with gr.Column(scale=1):
                # Output section
                gr.HTML("<h3>🎵 Audio Output</h3>")
                audio_output = gr.Audio(
                    label="Generated Audio",
                    type="filepath"
                )
                
                # Audio info
                info_output = gr.Markdown(
                    label="Audio Information",
                    value="Chưa có audio được tạo. Hãy nhập text và nhấn Generate Audio."
                )
                
                # Download section
                gr.HTML("<h3>💾 Download Audio</h3>")
                download_btn = gr.File(
                    label="Download Audio File",
                    file_count="single"
                )
        
        # Footer
        gr.HTML("""
        <div style="text-align: center; margin-top: 30px; padding: 20px; background: #f8f9fa; border-radius: 10px;">
            <p><strong>AI Application Engineer Course - Assignment 07</strong></p>
            <p>Author: ThangND8 | Model: facebook/mms-tts-vie & facebook/mms-tts-eng</p>
            <p>Powered by Hugging Face Transformers & Gradio</p>
        </div>
        """)
        
        # Event handlers
        def on_vietnamese_sample():
            return "Xin chào bạn, chúc bạn một ngày làm việc hiệu quả và vui vẻ. Đây là bài tập TTS của khoá AI Application Engineer."
        
        def on_english_sample():
            return "Hello, I wish you a productive and happy working day. This is the TTS assignment for the AI Application Engineer course. Thank you."
        
        def on_generate(text, language):
            if not text.strip():
                return None, "❌ Vui lòng nhập text để chuyển đổi thành âm thanh"
            return generate_tts(text, language)
        
        def on_download(audio_path):
            if audio_path:
                return audio_path
            return None
        
        # Connect events
        vietnamese_sample.click(
            fn=on_vietnamese_sample,
            outputs=text_input
        )
        
        english_sample.click(
            fn=on_english_sample,
            outputs=text_input
        )
        
        generate_btn.click(
            fn=on_generate,
            inputs=[text_input, language_radio],
            outputs=[audio_output, info_output]
        )
        
        # Auto-download when audio is generated
        audio_output.change(
            fn=on_download,
            inputs=audio_output,
            outputs=download_btn
        )
    
    return demo

# =============================================================================
# MAIN EXECUTION
# =============================================================================
if __name__ == "__main__":
    # Create and launch the interface
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
