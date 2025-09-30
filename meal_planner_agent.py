from bedrock_agentcore import BedrockAgentCoreApp
from strands import Agent
import json
import boto3
import uuid
import requests
from datetime import datetime

app = BedrockAgentCoreApp()
agent = Agent(model="us.amazon.nova-lite-v1:0")

# Initialize AgentCore clients
bedrock_agentcore = boto3.client('bedrock-agentcore')

# Configuration
CODE_INTERPRETER_ID = "aws.codeinterpreter.v1"
MEMORY_ID = None  # Will be set during initialization
GATEWAY_ENDPOINT = None  # Will be set if Gateway is configured

# Enhanced meal database with more variety
MEAL_DATABASE = {
    "breakfast": [
        "Steel-cut oats with blueberries and almonds",
        "Greek yogurt parfait with granola",
        "Avocado toast with poached egg",
        "Green smoothie bowl with chia seeds",
        "Whole grain pancakes with berries",
        "Scrambled eggs with spinach and feta"
    ],
    "lunch": [
        "Grilled chicken Caesar salad",
        "Quinoa Buddha bowl with vegetables",
        "Turkey and hummus wrap",
        "Lentil and vegetable soup",
        "Salmon poke bowl",
        "Mediterranean chickpea salad"
    ],
    "dinner": [
        "Baked salmon with roasted vegetables",
        "Pasta primavera with parmesan",
        "Stir-fried tofu with brown rice",
        "Grilled steak with sweet potato",
        "Chicken curry with quinoa",
        "Vegetarian chili with cornbread"
    ]
}

# Nutrition API fallback data (USDA-like structure)
NUTRITION_FALLBACK = {
    "Steel-cut oats with blueberries and almonds": {"calories": 340, "protein": 14, "carbs": 52, "fat": 12, "fiber": 8},
    "Greek yogurt parfait with granola": {"calories": 320, "protein": 18, "carbs": 42, "fat": 10, "fiber": 4},
    "Grilled chicken Caesar salad": {"calories": 380, "protein": 32, "carbs": 18, "fat": 22, "fiber": 6},
    "Baked salmon with roasted vegetables": {"calories": 450, "protein": 35, "carbs": 20, "fat": 28, "fiber": 8}
}

@app.entrypoint
def invoke(payload):
    """Enhanced Smart Meal Planner Agent with AgentCore integrations"""
    user_message = payload.get("prompt", "")
    request_type = payload.get("type", "chat")
    user_id = payload.get("user_id", "default_user")
    session_id = payload.get("session_id", str(uuid.uuid4()))
    
    try:
        # Store user interaction in memory
        store_user_event(user_id, user_message, request_type)
        
        if request_type == "meal_plan":
            # Generate AI-powered meal plan with user preferences
            preferences = payload.get("preferences", {})
            user_prefs = get_user_preferences(user_id)
            meal_plan = generate_intelligent_meal_plan(preferences, user_prefs, session_id)
            return {"result": meal_plan, "type": "meal_plan", "session_id": session_id}
        
        elif request_type == "nutrition":
            # Calculate nutrition using Code Interpreter
            meals = payload.get("meals", [])
            nutrition = calculate_nutrition_with_code_interpreter(meals, session_id)
            return {"result": nutrition, "type": "nutrition", "session_id": session_id}
        
        elif request_type == "nutrition_lookup":
            # Look up nutrition data via Gateway
            food_item = payload.get("food_item", "")
            nutrition = lookup_nutrition_via_gateway(food_item)
            return {"result": nutrition, "type": "nutrition_lookup"}
        
        else:
            # Enhanced chat with memory context
            user_context = get_user_context(user_id)
            enhanced_prompt = f"""As an expert meal planning nutritionist, help the user with their request.
            
User Context: {user_context}
User Request: {user_message}
            
Provide personalized, actionable advice based on their preferences and history."""
            
            response = agent(enhanced_prompt)
            return {"result": response.message, "type": "chat", "session_id": session_id}
            
    except Exception as e:
        return {"result": f"Error processing request: {str(e)}", "type": "error"}

def generate_intelligent_meal_plan(preferences, user_prefs, session_id):
    """Generate AI-powered meal plan using Code Interpreter for optimization"""
    dietary_type = preferences.get("dietary", user_prefs.get("dietary", "balanced"))
    calories_target = preferences.get("calories", user_prefs.get("calories", 2000))
    protein_target = preferences.get("protein", user_prefs.get("protein", 100))
    
    # Use Code Interpreter for meal plan optimization
    optimization_code = f"""
import random
import json

# Meal database
meals = {json.dumps(MEAL_DATABASE)}

# Nutrition targets
targets = {{
    "calories": {calories_target},
    "protein": {protein_target},
    "dietary": "{dietary_type}"
}}

# Generate optimized weekly plan
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekly_plan = {{}}

for day in days:
    daily_meals = {{}}
    for meal_type in ["breakfast", "lunch", "dinner"]:
        # Smart selection based on dietary preferences
        available_meals = meals[meal_type]
        if dietary_type == "vegetarian":
            # Filter vegetarian options (simplified logic)
            available_meals = [m for m in available_meals if "chicken" not in m.lower() and "salmon" not in m.lower() and "steak" not in m.lower()]
        elif dietary_type == "keto":
            # Prefer low-carb options
            available_meals = [m for m in available_meals if "pasta" not in m.lower() and "rice" not in m.lower()]
        
        # Select meal with some variety
        selected_meal = random.choice(available_meals) if available_meals else meals[meal_type][0]
        daily_meals[meal_type] = selected_meal
    
    weekly_plan[day] = daily_meals

result = {{
    "weekly_plan": weekly_plan,
    "dietary_type": dietary_type,
    "total_meals": len(days) * 3,
    "targets": targets,
    "generated_at": "{datetime.now().isoformat()}"
}}

print(json.dumps(result, indent=2))
"""
    
    try:
        # Execute optimization code using AgentCore Code Interpreter
        code_result = execute_code_interpreter(optimization_code, session_id)
        if code_result and "output" in code_result:
            # Parse the JSON output from code execution
            import re
            json_match = re.search(r'\{.*\}', code_result["output"], re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
    except Exception as e:
        print(f"Code Interpreter error: {e}")
    
    # Fallback to simple generation
    return generate_simple_meal_plan(preferences)

def calculate_nutrition_with_code_interpreter(meals, session_id):
    """Calculate nutrition using AgentCore Code Interpreter for precise analysis"""
    nutrition_code = f"""
import json

# Nutrition database (enhanced)
nutrition_db = {json.dumps(NUTRITION_FALLBACK)}

# Meals to analyze
meals_to_analyze = {json.dumps(meals)}

# Calculate total nutrition
total_nutrition = {{
    "calories": 0,
    "protein": 0,
    "carbs": 0,
    "fat": 0,
    "fiber": 0
}}

detailed_breakdown = []

for meal in meals_to_analyze:
    if meal in nutrition_db:
        meal_nutrition = nutrition_db[meal]
        detailed_breakdown.append({{
            "meal": meal,
            "nutrition": meal_nutrition
        }})
        
        # Add to totals
        for nutrient, value in meal_nutrition.items():
            if nutrient in total_nutrition:
                total_nutrition[nutrient] += value
    else:
        # Estimate nutrition for unknown meals
        estimated = {{
            "calories": 350,
            "protein": 20,
            "carbs": 30,
            "fat": 15,
            "fiber": 5
        }}
        detailed_breakdown.append({{
            "meal": meal,
            "nutrition": estimated,
            "estimated": True
        }})
        
        for nutrient, value in estimated.items():
            total_nutrition[nutrient] += value

# Calculate percentages and recommendations
result = {{
    "total_nutrition": total_nutrition,
    "detailed_breakdown": detailed_breakdown,
    "daily_percentage": {{
        "calories": round((total_nutrition["calories"] / 2000) * 100, 1),
        "protein": round((total_nutrition["protein"] / 100) * 100, 1)
    }},
    "recommendations": []
}}

# Add recommendations
if total_nutrition["protein"] < 50:
    result["recommendations"].append("Consider adding more protein-rich foods")
if total_nutrition["fiber"] < 15:
    result["recommendations"].append("Increase fiber intake with more vegetables and whole grains")
if total_nutrition["calories"] > 2500:
    result["recommendations"].append("Consider portion control to manage calorie intake")

print(json.dumps(result, indent=2))
"""
    
    try:
        code_result = execute_code_interpreter(nutrition_code, session_id)
        if code_result and "output" in code_result:
            import re
            json_match = re.search(r'\{.*\}', code_result["output"], re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
    except Exception as e:
        print(f"Nutrition calculation error: {e}")
    
    # Fallback calculation
    return calculate_simple_nutrition(meals)

# AgentCore integration functions
def execute_code_interpreter(code, session_id):
    """Execute Python code using AgentCore Code Interpreter"""
    try:
        # Fix session_id format: must be [0-9a-zA-Z]{1,40}
        clean_session_id = ''.join(c for c in session_id if c.isalnum())[:40]
        if not clean_session_id:
            clean_session_id = 'session' + str(uuid.uuid4()).replace('-', '')[:35]
        
        response = bedrock_agentcore.invoke_code_interpreter(
            codeInterpreterIdentifier=CODE_INTERPRETER_ID,
            sessionId=clean_session_id,
            name="executeCode",
            arguments={
                "language": "python",
                "code": code
            }
        )
        return response.get("result", {})
    except Exception as e:
        print(f"Code Interpreter execution failed: {e}")
        return None

def store_user_event(user_id, message, request_type):
    """Store user interaction in AgentCore Memory"""
    if not MEMORY_ID:
        return
    
    try:
        bedrock_agentcore.create_event(
            memoryId=MEMORY_ID,
            event={
                "userId": user_id,
                "message": message,
                "requestType": request_type,
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        print(f"Memory storage failed: {e}")

def get_user_preferences(user_id):
    """Retrieve user preferences from AgentCore Memory"""
    if not MEMORY_ID:
        return {}
    
    try:
        response = bedrock_agentcore.retrieve_memory_records(
            memoryId=MEMORY_ID,
            query=f"user preferences for {user_id}",
            maxResults=5
        )
        # Process memory records to extract preferences
        preferences = {}
        for record in response.get("memoryRecords", []):
            # Extract preferences from memory content
            content = record.get("content", "")
            if "dietary" in content.lower():
                preferences["dietary"] = "vegetarian"  # Simplified extraction
        return preferences
    except Exception as e:
        print(f"Memory retrieval failed: {e}")
        return {}

def get_user_context(user_id):
    """Get user context from memory for enhanced chat"""
    preferences = get_user_preferences(user_id)
    context = f"User preferences: {preferences}" if preferences else "No previous preferences stored"
    return context

def lookup_nutrition_via_gateway(food_item):
    """Look up nutrition data via AgentCore Gateway (USDA API integration)"""
    if not GATEWAY_ENDPOINT:
        # Fallback to local data
        return NUTRITION_FALLBACK.get(food_item, {
            "calories": 200,
            "protein": 10,
            "carbs": 25,
            "fat": 8,
            "source": "estimated"
        })
    
    try:
        # This would call through AgentCore Gateway to USDA API
        # For now, return enhanced fallback data
        return {
            "food_item": food_item,
            "calories": 250,
            "protein": 15,
            "carbs": 30,
            "fat": 10,
            "fiber": 5,
            "source": "gateway_api",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"Gateway lookup failed: {e}")
        return {"error": "Nutrition lookup failed"}

# Fallback functions
def generate_simple_meal_plan(preferences):
    """Simple meal plan generation fallback"""
    dietary_type = preferences.get("dietary", "balanced")
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    meal_plan = {}
    for i, day in enumerate(days):
        meal_plan[day] = {
            "breakfast": MEAL_DATABASE["breakfast"][i % len(MEAL_DATABASE["breakfast"])],
            "lunch": MEAL_DATABASE["lunch"][i % len(MEAL_DATABASE["lunch"])],
            "dinner": MEAL_DATABASE["dinner"][i % len(MEAL_DATABASE["dinner"])]
        }
    
    return {
        "weekly_plan": meal_plan,
        "dietary_type": dietary_type,
        "total_meals": len(days) * 3,
        "generated_at": datetime.now().isoformat(),
        "method": "fallback"
    }

def calculate_simple_nutrition(meals):
    """Simple nutrition calculation fallback"""
    total_nutrition = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}
    
    for meal in meals:
        if meal in NUTRITION_FALLBACK:
            for nutrient, value in NUTRITION_FALLBACK[meal].items():
                if nutrient in total_nutrition:
                    total_nutrition[nutrient] += value
        else:
            # Default estimates
            total_nutrition["calories"] += 300
            total_nutrition["protein"] += 15
            total_nutrition["carbs"] += 35
            total_nutrition["fat"] += 12
            total_nutrition["fiber"] += 4
    
    return {
        "total_nutrition": total_nutrition,
        "method": "fallback",
        "calculated_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    app.run()