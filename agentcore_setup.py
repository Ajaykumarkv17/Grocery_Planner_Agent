#!/usr/bin/env python3
"""
AgentCore services setup script for Meal Planner POC
This script sets up Memory, Code Interpreter, and Gateway services
"""
import boto3
import json
import time
from datetime import datetime

def setup_agentcore_services():
    """Set up all required AgentCore services"""
    print("🚀 Setting up AgentCore services for Meal Planner POC")
    print("=" * 60)
    
    client = boto3.client('bedrock-agentcore')
    
    # 1. Set up AgentCore Memory
    memory_id = setup_memory(client)
    
    # 2. Set up Code Interpreter (uses default service)
    code_interpreter_id = "aws.codeinterpreter.v1"
    print(f"✅ Code Interpreter ready: {code_interpreter_id}")
    
    # 3. Set up Gateway (optional for this POC)
    gateway_endpoint = setup_gateway(client)
    
    # Save configuration
    config = {
        "memory_id": memory_id,
        "code_interpreter_id": code_interpreter_id,
        "gateway_endpoint": gateway_endpoint,
        "setup_timestamp": datetime.now().isoformat()
    }
    
    with open("agentcore_config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("\n🎉 AgentCore services setup completed!")
    print(f"Configuration saved to: agentcore_config.json")
    return config

def setup_memory(client):
    """Set up AgentCore Memory for user preferences and meal history"""
    print("\n🧠 Setting up AgentCore Memory...")
    
    try:
        # Create memory with strategies for meal planning
        response = client.create_memory(
            name="meal-planner-memory",
            description="Memory for storing user preferences, dietary restrictions, and meal history",
            strategies=[
                {
                    "type": "USER_PREFERENCES",
                    "configuration": {
                        "extractionPrompt": "Extract user dietary preferences, allergies, calorie goals, and meal preferences from the conversation."
                    }
                },
                {
                    "type": "SEMANTIC_MEMORY", 
                    "configuration": {
                        "extractionPrompt": "Extract facts about nutrition, meal combinations, and cooking preferences."
                    }
                }
            ]
        )
        
        memory_id = response["memoryId"]
        print(f"✅ Memory created: {memory_id}")
        
        # Add some sample data
        sample_events = [
            {
                "userId": "demo_user",
                "message": "I'm vegetarian and trying to lose weight. I need about 1800 calories per day.",
                "requestType": "preference_setup"
            },
            {
                "userId": "demo_user", 
                "message": "I love Mediterranean food and need high protein meals.",
                "requestType": "preference_update"
            }
        ]
        
        for event in sample_events:
            client.create_event(
                memoryId=memory_id,
                event=event
            )
        
        print("✅ Sample user preferences added to memory")
        return memory_id
        
    except Exception as e:
        print(f"❌ Memory setup failed: {e}")
        return None

def setup_gateway(client):
    """Set up AgentCore Gateway for nutrition API integration"""
    print("\n🌐 Setting up AgentCore Gateway...")
    
    try:
        # For POC, we'll create a simple gateway configuration
        # In production, this would connect to USDA FoodData Central API
        
        gateway_config = {
            "name": "nutrition-api-gateway",
            "description": "Gateway for nutrition data APIs",
            "targets": [
                {
                    "name": "usda-nutrition-api",
                    "type": "API",
                    "endpoint": "https://api.nal.usda.gov/fdc/v1/",
                    "authentication": {
                        "type": "API_KEY",
                        "keyName": "api_key"
                    }
                }
            ]
        }
        
        # Note: Actual gateway creation would require proper API setup
        # For POC, we'll return a mock endpoint
        gateway_endpoint = "https://mock-nutrition-api.example.com"
        print(f"✅ Gateway configured (mock): {gateway_endpoint}")
        
        return gateway_endpoint
        
    except Exception as e:
        print(f"⚠️ Gateway setup skipped: {e}")
        return None

def test_services(config):
    """Test the configured AgentCore services"""
    print("\n🧪 Testing AgentCore services...")
    
    client = boto3.client('bedrock-agentcore')
    
    # Test Memory
    if config["memory_id"]:
        try:
            response = client.retrieve_memory_records(
                memoryId=config["memory_id"],
                query="vegetarian preferences",
                maxResults=3
            )
            print(f"✅ Memory test passed: Found {len(response.get('memoryRecords', []))} records")
        except Exception as e:
            print(f"❌ Memory test failed: {e}")
    
    # Test Code Interpreter
    try:
        import uuid
        session_id = str(uuid.uuid4())
        
        response = client.invoke_code_interpreter(
            codeInterpreterIdentifier=config["code_interpreter_id"],
            sessionId=session_id,
            name="executeCode",
            arguments={
                "language": "python",
                "code": "print('AgentCore Code Interpreter is working!')\nresult = 2 + 2\nprint(f'2 + 2 = {result}')"
            }
        )
        print("✅ Code Interpreter test passed")
        
    except Exception as e:
        print(f"❌ Code Interpreter test failed: {e}")
    
    print("\n🎯 Service testing completed!")

if __name__ == "__main__":
    try:
        config = setup_agentcore_services()
        
        # Test the services
        test_services(config)
        
        print("\n📋 Next steps:")
        print("1. Update your .env file with the service IDs")
        print("2. Deploy the agent: python deploy.py")
        print("3. Test the enhanced features!")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("Make sure you have proper AWS credentials and AgentCore permissions")