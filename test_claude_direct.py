#!/usr/bin/env python3
"""Test Claude API directly to debug the HTTP 500 error"""

import os
import sys
import json
import logging
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_claude_direct():
    """Test Claude service directly"""
    try:
        from app.services.claude_service import get_claude_service
        
        print("🔍 Testing Claude API directly...")
        print(f"ANTHROPIC_API_KEY: {'✅ Set' if os.getenv('ANTHROPIC_API_KEY') else '❌ Not set'}")
        
        # Initialize Claude service
        claude_service = get_claude_service()
        print("✅ Claude service initialized successfully")
        
        # Test connection
        print("\n🧪 Testing Claude connection...")
        connection_result = claude_service.test_connection()
        
        if connection_result["success"]:
            print("✅ Claude connection test successful!")
            print(f"Model: {connection_result['model']}")
            print(f"Response: {connection_result['response']}")
            print(f"Usage: {connection_result['usage']}")
        else:
            print("❌ Claude connection test failed!")
            print(f"Error: {connection_result['error']}")
            print(f"Error type: {connection_result.get('error_type', 'Unknown')}")
            return False
        
        # Test performance analysis with mock data
        print("\n🔬 Testing Claude performance analysis...")
        mock_metrics = {
            "system_stats": {
                "success": True,
                "data": {
                    "content": [{
                        "text": json.dumps([{
                            "database_name": "MCASRAC2",
                            "database_size_pretty": "3566.87 GB", 
                            "uptime_pretty": "2 days 14:32:15"
                        }])
                    }]
                }
            },
            "database_stats": {
                "success": True,
                "data": {
                    "content": [{
                        "text": json.dumps([{
                            "active_connections": 139,
                            "cache_hit_ratio_percent": "98.5",
                            "committed_transactions": "1234567",
                            "rolled_back_transactions": "123"
                        }])
                    }]
                }
            }
        }
        
        question = "What are the current performance issues and recommendations for my Rac21 Oracle database?"
        
        analysis_result = claude_service.analyze_database_performance(question, mock_metrics)
        
        if analysis_result["success"]:
            print("✅ Claude performance analysis successful!")
            print(f"Question: {analysis_result['question']}")
            print(f"Analysis length: {len(analysis_result['analysis'])} characters")
            print(f"Model used: {analysis_result['model_used']}")
            print(f"Usage: {analysis_result['usage']}")
            print("\n📊 Analysis preview:")
            print(analysis_result['analysis'][:300] + "..." if len(analysis_result['analysis']) > 300 else analysis_result['analysis'])
        else:
            print("❌ Claude performance analysis failed!")
            print(f"Error: {analysis_result['error']}")
            print(f"Error type: {analysis_result.get('error_type', 'Unknown')}")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Claude direct test failed: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🤖 Claude API Direct Test")
    print("=" * 60)
    
    success = test_claude_direct()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All Claude tests passed!")
    else:
        print("❌ Claude tests failed!")
    print("=" * 60)