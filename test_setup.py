"""
Simple test to verify the Sahayak setup
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all main modules can be imported"""
    try:
        from app.core.config import settings
        print("✓ Core config imported successfully")
        
        from app.services.language_service import LanguageService
        print("✓ Language service imported successfully")
        
        from app.services.ai_service import AIService
        print("✓ AI service imported successfully")
        
        from app.api.content import router
        print("✓ Content API imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_language_service():
    """Test language service functionality"""
    try:
        from app.services.language_service import LanguageService
        
        service = LanguageService()
        
        # Test supported languages
        languages = service.get_supported_languages()
        assert len(languages) > 0
        print(f"✓ Language service supports {len(languages)} languages")
        
        # Test language detection
        detected = service.detect_language("Hello world")
        print(f"✓ Language detection works: '{detected}'")
        
        # Test regional context
        context = service.get_regional_context("hi")
        assert "festivals" in context
        print("✓ Regional context retrieval works")
        
        return True
    except Exception as e:
        print(f"✗ Language service test failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    try:
        from app.core.config import settings
        
        print(f"✓ App name: {settings.APP_NAME}")
        print(f"✓ Debug mode: {settings.DEBUG}")
        print(f"✓ Default language: {settings.DEFAULT_LANGUAGE}")
        print(f"✓ Supported languages: {len(settings.SUPPORTED_LANGUAGES)}")
        
        return True
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Sahayak AI Teaching Assistant Setup\n")
    
    tests = [
        ("Import Tests", test_imports),
        ("Configuration Tests", test_config),
        ("Language Service Tests", test_language_service),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}:")
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Sahayak is ready to run.")
        print("\nNext steps:")
        print("1. Add your Google Gemini API key to .env file")
        print("2. Run: python main.py")
        print("3. Open http://localhost:8000 in your browser")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
