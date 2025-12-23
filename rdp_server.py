import socket
import threading
import mss
import pyautogui
import struct
import zlib
from PIL import Image

# Configure pyautogui to be safe but allow remote control
pyautogui.FAILSAFE = False

def send_screen(conn):
    """
    Captures the screen, compresses it, and sends it to the client.
    """
    with mss.mss() as sct:
        # Get the primary monitor
        monitor = sct.monitors[1]
        
        while True:
            try:
                # Capture screen
                screenshot = sct.grab(monitor)
                
                # Convert to PIL Image for easy resizing/compression
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                
                # Resize to reduce bandwidth (optional, adjust as needed)
                img = img.resize((1280, 720), Image.Resampling.LANCZOS)
                
                # Save to bytes
                import io
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=70) # Increased quality slightly
                img_bytes = img_byte_arr.getvalue()
                
                # Send size first (4 bytes), then data
                size = len(img_bytes)
                conn.sendall(struct.pack(">L", size) + img_bytes)
                
            except (ConnectionResetError, BrokenPipeError):
                break
            except Exception as e:
                print(f"Screen capture error: {e}")
                break

def receive_input(conn):
    """
    Receives input commands from the client and executes them.
    Protocol: type,args...
    """
    while True:
        try:
            # We expect small commands
            data = conn.recv(1024).decode()
            if not data:
                break
                
            # Handle multiple commands if stuck together
            commands = data.split(';')
            for cmd in commands:
                if not cmd:
                    continue
                    
                parts = cmd.split(',')
                action = parts[0]
                
                try:
                    if action == 'MOUSE_MOVE':
                        # Client sends normalized 0.0-1.0 coordinates
                        x_ratio, y_ratio = float(parts[1]), float(parts[2])
                        screen_width, screen_height = pyautogui.size()
                        x = int(x_ratio * screen_width)
                        y = int(y_ratio * screen_height)
                        pyautogui.moveTo(x, y)
                        
                    elif action == 'MOUSE_DOWN':
                        x_ratio, y_ratio = float(parts[1]), float(parts[2])
                        button = parts[3] # 'left', 'right', 'middle'
                        screen_width, screen_height = pyautogui.size()
                        x = int(x_ratio * screen_width)
                        y = int(y_ratio * screen_height)
                        pyautogui.mouseDown(x, y, button=button)
                        
                    elif action == 'MOUSE_UP':
                        x_ratio, y_ratio = float(parts[1]), float(parts[2])
                        button = parts[3] # 'left', 'right', 'middle'
                        screen_width, screen_height = pyautogui.size()
                        x = int(x_ratio * screen_width)
                        y = int(y_ratio * screen_height)
                        pyautogui.mouseUp(x, y, button=button)
                        
                    elif action == 'SCROLL':
                        clicks = int(parts[1])
                        pyautogui.scroll(clicks)

                    elif action == 'KEY_DOWN':
                        key = parts[1]
                        if key in VALID_KEYS:
                            pyautogui.keyDown(key)
                            
                    elif action == 'KEY_UP':
                        key = parts[1]
                        if key in VALID_KEYS:
                            pyautogui.keyUp(key)

                except Exception as cmd_err:
                    # Ignore invalid keys or moves
                    pass
                    
        except Exception as e:
            print(f"Input error: {e}")
            break

# Helper to validate keys
VALID_KEYS = set(pyautogui.KEYBOARD_KEYS)

def start_server(host='0.0.0.0', port=5000):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((host, port))
        server_socket.listen(1)
        print(f"[*] RDP Server listening on {host}:{port}...")
        
        conn, addr = server_socket.accept()
        print(f"[*] Connection from {addr}")
        
        # Start threads
        t1 = threading.Thread(target=send_screen, args=(conn,))
        t2 = threading.Thread(target=receive_input, args=(conn,))
        
        t1.start()
        t2.start()
        
        t1.join()
        t2.join()
        
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_server()
