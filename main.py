import tkinter as tk 
from tkinter import ttk, messagebox, filedialog, scrolledtext 
from PIL import Image, ImageTk 
import os 
import sqlite3 
import threading 
import webbrowser 
from cryptography.fernet import Fernet, InvalidToken 
import smtplib 
from email.mime.multipart import MIMEMultipart 
from email.mime.image import MIMEImage 
from email.mime.text import MIMEText 
from email.mime.application import MIMEApplication 
from email.mime.base import MIMEBase
from email import encoders
import re 
import io 
import base64 
import glob
import time

class AdvancedSteganographyApp: 
    def __init__(self, root): 
        self.root = root 
        self.root.title("Advanced Image Steganography") 
        self.root.geometry("1000x750") 
        self.root.configure(bg='#2c3e50') 
        
        # Initialize storage counters
        self.max_storage = 10  # Maximum 10 images of each type
        self.update_storage_counters()
        
        # Set style 
        self.setup_styles() 
        
        # Initialize database 
        self.init_database() 
        
        # Create main notebook (tabs) 
        self.notebook = ttk.Notebook(root) 
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Create tabs 
        self.hide_text_tab = ttk.Frame(self.notebook) 
        self.hide_file_tab = ttk.Frame(self.notebook) 
        self.extract_tab = ttk.Frame(self.notebook) 
        self.users_tab = ttk.Frame(self.notebook) 
        self.project_info_tab = ttk.Frame(self.notebook) 
        
        self.notebook.add(self.hide_text_tab, text="Hide Text") 
        self.notebook.add(self.hide_file_tab, text="Hide File") 
        self.notebook.add(self.extract_tab, text="Extract Data") 
        self.notebook.add(self.users_tab, text="Users Database") 
        self.notebook.add(self.project_info_tab, text="Project Info") 
        
        # Setup each tab 
        self.setup_hide_text_tab() 
        self.setup_hide_file_tab() 
        self.setup_extract_tab() 
        self.setup_users_tab() 
        self.setup_project_info_tab() 
        
        # Initialize variables 
        self.image_path = None 
        self.original_image = None 
        self.preview_image = None 
        self.encoded_image_path = None 

    def setup_styles(self): 
        """Configure custom styles for the application""" 
        style = ttk.Style() 
        style.theme_use('clam') 
        
        # Configure colors 
        style.configure('TFrame', background='#ecf0f1') 
        style.configure('TLabel', background='#ecf0f1', foreground='#2c3e50') 
        style.configure('TLabelframe', background='#ecf0f1', foreground='#2c3e50') 
        style.configure('TLabelframe.Label', background='#ecf0f1', foreground='#2c3e50') 
        
        # Configure buttons 
        style.configure('Primary.TButton', background='#3498db', foreground='white') 
        style.map('Primary.TButton', 
                  background=[('active', '#2980b9'), ('pressed', '#21618c')]) 
        
        style.configure('Success.TButton', background='#27ae60', foreground='white') 
        style.map('Success.TButton', 
                  background=[('active', '#219653'), ('pressed', '#1e8449')]) 
        
        style.configure('Danger.TButton', background='#e74c3c', foreground='white') 
        style.map('Danger.TButton', 
                  background=[('active', '#c0392b'), ('pressed', '#a93226')]) 

    def update_storage_counters(self):
        """Update the counters based on existing files"""
        # Count existing text images
        text_images = glob.glob("encoded_text_image_*.png")
        file_images = glob.glob("encoded_file_image_*.png")
        
        if text_images:
            numbers = [int(f.split('_')[3].split('.')[0]) for f in text_images if f.split('_')[3].split('.')[0].isdigit()]
            self.text_image_counter = max(numbers) + 1 if numbers else 1
        else:
            self.text_image_counter = 1
            
        if file_images:
            numbers = [int(f.split('_')[3].split('.')[0]) for f in file_images if f.split('_')[3].split('.')[0].isdigit()]
            self.file_image_counter = max(numbers) + 1 if numbers else 1
        else:
            self.file_image_counter = 1

    def get_next_filename(self, data_type):
        """Get the next available filename for encoded images"""
        if data_type == "text":
            # Check if we've reached the maximum
            existing_text_images = glob.glob("encoded_text_image_*.png")
            if len(existing_text_images) >= self.max_storage:
                return None, "Maximum storage reached (10 text images). Please delete some old images."
            
            filename = f"encoded_text_image_{self.text_image_counter}.png"
            self.text_image_counter += 1
            # Reset counter if it goes beyond max
            if self.text_image_counter > self.max_storage:
                self.text_image_counter = 1
            return filename, None
            
        else:  # file
            existing_file_images = glob.glob("encoded_file_image_*.png")
            if len(existing_file_images) >= self.max_storage:
                return None, "Maximum storage reached (10 file images). Please delete some old images."
            
            filename = f"encoded_file_image_{self.file_image_counter}.png"
            self.file_image_counter += 1
            # Reset counter if it goes beyond max
            if self.file_image_counter > self.max_storage:
                self.file_image_counter = 1
            return filename, None

    def init_database(self): 
        """Initialize SQLite database for users""" 
        try:
            # Use absolute path to avoid permission issues
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'steganography_users.db')
            self.conn = sqlite3.connect(db_path, check_same_thread=False)
            self.cursor = self.conn.cursor() 
            
            # Create users table if it doesn't exist 
            self.cursor.execute(''' 
                CREATE TABLE IF NOT EXISTS users ( 
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    name TEXT NOT NULL, 
                    email TEXT UNIQUE NOT NULL, 
                    registration_date TEXT DEFAULT CURRENT_TIMESTAMP 
                ) 
            ''') 
            self.conn.commit() 
            print("Database initialized successfully")
        except Exception as e:
            print(f"Database initialization error: {e}")
            messagebox.showerror("Database Error", f"Could not initialize database: {e}")

    def setup_hide_text_tab(self): 
        """Setup the Hide Text tab""" 
        # Main frame 
        main_frame = ttk.Frame(self.hide_text_tab) 
        main_frame.pack(fill='both', expand=True, padx=20, pady=20) 
        
        # Left frame for inputs 
        left_frame = ttk.Frame(main_frame) 
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10)) 
        
        # Header 
        header_frame = ttk.Frame(left_frame) 
        header_frame.pack(fill='x', pady=(0, 20)) 
        
        ttk.Label(header_frame, text="Hide Text in Image", 
                  font=('Arial', 16, 'bold')).pack(side='left') 
        
        # Storage info
        self.text_storage_label = ttk.Label(header_frame, text="", foreground='#7f8c8d')
        self.text_storage_label.pack(side='right')
        self.update_storage_display()
        
        # Image selection 
        image_frame = ttk.LabelFrame(left_frame, text="Select Carrier Image") 
        image_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(image_frame, text="Image Path:").grid(row=0, column=0, sticky='w', padx=5, pady=8) 
        self.text_image_path_entry = ttk.Entry(image_frame, width=40, font=('Arial', 10)) 
        self.text_image_path_entry.grid(row=0, column=1, padx=5, pady=8, sticky='we') 
        
        browse_btn = ttk.Button(image_frame, text="Browse Image", 
                                command=lambda: self.browse_image(self.text_image_path_entry, self.text_image_preview_label)) 
        browse_btn.grid(row=0, column=2, padx=5, pady=8) 
        
        # Message input 
        message_frame = ttk.LabelFrame(left_frame, text="Text to Hide") 
        message_frame.pack(fill='both', expand=True, pady=(0, 15)) 
        
        self.message_text = scrolledtext.ScrolledText(message_frame, height=10, width=50, font=('Arial', 10)) 
        self.message_text.pack(fill='both', expand=True, padx=5, pady=5) 
        
        # Character counter 
        self.char_count_label = ttk.Label(message_frame, text="Characters: 0", foreground='#7f8c8d') 
        self.char_count_label.pack(anchor='e', padx=5, pady=2) 
        self.message_text.bind('<KeyRelease>', self.update_char_count) 
        
        # Email settings 
        email_frame = ttk.LabelFrame(left_frame, text="Email Settings") 
        email_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(email_frame, text="Sender Email:").grid(row=0, column=0, sticky='w', padx=5, pady=5) 
        self.text_sender_email_entry = ttk.Entry(email_frame, width=30, font=('Arial', 10)) 
        self.text_sender_email_entry.grid(row=0, column=1, padx=5, pady=5, sticky='we') 
      
        
        ttk.Label(email_frame, text="SMTP Password:").grid(row=1, column=0, sticky='w', padx=5, pady=5) 
        self.text_smtp_password_entry = ttk.Entry(email_frame, show="*", width=30, font=('Arial', 10)) 
        self.text_smtp_password_entry.grid(row=1, column=1, padx=5, pady=5, sticky='we') 
        # Note: You need to generate an App Password from Google Account settings
        
        ttk.Label(email_frame, text="Receiver Email:").grid(row=2, column=0, sticky='w', padx=5, pady=5) 
        self.text_receiver_email_entry = ttk.Entry(email_frame, width=30, font=('Arial', 10)) 
        self.text_receiver_email_entry.grid(row=2, column=1, padx=5, pady=5, sticky='we') 
        
        # Hide text button 
        hide_btn = ttk.Button(left_frame, text="Hide Text in Image", 
                              command=self.hide_text, style='Primary.TButton') 
        hide_btn.pack(pady=10, ipadx=10, ipady=5) 
        
        # Right frame for image preview 
        right_frame = ttk.LabelFrame(main_frame, text="Image Preview") 
        right_frame.pack(side='right', fill='both', expand=True) 
        
        self.text_image_preview_label = ttk.Label(right_frame, text="No image selected\n\nSelect an image to preview", 
                                                  background='white', justify='center') 
        self.text_image_preview_label.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Image info 
        self.text_image_info_label = ttk.Label(right_frame, text="", foreground='#7f8c8d') 
        self.text_image_info_label.pack(pady=5) 

    def setup_hide_file_tab(self): 
        """Setup the Hide File tab""" 
        # Main frame 
        main_frame = ttk.Frame(self.hide_file_tab) 
        main_frame.pack(fill='both', expand=True, padx=20, pady=20) 
        
        # Left frame for inputs 
        left_frame = ttk.Frame(main_frame) 
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10)) 
        
        # Header 
        header_frame = ttk.Frame(left_frame) 
        header_frame.pack(fill='x', pady=(0, 20)) 
        
        ttk.Label(header_frame, text="Hide File in Image", 
                  font=('Arial', 16, 'bold')).pack(side='left') 
        
        # Storage info
        self.file_storage_label = ttk.Label(header_frame, text="", foreground='#7f8c8d')
        self.file_storage_label.pack(side='right')
        self.update_storage_display()
        
        # Image selection 
        image_frame = ttk.LabelFrame(left_frame, text="Select Carrier Image") 
        image_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(image_frame, text="Image Path:").grid(row=0, column=0, sticky='w', padx=5, pady=8) 
        self.file_image_path_entry = ttk.Entry(image_frame, width=40, font=('Arial', 10)) 
        self.file_image_path_entry.grid(row=0, column=1, padx=5, pady=8, sticky='we') 
        
        browse_btn = ttk.Button(image_frame, text="Browse Image", 
                                command=lambda: self.browse_image(self.file_image_path_entry, self.file_image_preview_label)) 
        browse_btn.grid(row=0, column=2, padx=5, pady=8) 
        
        # File to hide 
        file_hide_frame = ttk.LabelFrame(left_frame, text="File to Hide") 
        file_hide_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(file_hide_frame, text="File Path:").grid(row=0, column=0, sticky='w', padx=5, pady=8) 
        self.file_path_entry = ttk.Entry(file_hide_frame, width=30, font=('Arial', 10)) 
        self.file_path_entry.grid(row=0, column=1, padx=5, pady=8, sticky='we') 
        
        ttk.Button(file_hide_frame, text="Browse File", command=self.browse_file).grid(row=0, column=2, padx=5, pady=8) 
        
        # File info 
        self.file_info_label = ttk.Label(file_hide_frame, text="No file selected", foreground='#7f8c8d') 
        self.file_info_label.grid(row=1, column=0, columnspan=3, sticky='w', padx=5, pady=2) 
        
        # Email settings 
        email_frame = ttk.LabelFrame(left_frame, text="Email Settings") 
        email_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(email_frame, text="Sender Email:").grid(row=0, column=0, sticky='w', padx=5, pady=5) 
        self.file_sender_email_entry = ttk.Entry(email_frame, width=30, font=('Arial', 10)) 
        self.file_sender_email_entry.grid(row=0, column=1, padx=5, pady=5, sticky='we') 
       
       
        ttk.Label(email_frame, text="SMTP Password:").grid(row=1, column=0, sticky='w', padx=5, pady=5) 
        self.file_smtp_password_entry = ttk.Entry(email_frame, show="*", width=30, font=('Arial', 10)) 
        self.file_smtp_password_entry.grid(row=1, column=1, padx=5, pady=5, sticky='we') 
        
        ttk.Label(email_frame, text="Receiver Email:").grid(row=2, column=0, sticky='w', padx=5, pady=5) 
        self.file_receiver_email_entry = ttk.Entry(email_frame, width=30, font=('Arial', 10)) 
        self.file_receiver_email_entry.grid(row=2, column=1, padx=5, pady=5, sticky='we') 
        
        # Hide file button 
        hide_btn = ttk.Button(left_frame, text="Hide File in Image", 
                              command=self.hide_file, style='Primary.TButton') 
        hide_btn.pack(pady=10, ipadx=10, ipady=5) 
        
        # Right frame for image preview 
        right_frame = ttk.LabelFrame(main_frame, text="Image Preview") 
        right_frame.pack(side='right', fill='both', expand=True) 
        
        self.file_image_preview_label = ttk.Label(right_frame, text="No image selected\n\nSelect an image to preview", 
                                                  background='white', justify='center') 
        self.file_image_preview_label.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Image info 
        self.file_image_info_label = ttk.Label(right_frame, text="", foreground='#7f8c8d') 
        self.file_image_info_label.pack(pady=5) 

    def update_storage_display(self):
        """Update storage information display in both tabs"""
        text_images = glob.glob("encoded_text_image_*.png")
        file_images = glob.glob("encoded_file_image_*.png")
        
        text_count = len(text_images)
        file_count = len(file_images)
        
        # Update labels if they exist
        if hasattr(self, 'text_storage_label'):
            self.text_storage_label.config(text=f"Text Images: {text_count}/10")
        if hasattr(self, 'file_storage_label'):
            self.file_storage_label.config(text=f"File Images: {file_count}/10")

    def hide_data_in_image(self, image_path, data, data_type="text"): 
        """Hide data in image using LSB steganography"""
        try: 
            # Get next available filename
            output_path, error_msg = self.get_next_filename(data_type)
            if error_msg:
                return False, error_msg
            
            # Open the image 
            image = Image.open(image_path) 
            image = image.convert("RGB") 
            pixels = list(image.getdata()) 
            width, height = image.size 
            
            # Ensure data is bytes
            if isinstance(data, str):
                data_bytes = data.encode('utf-8')
            elif isinstance(data, (bytes, bytearray)):
                data_bytes = bytes(data)
            else:
                # try to coerce
                data_bytes = str(data).encode('utf-8')
            
            # Prefix 4-byte length (big-endian) so extraction knows exactly how many bytes to read
            length_prefix = len(data_bytes).to_bytes(4, byteorder='big')
            final_bytes = length_prefix + data_bytes
            
            # Convert final bytes to binary string
            binary_data = ''.join(format(byte, '08b') for byte in final_bytes)
            
            # Check capacity 
            max_bits = width * height * 3 
            if len(binary_data) > max_bits: 
                return False, "Data too large for the selected image" 
            
            # Embed data 
            index = 0 
            new_pixels = [] 
            for pixel in pixels: 
                if index < len(binary_data): 
                    r, g, b = pixel 
                    
                    # Modify LSB of each color component 
                    r_binary = format(r, '08b')[:-1] + binary_data[index] 
                    index += 1 
                    
                    g_binary = format(g, '08b')[:-1] + (binary_data[index] if index < len(binary_data) else '0') 
                    index += 1 
                    
                    b_binary = format(b, '08b')[:-1] + (binary_data[index] if index < len(binary_data) else '0') 
                    index += 1 
                    
                    new_pixel = (int(r_binary, 2), int(g_binary, 2), int(b_binary, 2)) 
                    new_pixels.append(new_pixel) 
                else: 
                    new_pixels.append(pixel) 
            
            # Create new image 
            encoded_image = Image.new("RGB", (width, height)) 
            encoded_image.putdata(new_pixels) 
            
            # Save encoded image 
            encoded_image.save(output_path) 
            
            # Update storage display
            self.update_storage_display()
            
            return True, output_path 
            
        except Exception as e: 
            print(f"Error hiding data: {e}") 
            return False, f"Error hiding data: {str(e)}"

    def hide_text(self): 
        """Hide text in the image""" 
        image_path = self.text_image_path_entry.get().strip() 
        message = self.message_text.get("1.0", tk.END).strip() 
        
        if not image_path: 
            messagebox.showerror("Error", "Please select an image first") 
            return 
        
        if not message: 
            messagebox.showerror("Error", "Please enter a message to hide") 
            return 
        
        # Generate encryption key 
        key = Fernet.generate_key() 
        f = Fernet(key) 
        
        # Encrypt the message 
        encrypted_message = f.encrypt(message.encode()) 
        
        # Hide the encrypted message in the image 
        success, result = self.hide_data_in_image(image_path, encrypted_message, "text") 
        
        if success: 
            # Show custom key dialog instead of messagebox
            key_str = key.decode() 
            self.show_key_dialog(key_str, "text", image_path=result) 
            
            # Update preview with encoded image 
            self.show_image_preview(result, self.text_image_preview_label) 
            self.update_image_info(result, self.text_image_preview_label) 
            
            # Send email if receiver email is provided 
            receiver_email = self.text_receiver_email_entry.get().strip() 
            if receiver_email: 
                if self.validate_email(receiver_email): 
                    # Create loading window in main thread BEFORE starting the background thread
                    loading_window = tk.Toplevel(self.root)
                    loading_window.title("Sending Email")
                    loading_window.geometry("300x100")
                    loading_window.transient(self.root)
                    loading_window.grab_set()
                    loading_window.configure(bg='#2c3e50')
                    ttk.Label(loading_window, text="Sending email with key and image...", background='#2c3e50', foreground='white').pack(pady=20)
                    loading_window.update()
                    
                    # Start thread and pass loading_window reference
                    threading.Thread(
                        target=self.send_email,
                        args=(key_str, result, receiver_email, "text", None, loading_window),
                        daemon=True
                    ).start()
                else: 
                    messagebox.showwarning("Warning", "Invalid receiver email address. Image was not sent.") 
        else: 
            messagebox.showerror("Error", result)  # result contains error message

    def hide_file(self): 
        """Hide file in the image""" 
        image_path = self.file_image_path_entry.get().strip() 
        file_path = self.file_path_entry.get().strip() 
        
        if not image_path: 
            messagebox.showerror("Error", "Please select an image first") 
            return 
        
        if not file_path: 
            messagebox.showerror("Error", "Please select a file to hide") 
            return 
        
        # Read the file 
        try: 
            with open(file_path, 'rb') as file: 
                file_data = file.read() 
            
            file_name = os.path.basename(file_path) 
            
            # Generate encryption key 
            key = Fernet.generate_key() 
            f = Fernet(key) 
            
            # Prepare header
            header = f"FILE:{file_name}:".encode()
            
            # --- FIXED: encrypt header + file_data together so decryption returns header+file ---
            encrypted_payload = f.encrypt(header + file_data)
            data_to_hide = encrypted_payload
            # --- end fix ---
            
            # Hide the file data in the image 
            success, result = self.hide_data_in_image(image_path, data_to_hide, "file") 
            
            if success: 
                # Show custom key dialog instead of messagebox
                key_str = key.decode() 
                self.show_key_dialog(key_str, "file", file_name, result) 
                
                # Update preview with encoded image 
                self.show_image_preview(result, self.file_image_preview_label) 
                self.update_image_info(result, self.file_image_preview_label) 
                
                # Send email if receiver email is provided 
                receiver_email = self.file_receiver_email_entry.get().strip() 
                if receiver_email: 
                    if self.validate_email(receiver_email): 
                        # Create loading window in main thread BEFORE starting the background thread
                        loading_window = tk.Toplevel(self.root)
                        loading_window.title("Sending Email")
                        loading_window.geometry("300x100")
                        loading_window.transient(self.root)
                        loading_window.grab_set()
                        loading_window.configure(bg='#2c3e50')
                        ttk.Label(loading_window, text="Sending email with key and image...", background='#2c3e50', foreground='white').pack(pady=20)
                        loading_window.update()
                        
                        # Start thread and pass loading_window reference
                        threading.Thread(
                            target=self.send_email,
                            args=(key_str, result, receiver_email, "file", file_name, loading_window),
                            daemon=True
                        ).start()
                    else: 
                        messagebox.showwarning("Warning", "Invalid receiver email address. Image was not sent.") 
            else: 
                messagebox.showerror("Error", result)  # result contains error message
            
        except Exception as e: 
            messagebox.showerror("Error", f"Could not read file: {str(e)}")

    def show_key_dialog(self, key_str, data_type, filename=None, image_path=None): 
        """Show a custom dialog with selectable encryption key""" 
        key_dialog = tk.Toplevel(self.root) 
        key_dialog.title("Encryption Key - IMPORTANT!") 
        key_dialog.geometry("600x450") 
        key_dialog.configure(bg='#2c3e50') 
        key_dialog.transient(self.root) 
        key_dialog.grab_set() 
        
        # Center the dialog
        key_dialog.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.root.winfo_screenheight() // 2) - (450 // 2)
        key_dialog.geometry(f"600x450+{x}+{y}")
        
        # Main frame
        main_frame = ttk.Frame(key_dialog) 
        main_frame.pack(fill='both', expand=True, padx=20, pady=20) 
        
        # Warning icon and text
        warning_frame = ttk.Frame(main_frame) 
        warning_frame.pack(fill='x', pady=(0, 15)) 
        
        warning_text = "⚠️ IMPORTANT: Save this encryption key!" 
        ttk.Label(warning_frame, text=warning_text, 
                 font=('Arial', 14, 'bold'), foreground='#e74c3c', 
                 background='#f8d7da').pack(fill='x', padx=10, pady=10) 
        
        # Image info
        if image_path:
            image_info_frame = ttk.Frame(main_frame)
            image_info_frame.pack(fill='x', pady=(0, 10))
            ttk.Label(image_info_frame, text=f"Saved as: {os.path.basename(image_path)}", 
                     font=('Arial', 10, 'bold')).pack(anchor='w')
        
        # Key display frame
        key_frame = ttk.LabelFrame(main_frame, text="Your Encryption Key") 
        key_frame.pack(fill='both', expand=True, pady=(0, 15)) 
        
        # Create a text widget for selectable key
        key_text = scrolledtext.ScrolledText(key_frame, height=8, font=('Courier', 12), 
                                            wrap=tk.WORD, bg='#f8f9fa', relief='solid') 
        key_text.pack(fill='both', expand=True, padx=10, pady=10) 
        key_text.insert('1.0', key_str) 
        key_text.config(state='disabled')  # Make it read-only but selectable
        
        # Instructions
        if data_type == "text": 
            instructions = "Without this key, the hidden text cannot be recovered!" 
        else: 
            instructions = f"Without this key, the hidden file '{filename}' cannot be recovered!" 
        
        ttk.Label(main_frame, text=instructions, font=('Arial', 10), 
                 foreground='#dc3545', wraplength=550).pack(pady=(0, 15)) 
        
        # Button frame
        button_frame = ttk.Frame(main_frame) 
        button_frame.pack(fill='x') 
        
        # Copy button
        copy_btn = ttk.Button(button_frame, text="Copy Key to Clipboard", 
                             command=lambda: self.copy_to_clipboard(key_str, key_dialog), 
                             style='Success.TButton') 
        copy_btn.pack(side='left', padx=5) 
        
        # Save to file button
        save_btn = ttk.Button(button_frame, text="Save Key to File", 
                             command=lambda: self.save_key_to_file(key_str, key_dialog), 
                             style='Primary.TButton') 
        save_btn.pack(side='left', padx=5) 
        
        # Close button
        close_btn = ttk.Button(button_frame, text="I've Saved the Key", 
                              command=key_dialog.destroy, 
                              style='Danger.TButton') 
        close_btn.pack(side='right', padx=5)

    def setup_extract_tab(self): 
        """Setup the Extract Data tab""" 
        # Main frame 
        main_frame = ttk.Frame(self.extract_tab) 
        main_frame.pack(fill='both', expand=True, padx=20, pady=20) 
        
        # Left frame for inputs 
        left_frame = ttk.Frame(main_frame) 
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10)) 
        
        # Header 
        header_frame = ttk.Frame(left_frame) 
        header_frame.pack(fill='x', pady=(0, 20)) 
        
        ttk.Label(header_frame, text="Extract Hidden Data", 
                  font=('Arial', 16, 'bold')).pack(side='left') 
        
        # Encoded image selection 
        image_frame = ttk.LabelFrame(left_frame, text="Select Encoded Image") 
        image_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(image_frame, text="Image Path:").grid(row=0, column=0, sticky='w', padx=5, pady=8) 
        self.encoded_image_path_entry = ttk.Entry(image_frame, width=40, font=('Arial', 10)) 
        self.encoded_image_path_entry.grid(row=0, column=1, padx=5, pady=8, sticky='we') 
        
        browse_btn = ttk.Button(image_frame, text="Browse Image", 
                                command=lambda: self.browse_image(self.encoded_image_path_entry, self.extract_image_preview_label)) 
        browse_btn.grid(row=0, column=2, padx=5, pady=8) 
        
        # Decryption key 
        key_frame = ttk.LabelFrame(left_frame, text="Decryption Key") 
        key_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(key_frame, text="Password/Key:").grid(row=0, column=0, sticky='w', padx=5, pady=8) 
        self.password_entry = ttk.Entry(key_frame, show="*", width=40, font=('Arial', 10)) 
        self.password_entry.grid(row=0, column=1, padx=5, pady=8, sticky='we') 
        
        # Show password checkbox 
        self.show_password_var = tk.BooleanVar() 
        show_pass_cb = ttk.Checkbutton(key_frame, text="Show Password", 
                                       variable=self.show_password_var, 
                                      command=self.toggle_password_visibility) 
        show_pass_cb.grid(row=1, column=1, sticky='w', padx=5, pady=2) 
        
        # Extract button 
        extract_btn = ttk.Button(left_frame, text="Extract Data", 
                                 command=self.extract_data, style='Success.TButton') 
        extract_btn.pack(pady=10, ipadx=10, ipady=5) 
        
        # Output frame 
        output_frame = ttk.LabelFrame(left_frame, text="Extracted Content") 
        output_frame.pack(fill='both', expand=True, pady=(10, 0)) 
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=12, width=50, font=('Arial', 10)) 
        self.output_text.pack(fill='both', expand=True, padx=5, pady=5) 
        
        # Save extracted file button 
        self.save_file_button = ttk.Button(left_frame, text="Save Extracted File", 
                                          command=self.save_extracted_file, 
                                          style='Primary.TButton', state='disabled') 
        self.save_file_button.pack(pady=5, ipadx=5, ipady=3) 
        
        # Right frame for image preview 
        right_frame = ttk.LabelFrame(main_frame, text="Encoded Image Preview") 
        right_frame.pack(side='right', fill='both', expand=True) 
        
        self.extract_image_preview_label = ttk.Label(right_frame, text="No image selected\n\nSelect an encoded image to preview", 
                                                     background='white', justify='center') 
        self.extract_image_preview_label.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Image info 
        self.extract_image_info_label = ttk.Label(right_frame, text="", foreground='#7f8c8d') 
        self.extract_image_info_label.pack(pady=5) 
        
        # Initialize variables for extracted data 
        self.extracted_data = None 
        self.extracted_filename = None 
        self.extracted_file_type = None 

    def setup_users_tab(self): 
        """Setup the Users Database tab""" 
        # Main frame 
        main_frame = ttk.Frame(self.users_tab) 
        main_frame.pack(fill='both', expand=True, padx=20, pady=20) 
        
        # Header 
        header_frame = ttk.Frame(main_frame) 
        header_frame.pack(fill='x', pady=(0, 20)) 
        
        ttk.Label(header_frame, text="User Management", 
                  font=('Arial', 16, 'bold')).pack(side='left') 
        
        # Add user frame 
        add_user_frame = ttk.LabelFrame(main_frame, text="Add New User") 
        add_user_frame.pack(fill='x', pady=(0, 15)) 
        
        ttk.Label(add_user_frame, text="Name:").grid(row=0, column=0, sticky='w', padx=10, pady=8) 
        self.user_name_entry = ttk.Entry(add_user_frame, width=30, font=('Arial', 10)) 
        self.user_name_entry.grid(row=0, column=1, padx=10, pady=8, sticky='we') 
        
        ttk.Label(add_user_frame, text="Email:").grid(row=1, column=0, sticky='w', padx=10, pady=8) 
        self.user_email_entry = ttk.Entry(add_user_frame, width=30, font=('Arial', 10)) 
        self.user_email_entry.grid(row=1, column=1, padx=10, pady=8, sticky='we') 
        
        add_btn = ttk.Button(add_user_frame, text="Add User", 
                             command=self.add_user, style='Success.TButton') 
        add_btn.grid(row=2, column=1, sticky='e', padx=10, pady=8) 
        
        # Users list frame 
        users_list_frame = ttk.LabelFrame(main_frame, text="Registered Users") 
        users_list_frame.pack(fill='both', expand=True) 
        
        # Create treeview for users 
        columns = ('id', 'name', 'email', 'date') 
        self.users_tree = ttk.Treeview(users_list_frame, columns=columns, show='headings', height=12) 
        
        # Define headings 
        self.users_tree.heading('id', text='ID') 
        self.users_tree.heading('name', text='Name') 
        self.users_tree.heading('email', text='Email') 
        self.users_tree.heading('date', text='Registration Date') 
        
        # Define columns 
        self.users_tree.column('id', width=60, anchor='center') 
        self.users_tree.column('name', width=150) 
        self.users_tree.column('email', width=200) 
        self.users_tree.column('date', width=120, anchor='center') 
        
        # Add scrollbar 
        scrollbar = ttk.Scrollbar(users_list_frame, orient='vertical', command=self.users_tree.yview) 
        self.users_tree.configure(yscrollcommand=scrollbar.set) 
        scrollbar.pack(side='right', fill='y') 
        
        self.users_tree.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Action buttons frame 
        action_frame = ttk.Frame(users_list_frame) 
        action_frame.pack(fill='x', padx=10, pady=5) 
        
        ttk.Button(action_frame, text="Refresh", 
                   command=self.load_users, style='Primary.TButton').pack(side='left', padx=5) 
        
        ttk.Button(action_frame, text="Delete Selected", 
                   command=self.delete_user, style='Danger.TButton').pack(side='left', padx=5) 
        
        # Load users 
        self.load_users() 

    def setup_project_info_tab(self): 
        """Setup the Project Info tab with scrollable content""" 
        # Main frame 
        main_frame = ttk.Frame(self.project_info_tab) 
        main_frame.pack(fill='both', expand=True, padx=10, pady=10) 
        
        # Create a frame for the scrollable content 
        container = ttk.Frame(main_frame) 
        container.pack(fill='both', expand=True) 
        
        # Create canvas and scrollbar 
        canvas = tk.Canvas(container, bg='white') 
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview) 
        
        # Create scrollable frame 
        self.scrollable_frame = ttk.Frame(canvas) 
        
        # Configure the canvas 
        canvas.configure(yscrollcommand=scrollbar.set) 
        
        # Create window in canvas for the scrollable frame 
        canvas_window = canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw") 
        
        # Function to update scrollregion and canvas width 
        def configure_scroll_region(event): 
            canvas.configure(scrollregion=canvas.bbox("all")) 
            # Update the canvas window width to fill the canvas 
            canvas.itemconfig(canvas_window, width=event.width) 
        
        self.scrollable_frame.bind("<Configure>", configure_scroll_region) 
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width)) 
        
        # Mouse wheel scrolling 
        def _on_mousewheel(event): 
            canvas.yview_scroll(int(-1*(event.delta/120)), "units") 
        
        canvas.bind("<MouseWheel>", _on_mousewheel) 
        
        # Header 
        header_frame = ttk.Frame(self.scrollable_frame) 
        header_frame.pack(fill='x', pady=(0, 20), padx=20) 
        
        ttk.Label(header_frame, text="Advanced Image Steganography Project", 
                  font=('Arial', 18, 'bold'), foreground='#2c3e50').pack(side='left') 
        
        # Project Overview 
        overview_frame = ttk.LabelFrame(self.scrollable_frame, text="PROJECT OVERVIEW") 
        overview_frame.pack(fill='x', padx=20, pady=10) 
        
        overview_text = ("This project was developed by Thanusha Penukonda, Vaibhavi, Sushma, Neha "
                        "as part of a Cyber Security Internship. This project is designed to Secure "
                        "the Organizations in Real World from Cyber Frauds performed by Hackers.") 
        
        ttk.Label(overview_frame, text=overview_text, wraplength=850, justify='left', 
                  font=('Arial', 11)).pack(padx=15, pady=15) 
        
        # Project Details Table 
        details_frame = ttk.LabelFrame(self.scrollable_frame, text="PROJECT DETAILS") 
        details_frame.pack(fill='x', padx=20, pady=10) 
        
        # Create a frame for the table with borders 
        table_frame = ttk.Frame(details_frame) 
        table_frame.pack(padx=15, pady=15, fill='x') 
        
        # Table headers 
        headers = ["Project Attribute", "Details"] 
        col_widths = [25, 60] 
        
        for col, (header, width) in enumerate(zip(headers, col_widths)): 
            ttk.Label(table_frame, text=header, background='#3498db', foreground='white', 
                     font=('Arial', 11, 'bold'), width=width, anchor='center', 
                      relief='raised', borderwidth=2).grid(row=0, column=col, sticky='ew', padx=(0,2), pady=(0,2)) 
        
        # Project Details data 
        details_data = [ 
            ("Project Name", "Image Steganography using LSB"), 
            ("Project Description", "Hiding Message with Encryption in Image using LSB Algorithm"), 
            ("Technology Used", "Python, Tkinter, Cryptography, PIL, SQLite"), 
            ("Project Start Date", "21-sep-2025"), 
            ("Project End Date", "25-oct-2025"), 
            ("Project Duration", "1 Month"), 
            ("Project Status", "Completed"), 
            ("Project Type", "Desktop Application"), 
            ("Security Level", "Advanced Encryption (AES-128)") 
        ] 
        
        for i, (attribute, details) in enumerate(details_data, 1): 
            bg_color = '#f8f9fa' if i % 2 == 0 else '#ffffff' 
            
            ttk.Label(table_frame, text=attribute, background=bg_color, 
                      anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=0, sticky='ew', padx=(0,2), pady=(0,2)) 
            ttk.Label(table_frame, text=details, background=bg_color, 
                      anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=1, sticky='ew', pady=(0,2)) 
        
        # Configure grid weights 
        table_frame.columnconfigure(0, weight=1) 
        table_frame.columnconfigure(1, weight=3) 
        
        # Developer Details 
        dev_frame = ttk.LabelFrame(self.scrollable_frame, text="DEVELOPER DETAILS") 
        dev_frame.pack(fill='x', padx=20, pady=10) 
        
        dev_table_frame = ttk.Frame(dev_frame) 
        dev_table_frame.pack(padx=15, pady=15, fill='x') 
        
        # Developer table headers 
        dev_headers = ["Developer Name", "Employee ID", "Email Address"] 
        dev_widths = [20, 15, 35] 
        
        for col, (header, width) in enumerate(zip(dev_headers, dev_widths)): 
            ttk.Label(dev_table_frame, text=header, background='#3498db', foreground='white', 
                     font=('Arial', 11, 'bold'), width=width, anchor='center', 
                     relief='raised', borderwidth=2).grid(row=0, column=col, sticky='ew', 
                      padx=(0,2) if col < 2 else 0, pady=(0,2)) 
        
        # Developer data 
        developers = [ 
            ("Thanusha Penukonda", "ST#IS#8288", "thanusha.p2006@gmail.com"), 
            ("Vaibhavi Rudresh Kumbar", "ST#IS#8289", "vaibhavikumbar@gmail.com"), 
            ("Sushma L M", "ST#IS#8287", "sushmagowdam2310@gmail.com"), 
            ("Neha", "ST#IS#8281", "nehashree071054@gmail.com") 
        ] 
        
        for i, (name, emp_id, email) in enumerate(developers, 1): 
            bg_color = '#f8f9fa' if i % 2 == 0 else '#ffffff' 
            
            ttk.Label(dev_table_frame, text=name, background=bg_color, 
                      anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=0, sticky='ew', padx=(0,2), pady=(0,2)) 
            ttk.Label(dev_table_frame, text=emp_id, background=bg_color, 
                      anchor='center', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=1, sticky='ew', padx=(0,2), pady=(0,2)) 
            ttk.Label(dev_table_frame, text=email, background=bg_color, 
                      anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=2, sticky='ew', pady=(0,2)) 
        
        # Configure developer table grid 
        for col in range(3): 
            dev_table_frame.columnconfigure(col, weight=1) 
        
        # Company Details 
        company_frame = ttk.LabelFrame(self.scrollable_frame, text="COMPANY DETAILS") 
        company_frame.pack(fill='x', padx=20, pady=10) 
        
        company_table_frame = ttk.Frame(company_frame) 
        company_table_frame.pack(padx=15, pady=15, fill='x') 
        
        # Company table headers 
        ttk.Label(company_table_frame, text="Company Information", background='#3498db', 
                  foreground='white', font=('Arial', 11, 'bold'), width=25, anchor='center', 
                 relief='raised', borderwidth=2).grid(row=0, column=0, sticky='ew', padx=(0,2), pady=(0,2)) 
        ttk.Label(company_table_frame, text="Details", background='#3498db', 
                  foreground='white', font=('Arial', 11, 'bold'), width=60, anchor='center', 
                 relief='raised', borderwidth=2).grid(row=0, column=1, sticky='ew', pady=(0,2)) 
        
        # Company data 
        company_data = [ 
            ("Company Name", "Supraja Technologies"), 
            ("Official Email", "contact@suprajatechnologies.com"), 
        ] 
        
        for i, (info_type, details) in enumerate(company_data, 1): 
            bg_color = '#f8f9fa' if i % 2 == 0 else '#ffffff' 
            
            ttk.Label(company_table_frame, text=info_type, background=bg_color, 
                     anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=0, sticky='ew', padx=(0,2), pady=(0,2)) 
            ttk.Label(company_table_frame, text=details, background=bg_color, 
                      anchor='w', relief='ridge', borderwidth=1, padding=(10, 5)).grid( 
                     row=i, column=1, sticky='ew', pady=(0,2)) 
        
        company_table_frame.columnconfigure(0, weight=1) 
        company_table_frame.columnconfigure(1, weight=3) 
        
        # Features Section 
        features_frame = ttk.LabelFrame(self.scrollable_frame, text="KEY FEATURES") 
        features_frame.pack(fill='x', padx=20, pady=10) 
        
        features_content = ttk.Frame(features_frame) 
        features_content.pack(padx=15, pady=15, fill='x') 
        
        features = [ 
            "Hide Text - Encrypt and hide text messages in images", 
            "Hide Files - Securely hide any file type within images", 
            "Extract Data - Retrieve hidden text or files with decryption key", 
            "User Management - Database for user tracking and management", 
            "Email Integration - Send encoded images via email automatically", 
            "Image Preview - Visual preview before and after encoding", 
            "AES Encryption - Military-grade encryption for maximum security", 
            "File Type Detection - Automatic detection of hidden file types", 
            "Capacity Indicators - Real-time display of available space", 
            "Professional UI - Modern and intuitive user interface" 
        ] 
        
        for i, feature in enumerate(features): 
            ttk.Label(features_content, text=f"• {feature}", font=('Arial', 10)).pack(anchor='w', pady=2) 
        
        # Pack the canvas and scrollbar 
        canvas.pack(side="left", fill="both", expand=True) 
        scrollbar.pack(side="right", fill="y") 
        
        # Update scrollregion after everything is packed 
        self.scrollable_frame.update_idletasks() 
        canvas.config(scrollregion=canvas.bbox("all")) 

    def update_char_count(self, event=None): 
        """Update character count for text hiding""" 
        text = self.message_text.get("1.0", tk.END).strip() 
        char_count = len(text) 
        self.char_count_label.config(text=f"Characters: {char_count}") 
        
        # Change color if approaching limit 
        if char_count > 1000: 
            self.char_count_label.config(foreground='#e74c3c') 
        elif char_count > 500: 
            self.char_count_label.config(foreground='#f39c12') 
        else: 
            self.char_count_label.config(foreground='#7f8c8d') 

    def toggle_password_visibility(self): 
        """Toggle password visibility in the extract tab""" 
        if self.show_password_var.get(): 
            self.password_entry.config(show="") 
        else: 
            self.password_entry.config(show="*") 

    def browse_image(self, entry_widget, preview_label): 
        """Browse for an image and update the entry and preview""" 
        file_path = filedialog.askopenfilename( 
            title="Select Image", 
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tiff;*.gif")] 
        ) 
        if file_path: 
            entry_widget.delete(0, tk.END) 
            entry_widget.insert(0, file_path) 
            self.show_image_preview(file_path, preview_label) 
            
            # Update image info 
            self.update_image_info(file_path, preview_label) 

    def browse_file(self): 
        """Browse for a file to hide in the image""" 
        file_path = filedialog.askopenfilename( 
            title="Select File to Hide" 
        ) 
        if file_path: 
            self.file_path_entry.delete(0, tk.END) 
            self.file_path_entry.insert(0, file_path) 
            
            # Update file info 
            file_size = os.path.getsize(file_path) 
            file_name = os.path.basename(file_path) 
            self.file_info_label.config( 
                text=f"File: {file_name} | Size: {self.format_file_size(file_size)}" 
            ) 

    def show_image_preview(self, image_path, label_widget): 
        """Display image preview in the specified label""" 
        try: 
            image = Image.open(image_path) 
            # Resize image to fit in preview area 
            image.thumbnail((350, 350)) 
            photo = ImageTk.PhotoImage(image) 
            label_widget.configure(image=photo) 
            label_widget.image = photo  # Keep a reference to prevent garbage collection 
        except Exception as e: 
            messagebox.showerror("Error", f"Could not load image: {str(e)}") 

    def update_image_info(self, image_path, preview_label): 
        """Update image information display""" 
        try: 
            image = Image.open(image_path) 
            width, height = image.size 
            file_size = os.path.getsize(image_path) 
            format_info = image.format 
            
            info_text = f"Size: {width}×{height} | Format: {format_info} | {self.format_file_size(file_size)}" 
            
            # Determine which info label to update based on the preview label 
            if preview_label == self.text_image_preview_label: 
                self.text_image_info_label.config(text=info_text) 
            elif preview_label == self.file_image_preview_label: 
                self.file_image_info_label.config(text=info_text) 
            elif preview_label == self.extract_image_preview_label: 
                self.extract_image_info_label.config(text=info_text) 
            
        except Exception as e: 
            print(f"Error updating image info: {e}") 

    def format_file_size(self, size_bytes): 
        """Format file size in human-readable format""" 
        if size_bytes == 0: 
            return "0 B" 
        size_names = ["B", "KB", "MB", "GB"] 
        i = 0 
        while size_bytes >= 1024 and i < len(size_names) - 1: 
            size_bytes /= 1024.0 
            i += 1 
        return f"{size_bytes:.2f} {size_names[i]}" 

    def copy_to_clipboard(self, text, dialog): 
        """Copy text to clipboard""" 
        self.root.clipboard_clear() 
        self.root.clipboard_append(text) 
        messagebox.showinfo("Copied", "Encryption key copied to clipboard!", parent=dialog) 

    def save_key_to_file(self, key_str, dialog): 
        """Save encryption key to a file""" 
        file_path = filedialog.asksaveasfilename( 
            title="Save Encryption Key", 
            defaultextension=".txt", 
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")] 
        ) 
        if file_path: 
            try: 
                with open(file_path, 'w') as file: 
                    file.write(f"ENCRYPTION KEY - IMPORTANT\n") 
                    file.write(f"====================\n\n") 
                    file.write(f"Key: {key_str}\n\n") 
                    file.write(f"Keep this key secure! Without it, hidden data cannot be recovered.\n") 
                messagebox.showinfo("Success", f"Key saved to:\n{file_path}", parent=dialog) 
            except Exception as e: 
                messagebox.showerror("Error", f"Could not save key: {str(e)}", parent=dialog) 

    def extract_data(self): 
        """Extract hidden data from image""" 
        encoded_image_path = self.encoded_image_path_entry.get().strip() 
        password = self.password_entry.get().strip() 
        
        if not encoded_image_path: 
            messagebox.showerror("Error", "Please select an encoded image") 
            return 
        
        if not password: 
            messagebox.showerror("Error", "Please enter the decryption key") 
            return 
        
        try: 
            # Extract binary data from image 
            binary_data = self.extract_binary_data(encoded_image_path) 
            if not binary_data: 
                messagebox.showerror("Error", "No hidden data found in image") 
                return 
            
            # Convert binary string into bytes (read all bytes)
            data_bytes = bytearray() 
            for i in range(0, len(binary_data), 8): 
                byte = binary_data[i:i+8] 
                if len(byte) < 8:
                    break
                data_bytes.append(int(byte, 2))
            
            if len(data_bytes) < 4:
                messagebox.showerror("Error", "Hidden data corrupted or too small") 
                return
            
            # First 4 bytes are the length prefix
            total_length = int.from_bytes(bytes(data_bytes[0:4]), byteorder='big')
            payload = bytes(data_bytes[4:4+total_length])
            
            if len(payload) < 1:
                messagebox.showerror("Error", "No payload found inside the hidden data") 
                return
            
            # Normalize key: remove whitespace/newlines around it
            key_str = password.strip()
            key = key_str.encode()
            f = Fernet(key) 
            
            # Try to decrypt payload. There are two possible formats:
            # 1) NEW format (this fix): payload is a Fernet token that decrypts to b"FILE:filename:..."/text
            # 2) OLD format used previously: header b"FILE:filename:" was stored as plaintext and then encrypted_data was appended.
            #    In the old format payload may start with b"FILE:" in plaintext.
            try:
                # Attempt decryption assuming payload is a single Fernet token (new/correct format)
                decrypted_data = f.decrypt(payload)
                
                # Now decrypted_data may start with b"FILE:" (file) or be plain text
                if decrypted_data.startswith(b"FILE:"):
                    parts = decrypted_data.split(b":", 2)
                    if len(parts) >= 3:
                        filename = parts[1].decode()
                        file_data = parts[2]
                        self.extracted_data = file_data
                        self.extracted_filename = filename
                        self.extracted_file_type = "file"
                        
                        self.output_text.delete('1.0', tk.END) 
                        file_info = f"File extracted successfully!\n\n" 
                        file_info += f"File Name: {filename}\n" 
                        file_info += f"File Size: {self.format_file_size(len(file_data))}\n" 
                        file_info += f"File Type: {os.path.splitext(filename)[1] or 'Unknown'}\n\n" 
                        file_info += f"Click 'Save Extracted File' to save the file to your computer." 
                        
                        self.output_text.insert('1.0', file_info) 
                        self.save_file_button.config(state='normal')
                    else:
                        messagebox.showerror("Error", "Invalid file format in hidden data")
                else:
                    # It's text
                    try:
                        extracted_text = decrypted_data.decode()
                    except:
                        extracted_text = repr(decrypted_data)
                    self.extracted_data = extracted_text
                    self.extracted_file_type = "text"
                    
                    self.output_text.delete('1.0', tk.END) 
                    self.output_text.insert('1.0', f"Text extracted successfully!\n\n{extracted_text}") 
                    self.save_file_button.config(state='disabled')
            except InvalidToken:
                # Decrypt failed — maybe it's the OLD format where header was stored in plaintext
                # Check if payload starts with plaintext header "FILE:"
                if payload.startswith(b"FILE:"):
                    # Old format: payload = header + encrypted_data
                    parts = payload.split(b":", 2)
                    if len(parts) >= 3:
                        filename = parts[1].decode()
                        encrypted_part = parts[2]
                        try:
                            # encrypted_part should be a valid Fernet token: decrypt it
                            file_data = f.decrypt(encrypted_part)
                            self.extracted_data = file_data
                            self.extracted_filename = filename
                            self.extracted_file_type = "file"
                            
                            self.output_text.delete('1.0', tk.END) 
                            file_info = f"File extracted successfully (legacy format)!\n\n" 
                            file_info += f"File Name: {filename}\n" 
                            file_info += f"File Size: {self.format_file_size(len(file_data))}\n" 
                            file_info += f"File Type: {os.path.splitext(filename)[1] or 'Unknown'}\n\n" 
                            file_info += f"Click 'Save Extracted File' to save the file to your computer." 
                            
                            self.output_text.insert('1.0', file_info) 
                            self.save_file_button.config(state='normal')
                        except InvalidToken:
                            messagebox.showerror("Error", "Invalid decryption key (legacy format). Please check your key.")
                        except Exception as e:
                            messagebox.showerror("Error", f"Could not decrypt legacy payload: {str(e)}")
                    else:
                        messagebox.showerror("Error", "Invalid legacy file format inside payload")
                else:
                    # Not legacy file header — could be wrong key for text or corrupted token
                    messagebox.showerror("Error", "Invalid decryption key or corrupted payload")
            except Exception as e:
                messagebox.showerror("Error", f"Could not decrypt data: {str(e)}")
            
        except Exception as e: 
            messagebox.showerror("Error", f"Could not extract data: {str(e)}") 

    def extract_binary_data(self, image_path): 
        """Extract binary data from image using LSB""" 
        try: 
            image = Image.open(image_path) 
            pixels = list(image.getdata()) 
            
            binary_data = "" 
            for pixel in pixels: 
                r, g, b = pixel 
                binary_data += format(r, '08b')[-1]  # LSB of red 
                binary_data += format(g, '08b')[-1]  # LSB of green 
                binary_data += format(b, '08b')[-1]  # LSB of blue 
            
            return binary_data 
        except Exception as e: 
            print(f"Error extracting binary data: {e}") 
            return None 

    def save_extracted_file(self): 
        """Save extracted file to disk""" 
        if self.extracted_data and self.extracted_filename and self.extracted_file_type == "file": 
            save_path = filedialog.asksaveasfilename( 
                title="Save Extracted File", 
                initialfile=self.extracted_filename, 
                defaultextension=os.path.splitext(self.extracted_filename)[1] 
            ) 
            if save_path: 
                try: 
                    with open(save_path, 'wb') as file: 
                        file.write(self.extracted_data) 
                    messagebox.showinfo("Success", f"File saved successfully to:\n{save_path}") 
                except Exception as e: 
                    messagebox.showerror("Error", f"Could not save file: {str(e)}") 
        elif self.extracted_file_type == "text": 
            save_path = filedialog.asksaveasfilename( 
                title="Save Extracted Text", 
                defaultextension=".txt", 
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")] 
            ) 
            if save_path: 
                try: 
                    with open(save_path, 'w', encoding='utf-8') as file: 
                        file.write(self.extracted_data) 
                    messagebox.showinfo("Success", f"Text saved successfully to:\n{save_path}") 
                except Exception as e: 
                    messagebox.showerror("Error", f"Could not save text: {str(e)}") 

    def send_email(self, key, image_path, receiver_email, data_type="text", filename=None, loading_window=None): 
        """Send encryption key and encoded image to receiver.
        NOTE: GUI windows must be manipulated only from the main thread.
        We therefore accept a loading_window created in the main thread and
        schedule GUI updates back on the main thread via root.after(...).
        """
        sender_email = self.text_sender_email_entry.get().strip() if data_type == "text" else self.file_sender_email_entry.get().strip() 
        smtp_password = self.text_smtp_password_entry.get().strip() if data_type == "text" else self.file_smtp_password_entry.get().strip() 
        
        if not sender_email or not smtp_password: 
            # schedule messagebox in main thread
            def show_err():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error", "Sender email and App Password are required to send email")
            self.root.after(0, show_err)
            return 
        
        if not receiver_email: 
            def show_err2():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error", "Please enter receiver email address")
            self.root.after(0, show_err2)
            return 
        
        try: 
            # Create email message with proper encoding
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = receiver_email
            
            # Create safe ASCII-only subject and body
            if data_type == "text": 
                subject = "Encrypted Image and Decryption Key"
                body = f"""SECRET MESSAGE IMAGE

Your decryption key is: {key}

The attached image contains a hidden encrypted message.

HOW TO DECRYPT:
1. Save the attached image to your computer
2. Open our Image Steganography application
3. Go to the 'Extract Data' tab
4. Select the saved image
5. Enter this decryption key: {key}
6. Click 'Extract Data' to reveal the hidden message

IMPORTANT: Keep this key secure! Without it, the message cannot be recovered.

This email was sent automatically from Image Steganography App."""
            else: 
                subject = f"Encrypted File Image - {filename}"
                body = f"""SECRET FILE IMAGE

Your decryption key is: {key}
Hidden file name: {filename}

The attached image contains a hidden encrypted file.

HOW TO DECRYPT:
1. Save the attached image to your computer
2. Open our Image Steganography application
3. Go to the 'Extract Data' tab
4. Select the saved image
5. Enter this decryption key: {key}
6. Click 'Extract Data' to reveal the hidden file
7. Save the extracted file using the 'Save Extracted File' button

IMPORTANT: Keep this key secure! Without it, the file cannot be recovered.

This email was sent automatically from Image Steganography App."""
            
            # Set subject with proper encoding
            msg['Subject'] = subject
            
            # Add body as plain text with UTF-8 encoding
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # Attach the image file - use MIMEBase + encode_base64 (robust)
            with open(image_path, 'rb') as file:
                img_data = file.read()
            
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(img_data)
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(image_path))
            msg.attach(part)
            
            # Connect to Gmail SMTP server
            server = smtplib.SMTP('smtp.gmail.com', 587, timeout=30)
            server.ehlo()
            server.starttls()
            server.ehlo()
            
            # Login
            server.login(sender_email, smtp_password)
            
            # Send email
            server.sendmail(sender_email, receiver_email, msg.as_string())
            server.quit()
            
            # Schedule GUI success notification and loading_window destroy on main thread
            def on_success():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showinfo("Success", "Email sent successfully with encryption key and encoded image!")
            self.root.after(0, on_success)
            
        except smtplib.SMTPRecipientsRefused:
            def on_error_recipients():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error", "Invalid email address. Please check the receiver email.")
            self.root.after(0, on_error_recipients)
        except smtplib.SMTPAuthenticationError:
            def on_error_auth():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error",
                                    "Gmail authentication failed!\n\n"
                                    "Possible reasons:\n"
                                    "1. Incorrect email or App Password\n"
                                    "2. You need to use an 'App Password' instead of your regular password\n"
                                    "3. 2-factor authentication is enabled (requires App Password)\n\n"
                                    "How to create App Password:\n"
                                    "1. Go to Google Account settings\n"
                                    "2. Security -> 2-Step Verification -> App passwords\n"
                                    "3. Generate app password for 'Mail'\n"
                                    "4. Use that 16-character password here")
            self.root.after(0, on_error_auth)
        except smtplib.SMTPException as e:
            def on_smtp_exc():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error", f"SMTP error: {str(e)}")
            self.root.after(0, on_smtp_exc)
        except Exception as e:
            error_msg = str(e)
            # Handle encoding errors specifically
            if 'encode' in error_msg.lower() or 'ascii' in error_msg.lower() or 'ordinal' in error_msg.lower():
                error_msg = "Email encoding error. Please ensure all content uses standard English characters."
            def on_generic_err():
                if loading_window:
                    try: loading_window.destroy()
                    except: pass
                messagebox.showerror("Error", f"Failed to send email: {error_msg}")
            self.root.after(0, on_generic_err)

    def validate_email(self, email): 
        """Validate email format""" 
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$' 
        return re.match(pattern, email) is not None 

    def add_user(self): 
        """Add a new user to the database""" 
        name = self.user_name_entry.get().strip() 
        email = self.user_email_entry.get().strip() 
        
        if not name or not email: 
            messagebox.showerror("Error", "Please enter both name and email") 
            return 
        
        if not self.validate_email(email): 
            messagebox.showerror("Error", "Please enter a valid email address") 
            return 
        
        try: 
            self.cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)) 
            self.conn.commit() 
            messagebox.showinfo("Success", "User added successfully!") 
            self.user_name_entry.delete(0, tk.END) 
            self.user_email_entry.delete(0, tk.END) 
            self.load_users() 
        except sqlite3.IntegrityError: 
            messagebox.showerror("Error", "A user with this email already exists") 
        except Exception as e: 
            messagebox.showerror("Error", f"Database error: {str(e)}") 

    def delete_user(self): 
        """Delete selected user from database""" 
        selected = self.users_tree.selection() 
        if not selected: 
            messagebox.showwarning("Warning", "Please select a user to delete") 
            return 
        
        user_id = self.users_tree.item(selected[0])['values'][0] 
        user_name = self.users_tree.item(selected[0])['values'][1] 
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{user_name}'?"): 
            self.cursor.execute("DELETE FROM users WHERE id = ?", (user_id,)) 
            self.conn.commit() 
            self.load_users() 
            messagebox.showinfo("Success", "User deleted successfully!") 

    def load_users(self): 
        """Load users from database into the treeview""" 
        try: 
            # Clear existing items 
            for item in self.users_tree.get_children(): 
                self.users_tree.delete(item) 
            
            # Fetch users from database 
            self.cursor.execute("SELECT * FROM users ORDER BY id") 
            users = self.cursor.fetchall() 
            
            # Add users to treeview 
            for user in users: 
                self.users_tree.insert('', 'end', values=user) 
        except Exception as e: 
            messagebox.showerror("Error", f"Could not load users: {str(e)}") 

    def __del__(self): 
        """Close database connection when object is destroyed""" 
        if hasattr(self, 'conn'): 
            self.conn.close() 

if __name__ == "__main__": 
    root = tk.Tk() 
    app = AdvancedSteganographyApp(root) 
    root.mainloop()
