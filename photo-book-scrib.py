# -*- coding: utf-8 -*-
"""
Scribus Photo Book Generator

This script automates the creation of a portrait photo book in Scribus.
It prompts the user to select a folder, scans for images, sorts them chronologically
by file modification date, inserts each image onto its own full bleed page,
and overlays a styled text frame showing the date of the photo.

Requirements: Must be run inside Scribus (Script > Execute Script...)
"""

import os
import sys
from datetime import datetime

# Check if the script is running inside Scribus
try:
    import scribus
except ImportError:
    print("This script must be executed INSIDE Scribus via: Scripter > Execute Script...")
    sys.exit(1)

def get_photo_date_and_text(file_path):
    """
    Retrieves the file modification date.
    Returns a sorting string and a human-readable English date string.
    """
    months_en = {
        1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
        7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
    }
    try:
        timestamp = os.path.getmtime(file_path)
        dt = datetime.fromtimestamp(timestamp)
        sort_date = dt.strftime('%Y:%m:%d %H:%M:%S')
        readable_date = f"{dt.day} {months_en[dt.month]} {dt.year}"
        return sort_date, readable_date
    except Exception:
        return os.path.basename(file_path), ""

def build_scribus_photobook():
    """
    Scans the selected folder, initializes a new Scribus document, 
    and generates pages for each image with a date overlay.
    """
    # --- CONFIGURATION (Default page layout in mm) ---
    target_width = 216.0   # mm
    target_height = 303.0  # mm
    
    supported_formats = ('.jpg', '.jpeg', '.png', '.webp')
    all_photos = []
    
    # Let the user pick their photo directory interactively
    scribus.statusMessage("Select your photo directory...")
    source_dir = scribus.fileDialog("Select Photo Folder", "Folders", "", isDir=True)
    
    if not source_dir or not os.path.exists(source_dir):
        scribus.messageBox("Cancelled", "No valid folder selected. Exiting script.", scribus.ICON_WARNING)
        return
        
    # Scan the selected directory
    for root, _, files in os.walk(source_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                full_path = os.path.join(root, file)
                sort_date, readable_date = get_photo_date_and_text(full_path)
                all_photos.append({
                    'path': full_path,
                    'sort_value': sort_date,
                    'date_text': readable_date
                })
                
    if not all_photos:
        scribus.messageBox("Error", f"No supported photos found in:\n{source_dir}", scribus.ICON_CRITICAL)
        return
        
    # Sort chronologically
    all_photos.sort(key=lambda x: x['sort_value'])
    
    # Initialize a new document in Scribus
    if not scribus.newDocument((target_width, target_height), (0, 0, 0, 0), scribus.PORTRAIT, 1, scribus.UNIT_MILLIMETERS, scribus.PAGE_1, 0, 1):
        scribus.messageBox("Error", "Failed to create a new document.", scribus.ICON_CRITICAL)
        return
        
    scribus.setUnit(scribus.UNIT_MILLIMETERS)
    scribus.statusMessage("Building photo book...")
    
    # Try to register a background color banner for readability
    try:
        scribus.defineColor("DarkBackground", 0, 0, 0, 180)
    except Exception:
        pass

    # Build the pages
    for index, photo in enumerate(all_photos, start=1):
        if index > 1:
            scribus.newPage(-1)
            scribus.gotoPage(index)
            
        try:
            # 1. Create a full bleed Image Frame spanning the whole page
            pic_frame = scribus.createImage(0, 0, target_width, target_height)
            
            # 2. Load the image into the frame
            scribus.loadImage(photo['path'], pic_frame)
            
            # 3. Automatically scale the image proportional to the frame size
            scribus.setScaleImageToFrame(True, True, pic_frame)
            
            # 4. Optional: Create a subtle background banner box for the text
            try:
                bg_banner = scribus.createRect(15, 273, 186, 12)
                scribus.setFillColor("Black", bg_banner)
                scribus.setLineColor("None", bg_banner)
            except Exception:
                pass

            # 5. Create a text frame for the date overlay
            txt_frame = scribus.createText(15, 274, 186, 10)
            scribus.insertText(photo['date_text'], 0, txt_frame)
            
            # Center text alignment and apply white color styling
            scribus.setAlignment(scribus.ALIGN_CENTERED, txt_frame)
            scribus.setTextColor("White", txt_frame)
            
            try:
                scribus.setFontSize(14, txt_frame)
            except Exception:
                pass
                
            print(f"[{index}/{len(all_photos)}] Page successfully added.")
        except Exception as e:
            print(f"Error handling image {index}: {str(e)}")
            
    scribus.docChanged(True)
    scribus.messageBox("Success!", f"Your photo book containing {len(all_photos)} pages has been generated successfully!", scribus.ICON_INFORMATION)

if __name__ == '__main__':
    # Gefixt: De aanroep is nu correct gekoppeld aan de Engelstalige functie
    build_scribus_photobook()