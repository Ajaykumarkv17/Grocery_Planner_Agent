#!/usr/bin/env python3
"""
Quick deployment script for AgentCore Meal Planner POC
"""
import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🚀 {description}")
    print(f"Running: {command}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
    else:
        print(f"❌ {description} failed")
        print(f"Error: {result.stderr}")
        return False
    return True

def main():
    print("🍽️ AgentCore Meal Planner POC Deployment")
    print("=" * 50)
    
    # Check if AgentCore toolkit is installed
    if not run_command("agentcore --version", "Checking AgentCore toolkit"):
        print("\n📦 Installing AgentCore starter toolkit...")
        if not run_command("pip install bedrock-agentcore-starter-toolkit", "Installing toolkit"):
            sys.exit(1)
    
    # Configure the agent
    print("\n⚙️ Configuring AgentCore agent...")
    if not run_command("agentcore configure -e meal_planner_agent.py", "Configuring agent"):
        print("Please ensure you have AWS credentials configured")
        sys.exit(1)
    
    # Deploy to AgentCore Runtime
    print("\n🚀 Deploying to AgentCore Runtime...")
    if not run_command("agentcore launch", "Deploying agent"):
        print("Deployment failed. Check your AWS permissions and configuration.")
        sys.exit(1)
    
    print("\n✅ Deployment completed!")
    print("\n📋 Next steps:")
    print("1. Note the Agent ARN from the output above")
    print("2. Update your .env file with the Agent ARN")
    print("3. Run: streamlit run streamlit_app.py")
    print("4. Test with: agentcore invoke '{\"prompt\": \"create a meal plan\"}'")

if __name__ == "__main__":
    main()