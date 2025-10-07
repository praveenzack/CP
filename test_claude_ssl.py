import os
import ssl
import httpx
from anthropic import Anthropic

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Loaded .env file")
except ImportError:
    print("⚠️  python-dotenv not installed. Install with: pip install python-dotenv")
    print("Or manually set ANTHROPIC_API_KEY environment variable")

def test_claude_ssl():
    """Test Claude with different SSL configurations"""
    
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("❌ ANTHROPIC_API_KEY not found")
        print("📝 Make sure your .env file contains:")
        print("   ANTHROPIC_API_KEY=your_api_key_here")
        print("\n🔍 Current environment variables:")
        for key in os.environ:
            if 'ANTHROPIC' in key.upper() or 'CLAUDE' in key.upper():
                print(f"   {key} = {os.environ[key][:10]}...")
        return
    
    print(f"🔑 API Key found: {api_key[:10]}...")
    print("🔍 Testing Claude SSL configurations...")
    
    # Test 1: Default configuration
    try:
        print("\n1️⃣ Testing default configuration...")
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print("✅ Default configuration works!")
        print(f"📤 Response: {response.content[0].text}")
        return
    except Exception as e:
        print(f"❌ Default failed: {str(e)[:200]}")
    
    # Test 2: Disable SSL verification
    try:
        print("\n2️⃣ Testing with SSL verification disabled...")
        custom_client = httpx.Client(verify=False)
        client = Anthropic(api_key=api_key, http_client=custom_client)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print("✅ SSL disabled configuration works!")
        print(f"📤 Response: {response.content[0].text}")
        print("⚠️  Remember to enable SSL in production!")
        print("💡 Add DISABLE_SSL_VERIFICATION=true to your .env file to use this in the app")
        return
    except Exception as e:
        print(f"❌ SSL disabled failed: {str(e)[:200]}")
    
    # Test 3: Custom SSL context
    try:
        print("\n3️⃣ Testing with custom SSL context...")
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        custom_client = httpx.Client(verify=ssl_context)
        client = Anthropic(api_key=api_key, http_client=custom_client)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print("✅ Custom SSL context works!")
        print(f"📤 Response: {response.content[0].text}")
        return
    except Exception as e:
        print(f"❌ Custom SSL failed: {str(e)[:200]}")
    
    print("\n❌ All SSL configurations failed. Check your network/proxy settings.")
    print("\n🔧 Troubleshooting steps:")
    print("1. Check if you're behind a corporate firewall/proxy")
    print("2. Try setting HTTP_PROXY and HTTPS_PROXY environment variables")
    print("3. Contact your IT department about SSL certificate issues")

if __name__ == "__main__":
    test_claude_ssl()