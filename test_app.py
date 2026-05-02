#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    print("Testing imports...")
    try:
        from llm_api import get_llm, LLMConfig, OpenAICompatibleLLM
        print("✓ llm_api imports successful")
    except Exception as e:
        print(f"✗ llm_api import failed: {e}")
        return False

    try:
        from config import Config
        print("✓ config imports successful")
    except Exception as e:
        print(f"✗ config import failed: {e}")
        return False

    try:
        from advanced_rag import AdvancedRAGChain
        print("✓ advanced_rag imports successful")
    except Exception as e:
        print(f"✗ advanced_rag import failed: {e}")
        return False

    try:
        from literature_workflow import LiteratureSearchWorkflow
        print("✓ literature_workflow imports successful")
    except Exception as e:
        print(f"✗ literature_workflow import failed: {e}")
        return False

    try:
        from document_processor import DocumentProcessor
        print("✓ document_processor imports successful")
    except Exception as e:
        print(f"✗ document_processor import failed: {e}")
        return False

    try:
        from web_search import WebSearch
        print("✓ web_search imports successful")
    except Exception as e:
        print(f"✗ web_search import failed: {e}")
        return False

    try:
        from citation_checker import CitationChecker
        print("✓ citation_checker imports successful")
    except Exception as e:
        print(f"✗ citation_checker import failed: {e}")
        return False

    try:
        from literature_downloader import LiteratureDownloader
        print("✓ literature_downloader imports successful")
    except Exception as e:
        print(f"✗ literature_downloader import failed: {e}")
        return False

    return True


def test_config():
    print("\nTesting config...")
    try:
        from config import Config

        print(f"API_BASE_URL: {Config.API_BASE_URL}")
        print(f"API_MODEL: {Config.API_MODEL}")
        print(f"API_TYPE: {Config.API_TYPE}")
        print(f"MAX_NEW_TOKENS: {Config.MAX_NEW_TOKENS}")
        print(f"TEMPERATURE: {Config.TEMPERATURE}")
        print("✓ Config loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False


def test_llm_api():
    print("\nTesting LLM API...")
    try:
        from llm_api import get_llm, LLMConfig

        llm = get_llm(
            api_type="openai",
            model_name="gpt-4o-mini",
            api_base_url="https://api.openai.com/v1",
            temperature=0.1,
            max_tokens=100
        )
        print(f"✓ LLM created: {type(llm).__name__}")
        return True
    except Exception as e:
        print(f"✗ LLM creation failed: {e}")
        return False


def test_api_without_key():
    print("\nTesting API call (without real API key)...")
    try:
        from llm_api import get_llm

        llm = get_llm()
        print(f"LLM type: {type(llm).__name__}")
        print(f"Model name: {llm.model_name}")
        print("Note: Actual API call will fail without valid API key")
        print("✓ API configuration is correct")
        return True
    except Exception as e:
        print(f"✗ API configuration failed: {e}")
        return False


def main():
    print("=" * 60)
    print("Article Search System - Test Suite")
    print("=" * 60)

    tests = [
        test_imports,
        test_config,
        test_llm_api,
        test_api_without_key,
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            results.append(False)

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(1 for r in results if r)
    total = len(results)

    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("\n✓ All tests passed!")
        print("\nTo run the application:")
        print("  1. Copy .env.example to .env and configure your API key")
        print("  2. Run: streamlit run app.py")
        return 0
    else:
        print("\n✗ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
