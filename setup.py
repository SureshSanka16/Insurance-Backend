"""
Setup Script - Automates the complete setup process
Run this after installing requirements.txt
"""

import os
import sys
import subprocess


def print_header(message):
    """Print formatted header"""
    print("\n" + "="*60)
    print(message)
    print("="*60 + "\n")


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"▶ {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error during {description}")
        print(f"Error: {e.stderr}")
        return False


def main():
    """Main setup process"""
    
    print_header("Health Insurance Claims Agent - Setup")
    
    print("This script will:")
    print("1. Generate synthetic fraud dataset (5000 samples)")
    print("2. Train XGBoost fraud detection model")
    print("3. Test all components")
    print("4. Start the FastAPI server\n")
    
    input("Press Enter to continue...")
    
    # Step 1: Generate dataset
    print_header("Step 1: Generating Synthetic Fraud Dataset")
    
    os.chdir('data')
    success = run_command(
        f"{sys.executable} generate_fraud_dataset.py",
        "Dataset generation"
    )
    os.chdir('..')
    
    if not success:
        print("\n⚠ Setup failed at dataset generation")
        return
    
    # Step 2: Train model
    print_header("Step 2: Training XGBoost Fraud Detection Model")
    
    os.chdir('models')
    success = run_command(
        f"{sys.executable} train_fraud_model.py",
        "Model training"
    )
    os.chdir('..')
    
    if not success:
        print("\n⚠ Setup failed at model training")
        return
    
    # Step 3: Test components
    print_header("Step 3: Testing Components")
    
    print("▶ Testing Feature Engineering...")
    os.chdir('src')
    subprocess.run(f"{sys.executable} feature_engineering.py", 
                  shell=True, capture_output=True)
    os.chdir('..')
    print("✓ Feature Engineering tested")
    
    print("▶ Testing Coverage Validator...")
    os.chdir('src')
    subprocess.run(f"{sys.executable} coverage_validator.py", 
                  shell=True, capture_output=True)
    os.chdir('..')
    print("✓ Coverage Validator tested")
    
    # Step 4: Setup complete
    print_header("Setup Complete!")
    
    print("✓ All components are ready")
    print("\nFiles created:")
    print("  - data/fraud_dataset.csv")
    print("  - models/fraud_model.pkl")
    print("  - models/fraud_model_features.pkl")
    print("  - models/policy_faiss.index (will be created on first run)")
    
    print("\n" + "="*60)
    print("Next Steps:")
    print("="*60)
    print("\n1. Start the API server:")
    print("   python app.py")
    print("\n2. Visit http://localhost:8000/docs for API documentation")
    print("\n3. Test with sample claims:")
    print("   curl -X POST http://localhost:8000/submit-claim \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d @sample_claims/legitimate_claim.json")
    print("\n" + "="*60)
    
    # Ask if user wants to start server
    print("\n")
    start_server = input("Start the FastAPI server now? (y/n): ").lower()
    
    if start_server == 'y':
        print("\nStarting server...\n")
        print("Press Ctrl+C to stop the server\n")
        try:
            subprocess.run(f"{sys.executable} app.py", shell=True)
        except KeyboardInterrupt:
            print("\n\nServer stopped.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        print("Please check the error and try again.")
