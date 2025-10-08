import requests

def test_homepage():
    """Test if Flask app is responding at all."""
    try:
        print("Testing Flask app homepage...")
        resp = requests.get('http://127.0.0.1:5000/')
        print(f"Homepage Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            print("✅ Flask app is running!")
            return True
        else:
            print(f"❌ Flask app returned status: {resp.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Cannot connect to Flask app: {e}")
        return False

if __name__ == "__main__":
    test_homepage()