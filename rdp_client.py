import socket
import threading
import struct
import io
import tkinter as tk
from PIL import Image, ImageTk

class RDPClient:
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.client_socket = None
        self.running = True
        
        # Setup GUI
        self.root = tk.Tk()
        self.root.title("Remote Desktop Client")
        
        # Use a Canvas for better event handling
        self.canvas = tk.Canvas(self.root, width=1280, height=720, bg='black')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bind events
        self.canvas.bind('<Motion>', self.on_mouse_move)
        self.canvas.bind('<ButtonPress-1>', lambda e: self.on_mouse_down(e, 'left'))
        self.canvas.bind('<ButtonRelease-1>', lambda e: self.on_mouse_up(e, 'left'))
        self.canvas.bind('<ButtonPress-3>', lambda e: self.on_mouse_down(e, 'right'))
        self.canvas.bind('<ButtonRelease-3>', lambda e: self.on_mouse_up(e, 'right'))
        self.canvas.bind('<MouseWheel>', self.on_scroll)
        
        # Bind key events to root to capture them anywhere
        self.root.bind('<KeyPress>', self.on_key_down)
        self.root.bind('<KeyRelease>', self.on_key_up)
        
        # Connect
        self.connect()
        
    def connect(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            print("[*] Connected to server")
            
            # Start receive thread
            threading.Thread(target=self.receive_screen, daemon=True).start()
            
            # Start GUI loop
            self.root.mainloop()
            
        except Exception as e:
            print(f"Connection failed: {e}")
            
    def receive_screen(self):
        data = b""
        payload_size = struct.calcsize(">L")
        
        while self.running:
            try:
                # Receive image size
                while len(data) < payload_size:
                    packet = self.client_socket.recv(4096)
                    if not packet: return
                    data += packet
                    
                packed_msg_size = data[:payload_size]
                data = data[payload_size:]
                msg_size = struct.unpack(">L", packed_msg_size)[0]
                
                # Receive image data
                while len(data) < msg_size:
                    data += self.client_socket.recv(4096)
                    
                frame_data = data[:msg_size]
                data = data[msg_size:]
                
                # Update GUI
                self.update_image(frame_data)
                
            except Exception as e:
                print(f"Receive error: {e}")
                break
                
    def update_image(self, frame_data):
        try:
            image = Image.open(io.BytesIO(frame_data))
            self.image_width = image.width
            self.image_height = image.height
            
            # Resize canvas to match image if needed (or just center)
            # For now, we display it as is.
            photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, image=photo, anchor=tk.NW)
            self.canvas.image = photo # Keep reference
        except:
            pass

    def send_command(self, cmd):
        if self.client_socket:
            try:
                self.client_socket.send((cmd + ";").encode())
            except:
                pass

    def on_mouse_move(self, event):
        if hasattr(self, 'image_width') and self.image_width > 0:
            x_ratio = event.x / self.image_width
            y_ratio = event.y / self.image_height
            self.send_command(f"MOUSE_MOVE,{x_ratio},{y_ratio}")

    def on_mouse_down(self, event, button):
        if hasattr(self, 'image_width'):
            x_ratio = event.x / self.image_width
            y_ratio = event.y / self.image_height
            self.send_command(f"MOUSE_DOWN,{x_ratio},{y_ratio},{button}")

    def on_mouse_up(self, event, button):
        if hasattr(self, 'image_width'):
            x_ratio = event.x / self.image_width
            y_ratio = event.y / self.image_height
            self.send_command(f"MOUSE_UP,{x_ratio},{y_ratio},{button}")

    def on_scroll(self, event):
        # Windows: event.delta is 120 multiples. Pyautogui expects click count.
        # Typically 120 delta = 1 click.
        clicks = int(event.delta / 120)
        self.send_command(f"SCROLL,{clicks}")

    def on_key_down(self, event):
        key = self.map_key(event.keysym)
        if key:
            self.send_command(f"KEY_DOWN,{key}")

    def on_key_up(self, event):
        key = self.map_key(event.keysym)
        if key:
            self.send_command(f"KEY_UP,{key}")

    def map_key(self, keysym):
        # Map Tkinter keysyms to PyAutoGUI keys
        key_map = {
            'Return': 'enter',
            'BackSpace': 'backspace',
            'Tab': 'tab',
            'space': 'space',
            'Escape': 'esc',
            'Delete': 'delete',
            'Shift_L': 'shiftleft',
            'Shift_R': 'shiftright',
            'Control_L': 'ctrlleft',
            'Control_R': 'ctrlright',
            'Alt_L': 'altleft',
            'Alt_R': 'altright',
            'Win_L': 'winleft',
            'Up': 'up',
            'Down': 'down',
            'Left': 'left',
            'Right': 'right',
            'Caps_Lock': 'capslock',
            'period': '.',
            'comma': ',',
            'slash': '/',
            'semicolon': ';',
            'quoteright': "'",
            'bracketleft': '[',
            'bracketright': ']',
            'backslash': '\\',
            'minus': '-',
            'equal': '=',
        }
        # Check explicit map first
        if keysym in key_map:
            return key_map[keysym]
        
        # Check for single characters (a, b, 1, 2, etc.)
        if len(keysym) == 1:
            return keysym.lower()
            
        return None

if __name__ == "__main__":
    RDPClient()
