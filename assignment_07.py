# =============================================================================
# ASSIGNMENT 07: Text-to-Speech (TTS) Model Inference
# AI Application Engineer Course
# Author: ThangND8
# Date: 2024
# =============================================================================

# =============================================================================
# STEP 1: INSTALLATION REQUIREMENTS
# =============================================================================
"""
Trước khi chạy script, cài đặt các package cần thiết:
pip install transformers torch soundfile numpy matplotlib IPython
"""

# =============================================================================
# STEP 2: IMPORT NECESSARY LIBRARIES
# =============================================================================
from transformers import VitsModel, AutoTokenizer
import torch
import soundfile as sf
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import Audio, display
import os
import time

# =============================================================================
# STEP 3: MODEL CONFIGURATION AND SELECTION
# =============================================================================
class TTSModelManager:
    """
    Quản lý các TTS model với khả năng chuyển đổi giữa Tiếng Việt và Tiếng Anh
    """
    
    def __init__(self):
        # Định nghĩa các model có sẵn
        self.models = {
            'vietnamese': {
                'name': 'facebook/mms-tts-vie',
                'language': 'Tiếng Việt',
                'sample_text': 'Xin chào bạn, chúc bạn một ngày làm việc hiệu quả và vui vẻ'
            },
            'english': {
                'name': 'facebook/mms-tts-eng', 
                'language': 'English',
                'sample_text': 'Hello, I wish you a productive and happy working day. Thanks'
            }
        }
        
        self.current_model = None
        self.current_tokenizer = None
        self.current_config = None
    
    def load_model(self, language='vietnamese'):
        """
        Load model và tokenizer cho ngôn ngữ được chọn
        
        Args:
            language (str): 'vietnamese' hoặc 'english'
        """
        if language not in self.models:
            raise ValueError(f"Language '{language}' not supported. Use 'vietnamese' or 'english'")
        
        model_info = self.models[language]
        print(f"\n{'='*60}")
        print(f"LOADING MODEL: {model_info['name']}")
        print(f"LANGUAGE: {model_info['language']}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # Load model và tokenizer từ Hugging Face
        print("1. Loading VitsModel...")
        self.current_model = VitsModel.from_pretrained(model_info['name'])
        
        print("2. Loading AutoTokenizer...")
        self.current_tokenizer = AutoTokenizer.from_pretrained(model_info['name'])
        
        # Lấy thông tin cấu hình model
        self.current_config = self.current_model.config
        
        load_time = time.time() - start_time
        print(f"✅ Model loaded successfully in {load_time:.2f} seconds")
        
        # Hiển thị thông tin model
        self._display_model_info()
        
        return model_info['sample_text']
    
    def _display_model_info(self):
        """Hiển thị thông tin chi tiết về model đã load"""
        print(f"\n📊 MODEL INFORMATION:")
        print(f"   - Model Type: {type(self.current_model).__name__}")
        print(f"   - Sampling Rate: {self.current_config.sampling_rate} Hz")
        print(f"   - Vocab Size: {self.current_config.vocab_size}")
        print(f"   - Hidden Size: {self.current_config.hidden_size}")
        print(f"   - Number of Layers: {self.current_config.num_hidden_layers}")

# =============================================================================
# STEP 4: TEXT PROCESSING AND TOKENIZATION
# =============================================================================
class TextProcessor:
    """
    Xử lý text input và thực hiện tokenization
    """
    
    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
    
    def process_text(self, input_text):
        """
        Xử lý text input và thực hiện tokenization
        
        Args:
            input_text (str): Text cần chuyển đổi thành âm thanh
            
        Returns:
            dict: Tokenized inputs cho model
        """
        print(f"\n📝 TEXT PROCESSING:")
        print(f"   Input text: '{input_text}'")
        print(f"   Text length: {len(input_text)} characters")
        
        # Tokenize text sử dụng AutoTokenizer
        print("   Tokenizing text...")
        inputs = self.tokenizer(input_text, return_tensors="pt")
        
        # Hiển thị thông tin tokenization
        print(f"   ✅ Tokenization completed")
        print(f"   Input shape: {inputs['input_ids'].shape}")
        print(f"   Number of tokens: {inputs['input_ids'].shape[1]}")
        
        return inputs

# =============================================================================
# STEP 5: AUDIO GENERATION AND INFERENCE
# =============================================================================
class AudioGenerator:
    """
    Thực hiện inference để tạo âm thanh từ text đã tokenize
    """
    
    def __init__(self, model):
        self.model = model
    
    def generate_audio(self, inputs):
        """
        Thực hiện inference để tạo waveform
        
        Args:
            inputs (dict): Tokenized inputs từ TextProcessor
            
        Returns:
            numpy.ndarray: Audio waveform data
        """
        print(f"\n🎵 AUDIO GENERATION:")
        print("   Running model inference...")
        
        start_time = time.time()
        
        # Thực hiện inference với torch.no_grad() để tiết kiệm memory
        with torch.no_grad():
            # Chạy model(**inputs) để lấy waveform output
            output = self.model(**inputs).waveform
        
        generation_time = time.time() - start_time
        print(f"   ✅ Audio generation completed in {generation_time:.2f} seconds")
        
        # Xử lý output tensor
        audio_data = self._process_output_tensor(output)
        
        return audio_data
    
    def _process_output_tensor(self, output):
        """
        Xử lý output tensor từ model để tạo audio data phù hợp
        
        Args:
            output (torch.Tensor): Raw output từ model
            
        Returns:
            numpy.ndarray: Processed audio data
        """
        print("   Processing output tensor...")
        
        if not isinstance(output, torch.Tensor):
            raise TypeError(f"Expected torch.Tensor, got {type(output)}")
        
        # Loại bỏ batch dimension nếu có và chuyển về CPU
        audio_data = output.squeeze().cpu().numpy()
        
        # Đảm bảo data type phù hợp
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # Normalize audio nếu cần (đảm bảo values trong khoảng -1 đến 1)
        max_val = np.max(np.abs(audio_data))
        if max_val > 1.0:
            audio_data = audio_data / max_val
            print(f"   Audio normalized (max value was {max_val:.4f})")
        
        # Hiển thị thông tin audio
        print(f"   ✅ Audio processing completed")
        print(f"   Audio shape: {audio_data.shape}")
        print(f"   Audio dtype: {audio_data.dtype}")
        print(f"   Audio range: [{np.min(audio_data):.4f}, {np.max(audio_data):.4f}]")
        print(f"   Duration: {len(audio_data) / self.model.config.sampling_rate:.2f} seconds")
        
        return audio_data

# =============================================================================
# STEP 6: AUDIO SAVING AND VISUALIZATION
# =============================================================================
class AudioSaver:
    """
    Lưu file âm thanh và tạo visualization
    """
    
    def __init__(self, sampling_rate):
        self.sampling_rate = sampling_rate
    
    def save_audio(self, audio_data, output_path, language):
        """
        Lưu audio data thành file WAV
        
        Args:
            audio_data (numpy.ndarray): Audio data
            output_path (str): Đường dẫn file output
            language (str): Ngôn ngữ của audio
        """
        print(f"\n💾 AUDIO SAVING:")
        print(f"   Saving audio for {language}...")
        
        # Tạo thư mục output nếu chưa có
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        try:
            # Lưu file WAV với format và subtype cụ thể
            sf.write(output_path, audio_data, self.sampling_rate, 
                    format='WAV', subtype='PCM_16')
            print(f"   ✅ Audio saved successfully to: {output_path}")
            
        except Exception as e:
            print(f"   ❌ Error saving audio: {e}")
            # Thử phương pháp thay thế
            try:
                sf.write(output_path, audio_data, self.sampling_rate, format='WAV')
                print(f"   ✅ Audio saved with alternative method")
            except Exception as e2:
                print(f"   ❌ Failed to save audio: {e2}")
                # Lưu dưới dạng numpy file làm backup
                backup_path = output_path.replace('.wav', '_backup.npy')
                np.save(backup_path, audio_data)
                print(f"   💾 Audio saved as backup numpy file: {backup_path}")
    
    def create_visualization(self, audio_data, output_path, language):
        """
        Tạo visualization cho audio waveform
        
        Args:
            audio_data (numpy.ndarray): Audio data
            output_path (str): Đường dẫn file output
            language (str): Ngôn ngữ của audio
        """
        print(f"\n📊 CREATING AUDIO VISUALIZATION:")
        
        # Tạo figure với 2 subplot
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Plot 1: Full waveform
        time_axis = np.linspace(0, len(audio_data) / self.sampling_rate, len(audio_data))
        ax1.plot(time_axis, audio_data, color='blue', alpha=0.7)
        ax1.set_title(f'Audio Waveform - {language}', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Time (seconds)')
        ax1.set_ylabel('Amplitude')
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Zoomed section (first 2 seconds)
        zoom_samples = min(2 * self.sampling_rate, len(audio_data))
        ax2.plot(time_axis[:zoom_samples], audio_data[:zoom_samples], 
                color='red', alpha=0.8, linewidth=0.8)
        ax2.set_title(f'Zoomed View (First 2 seconds) - {language}', fontsize=12)
        ax2.set_xlabel('Time (seconds)')
        ax2.set_ylabel('Amplitude')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Lưu plot
        plot_path = output_path.replace('.wav', '_waveform.png')
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"   ✅ Waveform visualization saved to: {plot_path}")
        
        plt.show()

# =============================================================================
# STEP 7: MAIN EXECUTION FUNCTION
# =============================================================================
def main():
    """
    Hàm chính thực hiện toàn bộ quy trình TTS
    """
    print("🚀 STARTING TEXT-TO-SPEECH INFERENCE")
    print("=" * 60)
    
    # Khởi tạo TTS Model Manager
    tts_manager = TTSModelManager()
    
    # Danh sách ngôn ngữ để test
    languages = ['vietnamese', 'english']
    
    for language in languages:
        try:
            print(f"\n{'='*60}")
            print(f"PROCESSING LANGUAGE: {language.upper()}")
            print(f"{'='*60}")
            
            # 1. Load model cho ngôn ngữ hiện tại
            sample_text = tts_manager.load_model(language)
            
            # 2. Khởi tạo các component
            text_processor = TextProcessor(tts_manager.current_tokenizer)
            audio_generator = AudioGenerator(tts_manager.current_model)
            audio_saver = AudioSaver(tts_manager.current_config.sampling_rate)
            
            # 3. Xử lý text và tokenization
            inputs = text_processor.process_text(sample_text)
            
            # 4. Tạo âm thanh
            audio_data = audio_generator.generate_audio(inputs)
            
            # 5. Lưu file âm thanh
            output_filename = f"output_{language}.wav"
            output_path = f"ThangND8_Assignment_07/{output_filename}"
            audio_saver.save_audio(audio_data, output_path, 
                                 tts_manager.models[language]['language'])
            
            # 6. Tạo visualization
            audio_saver.create_visualization(audio_data, output_path,
                                          tts_manager.models[language]['language'])
            
            print(f"\n✅ SUCCESSFULLY COMPLETED {language.upper()} TTS")
            
        except Exception as e:
            print(f"\n❌ ERROR processing {language}: {e}")
            continue

# =============================================================================
# STEP 8: SCRIPT EXECUTION
# =============================================================================
if __name__ == "__main__":
    # Chạy main function
    main()