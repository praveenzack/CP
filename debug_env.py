import os

# Try to load .env
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ dotenv loaded successfully")
except ImportError:
    print("❌ python-dotenv not installed")

# Check for .env file
if os.path.exists('.env'):
    print("✅ .env file found")
    with open('.env', 'r') as f:
        lines = f.readlines()
    print(f"📄 .env file has {len(lines)} lines")
    for line in lines[:5]:  # Show first 5 lines
        if line.strip() and not line.startswith('#'):
            key = line.split('=')[0]
            print(f"   Found key: {key}")
else:
    print("❌ .env file not found")

# Check environment variables
print(f"\n🔍 Environment check:")
print(f"ANTHROPIC_API_KEY: {'✅ Set' if os.getenv('ANTHROPIC_API_KEY') else '❌ Not set'}")
print(f"DB_HOST: {os.getenv('DB_HOST', 'Not set')}")
print(f"DB_NAME: {os.getenv('DB_NAME', 'Not set')}")