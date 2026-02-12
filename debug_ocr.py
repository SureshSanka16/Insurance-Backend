"""
Debug OCR Extraction
Test what text is actually being extracted from images
"""

from PIL import Image
import io

def test_ocr_extraction():
    """Test OCR on an image and show what's extracted"""
    print("="*70)
    print("OCR EXTRACTION DEBUGGER")
    print("="*70)
    
    try:
        from ocr.trocr_extractor import TrOCRExtractor
        
        # Initialize
        print("\nInitializing TR-OCR...")
        extractor = TrOCRExtractor()
        print("✓ TR-OCR loaded")
        
        # Test with a simple text image first
        print("\n" + "="*70)
        print("TEST 1: Creating a simple test image with text")
        print("="*70)
        
        # Create a simple test image with text
        from PIL import Image, ImageDraw, ImageFont
        
        # Create white background image
        img = Image.new('RGB', (800, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add some text
        text = "HEALTH INSURANCE CLAIM FORM\nPolicy Number: IL-778-21\nAmount: Rs. 85,000"
        
        try:
            # Try to use a font
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            # Fall back to default font
            font = ImageFont.load_default()
        
        draw.text((50, 50), text, fill='black', font=font)
        
        # Save test image
        img.save("test_ocr_image.png")
        print("✓ Created test image: test_ocr_image.png")
        
        # Extract text
        print("\nExtracting text from test image...")
        extracted_text = extractor.extract_text_from_image("test_ocr_image.png")
        
        print(f"\nExtracted {len(extracted_text)} characters:")
        print("-"*70)
        print(extracted_text)
        print("-"*70)
        
        if len(extracted_text) < 20:
            print("\n⚠ WARNING: Very few characters extracted!")
            print("This indicates TR-OCR may not be working properly for this image.")
        
        # Test with bytes (simulating API upload)
        print("\n" + "="*70)
        print("TEST 2: Extracting from bytes (simulating API upload)")
        print("="*70)
        
        with open("test_ocr_image.png", "rb") as f:
            img_bytes = f.read()
        
        extracted_from_bytes = extractor.extract_text_from_bytes(img_bytes)
        print(f"\nExtracted {len(extracted_from_bytes)} characters from bytes:")
        print("-"*70)
        print(extracted_from_bytes)
        print("-"*70)
        
    except ImportError as e:
        print(f"\n✗ OCR not available: {e}")
        print("\nInstall with: pip install transformers torch pillow")
    except Exception as e:
        import traceback
        print(f"\n✗ Error: {e}")
        traceback.print_exc()


def analyze_image_quality(image_path: str):
    """Analyze image quality for OCR"""
    print("\n" + "="*70)
    print("IMAGE QUALITY ANALYSIS")
    print("="*70)
    
    try:
        from PIL import Image
        
        img = Image.open(image_path)
        
        print(f"\nImage: {image_path}")
        print(f"Size: {img.size[0]}x{img.size[1]} pixels")
        print(f"Mode: {img.mode}")
        print(f"Format: {img.format}")
        
        # Quality recommendations
        width, height = img.size
        
        print("\n" + "-"*70)
        print("QUALITY ASSESSMENT")
        print("-"*70)
        
        if width < 800 or height < 600:
            print("⚠ Image resolution is low")
            print(f"  Current: {width}x{height}")
            print(f"  Recommended: At least 1200x900 or 300+ DPI")
        else:
            print("✓ Image resolution is good")
        
        if img.mode != 'RGB':
            print("⚠ Image mode is not RGB")
            print(f"  Current: {img.mode}")
            print(f"  Converting to RGB may help")
        else:
            print("✓ Image mode is RGB")
        
        # Check if image is too small in file size
        import os
        file_size = os.path.getsize(image_path) / 1024  # KB
        print(f"\nFile size: {file_size:.2f} KB")
        
        if file_size < 50:
            print("⚠ File size is very small - may be low quality")
        
    except Exception as e:
        print(f"\n✗ Error analyzing image: {e}")


def provide_recommendations():
    """Provide recommendations for better OCR results"""
    print("\n" + "="*70)
    print("RECOMMENDATIONS FOR BETTER OCR RESULTS")
    print("="*70)
    
    print("""
1. IMAGE QUALITY
   - Use high resolution: 1200x900 or higher
   - Use 300 DPI or higher for scanned documents
   - Avoid blurry or low-quality phone photos

2. IMAGE FORMAT
   - Preferred: PNG, JPEG, TIFF
   - Avoid: Heavily compressed JPEGs
   - Avoid: Screenshots from low-res displays

3. DOCUMENT PREPARATION
   - Ensure good lighting (no shadows)
   - Place document on flat surface
   - Capture entire document in frame
   - Avoid skew/rotation
   - Use high contrast (dark text on light background)

4. TEXT CLARITY
   - Clear, readable fonts
   - No handwritten text (TR-OCR is for printed text)
   - No watermarks or background patterns
   - Good spacing between lines

5. FOR TESTING
   - Use a sample claim form template
   - Type text in Word, export as PDF, then convert to image
   - Or use a real claim form scanned at 300+ DPI

6. ALTERNATIVE
   - If TR-OCR doesn't work well, try:
     ocr_method="easyocr" in the API request
""")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║           OCR EXTRACTION DEBUGGER & QUALITY CHECKER               ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    # Run tests
    test_ocr_extraction()
    
    # Analyze test image
    try:
        analyze_image_quality("test_ocr_image.png")
    except:
        pass
    
    # Provide recommendations
    provide_recommendations()
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("""
1. Check test_ocr_image.png to see if TR-OCR works at all
2. If it works, your uploaded image may be poor quality
3. Try uploading a clearer, high-resolution claim form
4. Use the recommendations above to prepare better images
5. Consider using EasyOCR: ocr_method="easyocr"
""")
