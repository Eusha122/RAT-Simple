EUSHA IBNA AKBOR

# Educational Remote Access Tool (RAT) 

This project contains Python scripts demonstrating how remote administration tools work. It is designed for educational purposes to understand network programming, client-server architecture, and input simulation.

**⚠️ DISCLAIMER: This software is for EDUCATIONAL USE ONLY. Using this software on computers without explicit permission is illegal and unethical.**

## Project Structure

*   `rdp_server.py` (Target): Captures the screen and executes input commands.
*   `rdp_client.py` (Admin): Displays the remote screen and sends mouse/keyboard input.
*   `target_server.py` & `admin_client.py`: Simple command-line shell (Bind Shell) example.

## Features

*   **Screen Sharing**: Real-time view of the target's desktop.
*   **Full Control**: Mouse movement, clicking, dragging, scrolling, and keyboard input (including shortcuts like Ctrl+C).
*   **Fast Protocol**: Uses JPEG compression and raw socket streams for low-latency performance.

## Prerequisites

You need Python 3.x installed. The following libraries are required:

```bash
pip install mss pyautogui pillow
```

*   `mss`: Fast screen capture.
*   `pyautogui`: Simulating mouse and keyboard actions.
*   `pillow`: Image processing (resizing/compressing).

## Usage

### 1. Start the Target (Server)
Run this on the machine you want to control:

```bash
python rdp_server.py
```
*   The server listens on `0.0.0.0:5000` by default.

### 2. Start the Admin (Client)
Run this on your machine:

```bash
python rdp_client.py
```
*   By default, it connects to `127.0.0.1`.
*   To connect to a different machine, edit `rdp_client.py` and change the `host` parameter in the `__init__` method.

## Technical Details

*   **Architecture**: Client-Server (Bind Shell model).
*   **Video Stream**: The server captures the screen using `mss`, converts it to a JPEG byte stream, and sends it over TCP.
*   **Input Stream**: The client captures `tkinter` events, maps them to a custom text protocol (e.g., `MOUSE_MOVE,0.5,0.5`), and sends them to the server for execution via `pyautogui`.
