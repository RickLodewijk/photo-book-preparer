# Photo Book Automation Toolkit

A collection of Python utility scripts designed to automate the painful parts of creating custom, portrait-oriented photo books. This toolkit helps you sort photos chronologically (handling both camera EXIF data and messenger filename formats like WhatsApp), automatically rotate or crop layout orientations, compress images to keep file sizes manageable, and generate ready-to-use print assets.

## Core Features
- **Smart Date Parsing**: Extracts creation dates via metadata (EXIF) or structural filename patterns (`YYYYMMDD` exports).
- **Automation Integrations**: Generate files natively for layout software like Scribus or presentation tools like PowerPoint.
- **Auto-Orientation**: Automatically detects landscape photos and alters them (rotates or crops) to fit uniform portrait specifications.
- **Anonymized Processing**: Completely stripped of local hardcoded paths—fully customizable via command-line arguments.

---

## Repository Structure

The toolkit consists of three independent scripts depending on your desired output workflow:

1. **`photo_prep.py`**: Scans a directory, renames files sequentially (`photo_001.jpg`), rotates landscape photos, and generates a `.txt` manifest of dates.
2. **`scribus_photobook_generator.py`**: An internal automation script meant to be executed *inside* Scribus to programmatically build a multi-page document with structured date overlays.
3. **`pptx_photobook_generator.py`**: Compresses images using high-quality Lanczos interpolation, isolates undated photos to a validation folder, and compiles everything into a lightweight portrait `.pptx` presentation.

---

## Installation & Setup

### Prerequisites
Make sure you have Python 3.x installed on your machine. 

### Dependencies
Install the required image processing and presentation libraries using `pip`:

```bash
pip install Pillow python-pptx
