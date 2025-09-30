#!/usr/bin/env python3
"""
Test script for the AgentCore Meal Planner Agent
"""
import json
import requests
import time

def test_local_agent():
    """Test the agent running locally"""
    print("🧪 Testing AgentCore Meal Planner Agent Locally")
    print("=" * 50)
    
    base_url = "http://localhost:8080"
    
    test_cases = [
        {
            "name": "Basic Chat",
            "payload": {"prompt": "Hello! What can you help me with?"},
            "expected_type": "chat"
        },
        {
            "name": "Meal Plan Generation",
            "payload": {
                "type": "meal_plan",
                "preferences": {
                    "dietary": "vegetarian",
                    "calories": 2000
                }
            },
            "expected_type": "meal_plan"
        },
        {
            "name": "Nutrition Calculation",
            "payload": {
                "type": "nutrition",
                "meals": ["Oatmeal with berries", "Grilled chicken salad"]
            },
            "expected_type": "nutrition"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {test_case['name']}")
        print("-" * 30)
        
        try:
            response = requests.post(
                f"{base_url}/invocations",
                headers={"Content-Type": "application/json"},
                json=test_case["payload"],
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success: {test_case['name']}")
                print(f"Response type: {result.get('type', 'unknown')}")
                print(f"Result preview: {str(result.get('result', ''))[:100]}...")
                
                if result.get('type') == test_case['expected_type']:
                    print("✅ Response type matches expected")
                else:
                    print(f"⚠️ Expected {test_case['expected_type']}, got {result.get('type')}")
            else:
                print(f"❌ Failed: {test_case['name']}")
                print(f"Status: {response.status_code}")
                print(f"Error: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ Connection failed: Is the agent running on {base_url}?")
            print("Start the agent with: python meal_planner_agent.py")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🏁 Local testing completed!")

def test_deployed_agent():
    """Test the deployed AgentCore agent using agentcore CLI"""
    print("\n🚀 Testing Deployed AgentCore Agent")
    print("=" * 50)
    
    import subprocess
    
    test_prompts = [
        '{"prompt": "Create a healthy meal plan for weight loss"}',
        '{"type": "meal_plan", "preferences": {"dietary": "keto"}}',
        '{"prompt": "What are some high-protein breakfast options?"}'
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n{i}. Testing deployed agent...")
        print(f"Prompt: {prompt}")
        
        try:
            result = subprocess.run(
                f"agentcore invoke '{prompt}'",
                shell=True,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print("✅ Deployed agent responded successfully")
                print(f"Response: {result.stdout[:200]}...")
            else:
                print("❌ Deployed agent test failed")
                print(f"Error: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print("⏰ Request timed out")
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    print("🍽️ AgentCore Meal Planner - Test Suite")
    print("=" * 60)
    
    # Test local agent first
    test_local_agent()
    
    # Ask if user wants to test deployed agent
    response = input("\n🤔 Test deployed AgentCore agent? (y/n): ").lower()
    if response == 'y':
        test_deployed_agent()
    
    print("\n🎉 All tests completed!")