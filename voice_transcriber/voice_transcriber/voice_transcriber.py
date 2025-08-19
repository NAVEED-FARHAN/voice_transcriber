import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import speech_recognition as sr
import threading
import json
import os
from datetime import datetime
import pyaudio
import wave

class VoiceTranscriberApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-Language Voice-to-Text Transcriber")
        self.root.geometry("800x600")
        
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # State variables
        self.is_listening = False
        self.transcriptions = []
        
        # Supported languages
        self.languages = {
            'English (US)': 'en-US',
            'English (UK)': 'en-GB',
            'Spanish': 'es-ES',
            'French': 'fr-FR',
            'German': 'de-DE',
            'Italian': 'it-IT',
            'Portuguese': 'pt-PT',
            'Russian': 'ru-RU',
            'Japanese': 'ja-JP',
            'Chinese (Mandarin)': 'zh-CN',
            'Korean': 'ko-KR',
            'Arabic': 'ar-SA',
            'Hindi': 'hi-IN',
            'Dutch': 'nl-NL',
            'Swedish': 'sv-SE',
            'Norwegian': 'no-NO',
            'Danish': 'da-DK',
            'Finnish': 'fi-FI',
            'Polish': 'pl-PL',
            'Czech': 'cs-CZ',
            'Hungarian': 'hu-HU',
            'Romanian': 'ro-RO',
            'Bulgarian': 'bg-BG',
            'Croatian': 'hr-HR',
            'Slovak': 'sk-SK',
            'Slovenian': 'sl-SI',
            'Estonian': 'et-EE',
            'Latvian': 'lv-LV',
            'Lithuanian': 'lt-LT',
            'Greek': 'el-GR',
            'Turkish': 'tr-TR',
            'Hebrew': 'he-IL',
            'Thai': 'th-TH',
            'Vietnamese': 'vi-VN',
            'Indonesian': 'id-ID',
            'Malay': 'ms-MY',
            'Filipino': 'fil-PH',
            'Ukrainian': 'uk-UA',
            'Bengali': 'bn-BD',
            'Tamil': 'ta-IN',
            'Telugu': 'te-IN',
            'Gujarati': 'gu-IN',
            'Marathi': 'mr-IN',
            'Kannada': 'kn-IN',
            'Malayalam': 'ml-IN',
            'Punjabi': 'pa-IN',
            'Urdu': 'ur-PK'
        }
        
        self.setup_ui()
        self.adjust_microphone()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Multi-Language Voice-to-Text Transcriber", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Language selection
        ttk.Label(main_frame, text="Select Language:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.language_var = tk.StringVar(value='English (US)')
        language_combo = ttk.Combobox(main_frame, textvariable=self.language_var, 
                                     values=list(self.languages.keys()), state='readonly', width=20)
        language_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="Start Listening", 
                                      command=self.start_listening, style='Success.TButton')
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Stop Listening", 
                                     command=self.stop_listening, state='disabled')
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(button_frame, text="Clear Text", 
                                      command=self.clear_text)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        self.save_button = ttk.Button(button_frame, text="Save Transcription", 
                                     command=self.save_transcription)
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        self.load_button = ttk.Button(button_frame, text="Load Transcription", 
                                     command=self.load_transcription)
        self.load_button.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to transcribe", 
                                     foreground='green')
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)
        
        # Text display area
        text_frame = ttk.LabelFrame(main_frame, text="Transcribed Text", padding="5")
        text_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.text_display = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, 
                                                     width=70, height=20, font=('Arial', 11))
        self.text_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="5")
        stats_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.stats_label = ttk.Label(stats_frame, text="Words: 0 | Characters: 0 | Sessions: 0")
        self.stats_label.pack()
        
    def adjust_microphone(self):
        """Adjust microphone settings for better recognition"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            self.update_status("Microphone calibrated successfully", 'green')
        except Exception as e:
            self.update_status(f"Microphone setup error: {str(e)}", 'red')
            
    def update_status(self, message, color='black'):
        """Update status label"""
        self.status_label.config(text=message, foreground=color)
        
    def start_listening(self):
        """Start continuous listening"""
        if not self.is_listening:
            self.is_listening = True
            self.start_button.config(state='disabled')
            self.stop_button.config(state='normal')
            self.update_status("Listening... Speak now!", 'blue')
            
            # Start listening in a separate thread
            self.listen_thread = threading.Thread(target=self.listen_continuously)
            self.listen_thread.daemon = True
            self.listen_thread.start()
            
    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        self.update_status("Stopped listening", 'orange')
        
    def listen_continuously(self):
        """Continuously listen for speech"""
        while self.is_listening:
            try:
                with self.microphone as source:
                    # Listen for audio with timeout
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    
                # Process audio in background
                threading.Thread(target=self.process_audio, args=(audio,)).start()
                
            except sr.WaitTimeoutError:
                # Timeout is normal, continue listening
                continue
            except Exception as e:
                self.root.after(0, lambda: self.update_status(f"Listening error: {str(e)}", 'red'))
                break
                
    def process_audio(self, audio):
        """Process audio and convert to text"""
        try:
            # Get selected language code
            language_code = self.languages[self.language_var.get()]
            
            # Recognize speech
            text = self.recognizer.recognize_google(audio, language=language_code)
            
            # Add timestamp
            timestamp = datetime.now().strftime("%H:%M:%S")
            formatted_text = f"[{timestamp}] {text}\n"
            
            # Update UI in main thread
            self.root.after(0, lambda: self.add_transcription(formatted_text))
            
        except sr.UnknownValueError:
            # Could not understand audio - this is normal, don't show error
            pass
        except sr.RequestError as e:
            self.root.after(0, lambda: self.update_status(f"Recognition error: {str(e)}", 'red'))
        except Exception as e:
            self.root.after(0, lambda: self.update_status(f"Processing error: {str(e)}", 'red'))
            
    def add_transcription(self, text):
        """Add transcribed text to display"""
        self.text_display.insert(tk.END, text)
        self.text_display.see(tk.END)
        self.transcriptions.append(text)
        self.update_statistics()
        
    def clear_text(self):
        """Clear all transcribed text"""
        self.text_display.delete(1.0, tk.END)
        self.transcriptions.clear()
        self.update_statistics()
        self.update_status("Text cleared", 'orange')
        
    def update_statistics(self):
        """Update statistics display"""
        all_text = self.text_display.get(1.0, tk.END)
        words = len(all_text.split())
        chars = len(all_text)
        sessions = len(self.transcriptions)
        
        self.stats_label.config(text=f"Words: {words} | Characters: {chars} | Sessions: {sessions}")
        
    def save_transcription(self):
        """Save transcription to file"""
        if not self.transcriptions:
            messagebox.showwarning("No Data", "No transcription to save!")
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    # Save as JSON with metadata
                    data = {
                        'transcriptions': self.transcriptions,
                        'language': self.language_var.get(),
                        'timestamp': datetime.now().isoformat(),
                        'statistics': {
                            'total_sessions': len(self.transcriptions),
                            'total_words': len(self.text_display.get(1.0, tk.END).split()),
                            'total_characters': len(self.text_display.get(1.0, tk.END))
                        }
                    }
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                else:
                    # Save as plain text
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(self.text_display.get(1.0, tk.END))
                        
                self.update_status(f"Saved to {filename}", 'green')
                messagebox.showinfo("Success", f"Transcription saved to {filename}")
                
            except Exception as e:
                self.update_status(f"Save error: {str(e)}", 'red')
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
                
    def load_transcription(self):
        """Load transcription from file"""
        filename = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    # Load JSON file
                    with open(filename, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Restore transcriptions
                    self.transcriptions = data.get('transcriptions', [])
                    self.text_display.delete(1.0, tk.END)
                    for transcription in self.transcriptions:
                        self.text_display.insert(tk.END, transcription)
                    
                    # Restore language if available
                    if 'language' in data and data['language'] in self.languages:
                        self.language_var.set(data['language'])
                        
                else:
                    # Load plain text file
                    with open(filename, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    self.text_display.delete(1.0, tk.END)
                    self.text_display.insert(1.0, content)
                    self.transcriptions = content.split('\n')
                    
                self.update_statistics()
                self.update_status(f"Loaded from {filename}", 'green')
                messagebox.showinfo("Success", f"Transcription loaded from {filename}")
                
            except Exception as e:
                self.update_status(f"Load error: {str(e)}", 'red')
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")

def main():
    root = tk.Tk()
    app = VoiceTranscriberApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()