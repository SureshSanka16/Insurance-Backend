"""
System Setup Verification Script
Checks if all components are properly installed and configured
"""

import sys
from pathlib import Path


def check_python_version():
    """Check Python version"""
    print("\n" + "="*70)
    print("CHECKING PYTHON VERSION")
    print("="*70)
    
    version = sys.version_info
    print(f"\nPython Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 8:
        print("✓ Python version is compatible")
        return True
    else:
        print("✗ Python 3.8+ required")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("\n" + "="*70)
    print("CHECKING DEPENDENCIES")
    print("="*70)
    
    required = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'sklearn': 'Scikit-learn',
        'xgboost': 'XGBoost',
        'langchain': 'LangChain',
        'langgraph': 'LangGraph',
        'faiss': 'FAISS',
        'sentence_transformers': 'Sentence Transformers',
        'transformers': 'Transformers (OCR)',
        'torch': 'PyTorch (OCR)',
        'PIL': 'Pillow (OCR)',
    }
    
    missing = []
    installed = []
    
    for module, name in required.items():
        try:
            __import__(module)
            print(f"✓ {name}")
            installed.append(name)
        except ImportError:
            print(f"✗ {name} - NOT INSTALLED")
            missing.append(name)
    
    print(f"\nInstalled: {len(installed)}/{len(required)}")
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        print("\nInstall with: pip install -r requirements.txt")
        return False
    
    return True


def check_models():
    """Check if ML models are trained"""
    print("\n" + "="*70)
    print("CHECKING ML MODELS")
    print("="*70)
    
    models = {
        'models/fraud_model.pkl': 'Fraud Detection Model',
        'models/anomaly_model.pkl': 'Anomaly Detection Model',
        'models/policy_faiss.index': 'Policy RAG Index'
    }
    
    missing = []
    
    for path, name in models.items():
        if Path(path).exists():
            print(f"✓ {name}")
        else:
            print(f"✗ {name} - NOT FOUND")
            missing.append(name)
    
    if missing:
        print("\nMissing models - Run training scripts:")
        if 'Fraud Detection Model' in missing:
            print("  python models/train_fraud_model.py")
        if 'Anomaly Detection Model' in missing:
            print("  python models/train_anomaly_model.py")
        if 'Policy RAG Index' in missing:
            print("  python src/rag_engine.py")
        return False
    
    return True


def check_config_files():
    """Check if configuration files exist"""
    print("\n" + "="*70)
    print("CHECKING CONFIGURATION FILES")
    print("="*70)
    
    configs = {
        'config/policy.json': 'Policy Configuration',
        'config/policy_clauses.txt': 'Policy Clauses',
        'data/fraud_dataset.csv': 'Fraud Dataset'
    }
    
    missing = []
    
    for path, name in configs.items():
        if Path(path).exists():
            print(f"✓ {name}")
        else:
            print(f"✗ {name} - NOT FOUND")
            missing.append(name)
    
    if missing:
        if 'Fraud Dataset' in missing:
            print("\nGenerate dataset: python data/generate_fraud_dataset.py")
        return False
    
    return True


def check_ocr_components():
    """Check OCR components"""
    print("\n" + "="*70)
    print("CHECKING OCR COMPONENTS")
    print("="*70)
    
    try:
        from ocr.trocr_extractor import TrOCRExtractor
        print("✓ TR-OCR Extractor module")
        
        from ocr.text_parser import ClaimTextParser
        print("✓ Text Parser module")
        
        from ocr.claim_processor import OCRClaimProcessor
        print("✓ OCR Claim Processor module")
        
        # Try to load TR-OCR model
        print("\nChecking TR-OCR model...")
        try:
            from transformers import TrOCRProcessor
            processor = TrOCRProcessor.from_pretrained('microsoft/trocr-base-printed')
            print("✓ TR-OCR model loaded")
        except Exception as e:
            print(f"⚠ TR-OCR model not downloaded yet")
            print(f"  First run will download ~1.5GB model")
        
        return True
        
    except ImportError as e:
        print(f"✗ OCR components not available: {e}")
        print("\nInstall OCR dependencies:")
        print("  pip install transformers torch pillow easyocr")
        return False


def check_directory_structure():
    """Check directory structure"""
    print("\n" + "="*70)
    print("CHECKING DIRECTORY STRUCTURE")
    print("="*70)
    
    dirs = [
        'config',
        'data',
        'models',
        'src',
        'ocr',
        'sample_claims'
    ]
    
    missing = []
    
    for dir_name in dirs:
        if Path(dir_name).exists():
            print(f"✓ {dir_name}/")
        else:
            print(f"✗ {dir_name}/ - NOT FOUND")
            missing.append(dir_name)
    
    # Check for test images directory
    test_images = Path('data/test_images')
    if test_images.exists():
        print(f"✓ data/test_images/")
    else:
        print(f"⚠ data/test_images/ - NOT FOUND (optional)")
        print("  Create with: mkdir data/test_images")
    
    return len(missing) == 0


def test_imports():
    """Test if key modules can be imported"""
    print("\n" + "="*70)
    print("TESTING MODULE IMPORTS")
    print("="*70)
    
    modules = [
        ('src.agent', 'ClaimsAgent'),
        ('src.fraud_detector', 'FraudDetector'),
        ('src.coverage_validator', 'CoverageValidator'),
        ('src.rag_engine', 'RAGEngine'),
        ('ocr.trocr_extractor', 'TrOCRExtractor'),
        ('ocr.text_parser', 'ClaimTextParser'),
        ('ocr.claim_processor', 'OCRClaimProcessor')
    ]
    
    failed = []
    
    for module_name, class_name in modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"✓ {module_name}.{class_name}")
        except Exception as e:
            print(f"✗ {module_name}.{class_name} - {e}")
            failed.append(f"{module_name}.{class_name}")
    
    return len(failed) == 0


def test_api():
    """Test if API can start"""
    print("\n" + "="*70)
    print("TESTING API")
    print("="*70)
    
    try:
        import requests
        
        # Try to connect to running API
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                print("✓ API is running at http://localhost:8000")
                print(f"  Status: {response.json()}")
                return True
            else:
                print(f"⚠ API responded with status {response.status_code}")
                return False
        except requests.exceptions.RequestException:
            print("⚠ API is not running")
            print("  Start with: python app.py")
            return False
            
    except ImportError:
        print("✗ requests package not installed")
        return False


def run_verification():
    """Run complete verification"""
    print("\n" + "="*70)
    print("HEALTH INSURANCE CLAIMS PROCESSING SYSTEM")
    print("SETUP VERIFICATION")
    print("="*70)
    
    checks = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'ML Models': check_models(),
        'Config Files': check_config_files(),
        'OCR Components': check_ocr_components(),
        'Directory Structure': check_directory_structure(),
        'Module Imports': test_imports(),
        'API Status': test_api()
    }
    
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    passed = sum(checks.values())
    total = len(checks)
    
    print(f"\nPassed: {passed}/{total}")
    
    for check, status in checks.items():
        symbol = "✓" if status else "✗"
        print(f"{symbol} {check}")
    
    print("\n" + "="*70)
    
    if passed == total:
        print("✅ ALL CHECKS PASSED - SYSTEM READY!")
        print("="*70)
        print("\nYou can now:")
        print("1. Start API: python app.py")
        print("2. Test OCR: python test_ocr_pipeline.py")
        print("3. Run examples: python ocr_examples.py")
        print("4. Submit claims: curl -X POST http://localhost:8000/submit-claim-ocr ...")
        return True
    else:
        print("⚠ SOME CHECKS FAILED")
        print("="*70)
        print("\nPlease fix the issues above before proceeding")
        print("\nQuick Setup:")
        print("1. pip install -r requirements.txt")
        print("2. python data/generate_fraud_dataset.py")
        print("3. python models/train_fraud_model.py")
        print("4. python models/train_anomaly_model.py")
        print("5. python verify_setup.py  # Run this again")
        return False


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
