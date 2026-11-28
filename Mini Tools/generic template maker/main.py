import ctypes
import win32gui
import win32ui
from PIL import Image

# Make the script DPI-aware so coordinates match your actual screen resolution
ctypes.windll.user32.SetProcessDPIAware()

def capture_bluestacks(window_title:str, output_path:str="./templates/bluestacks.png"):
    hwnd = win32gui.FindWindow(None, window_title)
    if not hwnd:
        raise ValueError(f"Window '{window_title}' not found.")
    
    # Get window dimensions
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    width = right - left
    height = bottom - top
    
    # Create device contexts
    hwnd_dc = win32gui.GetWindowDC(hwnd)
    mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
    save_dc = mfc_dc.CreateCompatibleDC()
    
    # Create bitmap
    save_bitmap = win32ui.CreateBitmap()
    save_bitmap.CreateCompatibleBitmap(mfc_dc, width, height)
    save_dc.SelectObject(save_bitmap)
    
    # Use PrintWindow with PW_RENDERFULLCONTENT (flag = 3)
    # This captures DirectX/OpenGL content instead of seeing through to the browser
    result = ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 3)
    if result != 1:
        print("Warning: PrintWindow failed to capture full content.")
        
    # Convert to Pillow Image
    bmp_info = save_bitmap.GetInfo()
    bmp_str = save_bitmap.GetBitmapBits(True)
    
    img = Image.frombuffer(
        "RGB",
        (bmp_info["bmWidth"], bmp_info["bmHeight"]),
        bmp_str,
        "raw",
        "BGRX",
        0,
        1
    )
    
    # Clean up GDI objects
    win32gui.DeleteObject(save_bitmap.GetHandle())
    save_dc.DeleteDC()
    mfc_dc.DeleteDC()
    win32gui.ReleaseDC(hwnd, hwnd_dc)
    
    img.save(output_path)
    return img



if __name__ == "__main__":
    # Note: Check your exact BlueStacks window title (e.g., "BlueStacks App Player" or "BlueStacks App Player 1")
    capture_bluestacks("BlueStacks App Player")
