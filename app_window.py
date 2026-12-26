"""
UI for the AI Desktop Agent.
"""
import customtkinter as ctk
from typing import Callable
from datetime import datetime

class AgentWindow(ctk.CTk):
    """Modern CustomTkinter GUI for the AI Desktop Agent."""
    
    def __init__(self, on_command: Callable[[str], None], on_voice_toggle: Callable[[], None]) -> None:
        super().__init__()
        
        self.on_command = on_command
        self.on_voice_toggle = on_voice_toggle
        
        self.title('🤖 AI Desktop Agent')
        self.geometry('520x650')
        self.minsize(400, 500)
        
        ctk.set_appearance_mode('dark')
        ctk.set_default_color_theme('blue')
        
        # 1. Header frame
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill='x', padx=20, pady=(20, 10))
        
        self.title_label = ctk.CTkLabel(self.header_frame, text='AI Desktop Agent', font=('Segoe UI', 20, 'bold'))
        self.title_label.pack()
        
        self.status_label = ctk.CTkLabel(self.header_frame, text='🟢 Ready', font=('Segoe UI', 12), text_color='gray')
        self.status_label.pack()
        
        # 2. Chat log frame
        self.chat_frame = ctk.CTkFrame(self)
        self.chat_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.chat_box = ctk.CTkTextbox(self.chat_frame, font=('Consolas', 13), state='disabled', wrap='word')
        self.chat_box.pack(fill='both', expand=True, padx=10, pady=10)
        
        self._insert_welcome()
        
        # 3. Input frame
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(fill='x', padx=20, pady=(10, 20))
        
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text='Type a command...', font=('Segoe UI', 14))
        self.entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.entry.bind('<Return>', lambda event: self._on_send())
        
        self.send_btn = ctk.CTkButton(self.input_frame, text='Send', width=80, command=self._on_send)
        self.send_btn.pack(side='left', padx=(0, 10))
        
        self.voice_btn = ctk.CTkButton(self.input_frame, text='🎤', width=45, command=self._on_voice_click)
        self.voice_btn.pack(side='left')

    def _insert_welcome(self) -> None:
        welcome_text = """🤖 AI Desktop Agent Ready!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Type a command or click 🎤 to use voice.

Examples:
  • "Open Calculator"
  • "Search Google for Python tutorials"
  • "Minimize all windows"
  • "Open my Downloads folder"
  • "Switch to Chrome"
  • "Take a screenshot"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
\n"""
        self.chat_box.configure(state='normal')
        self.chat_box.insert('end', welcome_text)
        self.chat_box.configure(state='disabled')
        
    def add_message(self, sender: str, message: str, msg_type: str = 'normal') -> None:
        """Appends a message to the chat log."""
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        
        emoji = ''
        if msg_type == 'success': emoji = '✅ '
        elif msg_type == 'error': emoji = '❌ '
        elif msg_type == 'warning': emoji = '⚠️ '
        elif msg_type == 'info': emoji = 'ℹ️ '
        
        if sender == 'You': emoji = '👤 You: '
        elif sender == 'Agent': emoji = f'🤖 Agent: {emoji}'
        
        full_msg = f"{timestamp} {emoji}{message}\n\n"
        
        self.chat_box.configure(state='normal')
        self.chat_box.insert('end', full_msg)
        self.chat_box.see('end')
        self.chat_box.configure(state='disabled')
        
    def set_status(self, status: str, color: str = 'gray') -> None:
        """Update status label text and color."""
        self.status_label.configure(text=status, text_color=color)
        
    def set_voice_active(self, active: bool) -> None:
        """Change voice button appearance."""
        if active:
            self.voice_btn.configure(fg_color='red', hover_color='darkred')
        else:
            default_color = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
            default_hover = ctk.ThemeManager.theme["CTkButton"]["hover_color"]
            self.voice_btn.configure(fg_color=default_color, hover_color=default_hover)

    def show_confirmation_dialog(self, message: str, on_confirm: Callable[[], None], on_cancel: Callable[[], None]) -> None:
        """Show a CTkToplevel modal dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm")
        dialog.geometry("300x150")
        dialog.attributes("-topmost", True)
        dialog.transient(self)
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 300) // 2
        y = self.winfo_y() + (self.winfo_height() - 150) // 2
        dialog.geometry(f"+{x}+{y}")
        
        lbl = ctk.CTkLabel(dialog, text=message, wraplength=280)
        lbl.pack(pady=20, padx=10)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        def confirm():
            dialog.destroy()
            on_confirm()
            
        def cancel():
            dialog.destroy()
            on_cancel()
            
        btn_yes = ctk.CTkButton(btn_frame, text="Yes", width=60, command=confirm)
        btn_yes.pack(side="left", padx=10)
        
        btn_no = ctk.CTkButton(btn_frame, text="No", width=60, command=cancel, fg_color="gray")
        btn_no.pack(side="left", padx=10)
        
    def _on_send(self) -> None:
        text = self.entry.get().strip()
        if text:
            self.entry.delete(0, 'end')
            self.on_command(text)
            
    def _on_voice_click(self) -> None:
        self.on_voice_toggle()
