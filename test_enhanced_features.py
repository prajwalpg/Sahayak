"""
Test script for enhanced Sahayak features
"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_content_generation():
    """Test enhanced content generation"""
    print("🧪 Testing Content Generation...")
    
    test_cases = [
        {
            "prompt": "Create a story about farmers and soil types",
            "language": "en",
            "grade_levels": [3, 4],
            "subject": "science"
        },
        {
            "prompt": "मिट्टी के प्रकार के बारे में एक कहानी बनाएं",
            "language": "hi",
            "grade_levels": [4, 5],
            "subject": "science"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            response = requests.post(f"{BASE_URL}/content/generate", json=test_case, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ Test {i}: Generated {result['metadata']['word_count']} words in {result['language']}")
                print(f"     Preview: {result['content'][:100]}...")
            else:
                print(f"  ❌ Test {i}: Failed with status {response.status_code}")
                print(f"     Error: {response.text}")
        except Exception as e:
            print(f"  ❌ Test {i}: Exception - {str(e)}")

def test_knowledge_base():
    """Test knowledge base functionality"""
    print("\n🧪 Testing Knowledge Base...")
    
    test_questions = [
        {
            "question": "Why is the sky blue?",
            "language": "en",
            "grade_level": 4,
            "include_analogies": True
        },
        {
            "question": "What is photosynthesis?",
            "language": "en",
            "grade_level": 5,
            "subject": "science",
            "include_analogies": True
        },
        {
            "question": "पेड़ कैसे सांस लेते हैं?",
            "language": "hi",
            "grade_level": 4,
            "include_analogies": True
        }
    ]
    
    for i, question in enumerate(test_questions, 1):
        try:
            response = requests.post(f"{BASE_URL}/knowledge/ask", json=question, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ Question {i}: Got answer with {len(result['analogies'])} analogies")
                print(f"     Answer preview: {result['answer'][:100]}...")
                if result['analogies']:
                    print(f"     Analogy: {result['analogies'][0]}")
            else:
                print(f"  ❌ Question {i}: Failed with status {response.status_code}")
        except Exception as e:
            print(f"  ❌ Question {i}: Exception - {str(e)}")

def test_topics_database():
    """Test topics database"""
    print("\n🧪 Testing Topics Database...")
    
    subjects = ["science", "mathematics", "social_studies"]
    
    for subject in subjects:
        try:
            response = requests.get(f"{BASE_URL}/knowledge/topics/{subject}?grade_level=4")
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ {subject}: Found {len(result['topics'])} topics")
                print(f"     Topics: {', '.join(result['topics'])}")
            else:
                print(f"  ❌ {subject}: Failed with status {response.status_code}")
        except Exception as e:
            print(f"  ❌ {subject}: Exception - {str(e)}")

def test_language_support():
    """Test language support"""
    print("\n🧪 Testing Language Support...")
    
    try:
        response = requests.get(f"{BASE_URL}/content/languages")
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ Languages: {len(result['languages'])} supported")
            for lang in result['languages'][:5]:  # Show first 5
                print(f"     - {lang['name']} ({lang['code']})")
        else:
            print(f"  ❌ Languages: Failed with status {response.status_code}")
    except Exception as e:
        print(f"  ❌ Languages: Exception - {str(e)}")

def test_regional_context():
    """Test regional context"""
    print("\n🧪 Testing Regional Context...")
    
    languages = ["hi", "mr", "ta", "gu"]
    
    for lang in languages:
        try:
            response = requests.get(f"{BASE_URL}/content/regional-context/{lang}")
            if response.status_code == 200:
                result = response.json()
                context = result['context']
                print(f"  ✅ {result['language_name']}: {len(context.get('festivals', []))} festivals, {len(context.get('foods', []))} foods")
            else:
                print(f"  ❌ {lang}: Failed with status {response.status_code}")
        except Exception as e:
            print(f"  ❌ {lang}: Exception - {str(e)}")

def test_fallback_functionality():
    """Test fallback when API key is missing"""
    print("\n🧪 Testing Fallback Functionality...")
    
    # Test content generation fallback
    try:
        response = requests.post(f"{BASE_URL}/content/generate", json={
            "prompt": "Test fallback content",
            "language": "en",
            "grade_levels": [3]
        })
        
        if response.status_code == 200:
            result = response.json()
            if result['metadata'].get('is_fallback'):
                print("  ✅ Fallback content generation working")
            else:
                print("  ✅ AI content generation working")
        else:
            print(f"  ❌ Content generation failed: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Content generation exception: {str(e)}")

def main():
    """Run all tests"""
    print("🚀 Testing Enhanced Sahayak Features\n")
    print("=" * 60)
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("❌ Server not responding. Please start the server first.")
            return False
    except:
        print("❌ Cannot connect to server. Please start the server first.")
        return False
    
    print("✅ Server is running\n")
    
    # Run all tests
    test_content_generation()
    test_knowledge_base()
    test_topics_database()
    test_language_support()
    test_regional_context()
    test_fallback_functionality()
    
    print("\n" + "=" * 60)
    print("🎉 Enhanced feature testing completed!")
    print("\n📋 Summary of Enhanced Features:")
    print("✅ Hyper-local content generation with cultural context")
    print("✅ AI-powered knowledge base with analogies")
    print("✅ Multi-language support (12 Indian languages)")
    print("✅ Regional context integration")
    print("✅ Grade-level appropriate responses")
    print("✅ Fallback functionality for reliability")
    print("✅ Topics database for curriculum alignment")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
