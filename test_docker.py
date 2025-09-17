#!/usr/bin/env python3
"""
Test script to verify Docker setup is working correctly
"""

import requests
import time
import sys

def test_ollama():
    """Test if Ollama service is running and has LLaVA model"""
    try:
        # Test Ollama API
        response = requests.get("http://localhost:11434/api/tags", timeout=10)
        if response.status_code == 200:
            models = response.json().get('models', [])
            llava_models = [m for m in models if 'llava' in m.get('name', '').lower()]
            
            if llava_models:
                print("✅ Ollama is running with LLaVA model")
                print(f"   Available LLaVA models: {[m['name'] for m in llava_models]}")
                return True
            else:
                print("❌ Ollama is running but LLaVA model not found")
                print("   Run: ./setup_ollama.sh")
                return False
        else:
            print(f"❌ Ollama API returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama at localhost:11434")
        print("   Make sure Docker services are running: docker-compose up -d")
        return False
    except Exception as e:
        print(f"❌ Error testing Ollama: {e}")
        return False

def test_app():
    """Test if the multi-modal assistant app is running"""
    try:
        response = requests.get("http://localhost:5001/", timeout=10)
        if response.status_code == 200:
            print("✅ Multi-modal assistant app is running")
            return True
        else:
            print(f"❌ App returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to app at localhost:5001")
        print("   Make sure Docker services are running: docker-compose up -d")
        return False
    except Exception as e:
        print(f"❌ Error testing app: {e}")
        return False

def test_api_endpoints():
    """Test key API endpoints"""
    try:
        # Test threads endpoint
        response = requests.get("http://localhost:5001/api/threads", timeout=10)
        if response.status_code == 200:
            print("✅ API endpoints are working")
            return True
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Docker setup for Multi-Modal Assistant")
    print("=" * 50)
    
    tests = [
        ("Ollama Service", test_ollama),
        ("Application", test_app),
        ("API Endpoints", test_api_endpoints)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! Your Docker setup is working correctly.")
        print("   Access the app at: http://localhost:5001")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")
        print("   Try running: docker-compose logs")
        sys.exit(1)

if __name__ == "__main__":
    main()
