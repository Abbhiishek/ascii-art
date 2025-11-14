import cv2
import numpy as np
from colorama import Fore, Back, Style, init
import random

# Initialize colorama for Windows compatibility
init(autoreset=True)

# Extended ASCII character set with more characters for better diversification
ASCII_CHARS = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "

def resize_image(image, new_width=150):
    height, width = image.shape[:2]
    aspect_ratio = height / width
    new_height = int(new_width * aspect_ratio * 0.45)  # Adjusted ratio for better proportions
    return cv2.resize(image, (new_width, new_height))

def grayscale(image):
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

def enhance_contrast(image):
    """Enhance image contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization)"""
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    return clahe.apply(image)

def detect_edges(image):
    """Apply edge detection to enhance details"""
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(image, (3, 3), 0)
    # Apply Canny edge detection
    edges = cv2.Canny(blurred, 50, 150)
    # Combine original with edges for enhanced detail
    enhanced = cv2.addWeighted(image, 0.8, edges, 0.4, 0)
    return enhanced

def rgb_to_ansi(r, g, b):
    """Convert RGB values to closest ANSI 256-color code"""
    if r == g == b:
        if r < 8:
            return 16
        if r > 248:
            return 231
        return round(((r - 8) / 247) * 24) + 232
    else:
        return 16 + (36 * round(r / 255 * 5)) + (6 * round(g / 255 * 5)) + round(b / 255 * 5)

def get_color_escape(r, g, b):
    """Get ANSI escape sequence for RGB color"""
    color_code = rgb_to_ansi(r, g, b)
    return f"\033[38;5;{color_code}m"

def pixels_to_ascii(image, color_image=None, enhance_detail=True):
    """Convert grayscale image to ASCII, optionally with color from original image"""
    
    # Apply enhancements for better detail
    if enhance_detail:
        image = enhance_contrast(image)
        image = detect_edges(image)
    
    pixels = image.flatten()
    
    # Adaptive brightness mapping for better contrast
    pixel_min, pixel_max = pixels.min(), pixels.max()
    if pixel_max > pixel_min:
        # Normalize to full 0-255 range for better character utilization
        pixels = ((pixels - pixel_min) / (pixel_max - pixel_min) * 255).astype(np.uint8)
    
    if color_image is not None:
        # Color ASCII art
        height, width = image.shape
        color_resized = cv2.resize(color_image, (width, height))
        color_pixels = color_resized.reshape(-1, 3)  # RGB values
        
        ascii_chars = []
        for i, pixel in enumerate(pixels):
            char_index = min(pixel // (256 // len(ASCII_CHARS)), len(ASCII_CHARS) - 1)
            char = ASCII_CHARS[char_index]
            
            # Get RGB values (OpenCV uses BGR, so reverse it)
            b, g, r = color_pixels[i]
            color_escape = get_color_escape(r, g, b)
            ascii_chars.append(f"{color_escape}{char}\033[0m")
        
        return ascii_chars
    else:
        # Grayscale ASCII art
        return [ASCII_CHARS[min(pixel // (256 // len(ASCII_CHARS)), len(ASCII_CHARS) - 1)] for pixel in pixels]

def main():
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return
    
    print(f"{Fore.CYAN}🎨 Enhanced ASCII Art Generator 🎨{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Controls:{Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}'s'{Style.RESET_ALL} - Capture high-detail grayscale ASCII art")
    print(f"  {Fore.YELLOW}'c'{Style.RESET_ALL} - Capture high-detail colored ASCII art")
    print(f"  {Fore.YELLOW}'1'{Style.RESET_ALL} - Quick capture (lower detail)")
    print(f"  {Fore.YELLOW}'2'{Style.RESET_ALL} - Ultra detail mode (larger size)")
    print(f"  {Fore.YELLOW}'q'{Style.RESET_ALL} - Quit")
    print()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break
        
        cv2.imshow('Webcam - S=grayscale, C=color, 1=quick, 2=ultra, Q=quit', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('s'):
            print(f"\n{Fore.MAGENTA}🎯 Capturing high-detail grayscale ASCII art...{Style.RESET_ALL}")
            gray_frame = grayscale(frame)
            resized_frame = resize_image(gray_frame, 150)
            ascii_chars = pixels_to_ascii(resized_frame, enhance_detail=True)
            
            img_width = resized_frame.shape[1]
            print("\n" + "="*img_width)
            for i in range(0, len(ascii_chars), img_width):
                print("".join(ascii_chars[i:i+img_width]))
            print("="*img_width)
            print(f"\n{Fore.GREEN}✨ High-detail grayscale ASCII art generated! ({img_width}x{resized_frame.shape[0]}){Style.RESET_ALL}")
            
        elif key == ord('c'):
            print(f"\n{Fore.MAGENTA}🌈 Capturing high-detail colored ASCII art...{Style.RESET_ALL}")
            gray_frame = grayscale(frame)
            resized_frame = resize_image(gray_frame, 150)
            resized_color = resize_image(frame, 150)
            ascii_chars = pixels_to_ascii(resized_frame, resized_color, enhance_detail=True)
            
            img_width = resized_frame.shape[1]
            print("\n" + "="*img_width)
            for i in range(0, len(ascii_chars), img_width):
                print("".join(ascii_chars[i:i+img_width]))
            print("="*img_width)
            print(f"\n{Fore.GREEN}✨ High-detail colored ASCII art generated! ({img_width}x{resized_frame.shape[0]}){Style.RESET_ALL}")
        
        elif key == ord('1'):
            print(f"\n{Fore.CYAN}⚡ Quick capture (basic detail)...{Style.RESET_ALL}")
            gray_frame = grayscale(frame)
            resized_frame = resize_image(gray_frame, 80)
            ascii_chars = pixels_to_ascii(resized_frame, enhance_detail=False)
            
            img_width = resized_frame.shape[1]
            print("\n" + "-"*img_width)
            for i in range(0, len(ascii_chars), img_width):
                print("".join(ascii_chars[i:i+img_width]))
            print("-"*img_width)
            print(f"\n{Fore.GREEN}⚡ Quick ASCII art generated! ({img_width}x{resized_frame.shape[0]}){Style.RESET_ALL}")
            
        elif key == ord('2'):
            print(f"\n{Fore.RED}🔥 Ultra detail mode (this may take a moment)...{Style.RESET_ALL}")
            gray_frame = grayscale(frame)
            resized_frame = resize_image(gray_frame, 200)
            resized_color = resize_image(frame, 200)
            ascii_chars = pixels_to_ascii(resized_frame, resized_color, enhance_detail=True)
            
            img_width = resized_frame.shape[1]
            print("\n" + "═"*img_width)
            for i in range(0, len(ascii_chars), img_width):
                print("".join(ascii_chars[i:i+img_width]))
            print("═"*img_width)
            print(f"\n{Fore.GREEN}🔥 Ultra-detail ASCII art generated! ({img_width}x{resized_frame.shape[0]}){Style.RESET_ALL}")
        
        elif key == ord('q'):
            print(f"\n{Fore.RED}👋 Goodbye!{Style.RESET_ALL}")
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
