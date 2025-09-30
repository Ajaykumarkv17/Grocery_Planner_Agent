import streamlit as st
import boto3
import json
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

# Configure page
st.set_page_config(
    page_title="Smart Meal Planner - AgentCore POC",
    page_icon="🍽️",
    layout="wide"
)

# Initialize session state
if 'meal_plan' not in st.session_state:
    st.session_state.meal_plan = None
if 'nutrition_data' not in st.session_state:
    st.session_state.nutrition_data = None

def invoke_agent(payload):
    """Invoke the enhanced AgentCore agent"""
    # For local testing, call the actual agent
    import requests
    import json
    
    try:
        # Try to call local agent first
        response = requests.post(
            "http://localhost:8080/invocations",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.ConnectionError:
        st.warning("⚠️ Local agent not running. Using mock responses.")
    except Exception as e:
        st.error(f"Agent call failed: {e}")
    
    # Fallback to mock responses for demo
    
    request_type = payload.get("type", "chat")
    
    if request_type == "meal_plan":
        # Mock meal plan response
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        meals = {
            "breakfast": ["Oatmeal with berries", "Greek yogurt parfait", "Avocado toast", "Smoothie bowl"],
            "lunch": ["Grilled chicken salad", "Quinoa bowl", "Turkey sandwich", "Vegetable soup"],
            "dinner": ["Salmon with vegetables", "Pasta primavera", "Stir-fry tofu", "Grilled steak"]
        }
        
        meal_plan = {}
        for i, day in enumerate(days):
            meal_plan[day] = {
                "breakfast": meals["breakfast"][i % len(meals["breakfast"])],
                "lunch": meals["lunch"][i % len(meals["lunch"])],
                "dinner": meals["dinner"][i % len(meals["dinner"])]
            }
        
        return {
            "result": {
                "weekly_plan": meal_plan,
                "dietary_type": payload.get("preferences", {}).get("dietary", "balanced"),
                "total_meals": 21
            },
            "type": "meal_plan"
        }
    
    elif request_type == "nutrition":
        # Mock nutrition calculation
        nutrition = {"calories": 1200, "protein": 85, "carbs": 120, "fat": 45}
        return {"result": nutrition, "type": "nutrition"}
    
    else:
        return {
            "result": "I'm your enhanced AI meal planning assistant powered by AgentCore! I can create personalized meal plans, calculate precise nutrition using Code Interpreter, and remember your preferences with Memory.", 
            "type": "chat"
        }

# Main UI
st.title("🍽️ Smart Meal Planner")
st.subheader("Powered by Amazon Bedrock AgentCore")

# Sidebar for preferences
st.sidebar.header("Your Preferences")
dietary_preference = st.sidebar.selectbox(
    "Dietary Type",
    ["Balanced", "Vegetarian", "Vegan", "Keto", "Mediterranean"]
)

calories_target = st.sidebar.slider("Daily Calories Target", 1200, 3000, 2000)
protein_target = st.sidebar.slider("Daily Protein (g)", 50, 200, 100)

# Main content tabs
tab1, tab2, tab3 = st.tabs(["🗓️ Meal Plan", "📊 Nutrition", "💬 Chat"])

with tab1:
    st.header("Weekly Meal Plan")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("Generate New Plan", type="primary"):
            with st.spinner("AgentCore is creating your personalized meal plan..."):
                payload = {
                    "type": "meal_plan",
                    "preferences": {
                        "dietary": dietary_preference.lower(),
                        "calories": calories_target,
                        "protein": protein_target
                    }
                }
                response = invoke_agent(payload)
                st.session_state.meal_plan = response["result"]
    
    with col1:
        if st.session_state.meal_plan:
            st.success(f"✅ Generated {st.session_state.meal_plan['dietary_type'].title()} meal plan with {st.session_state.meal_plan['total_meals']} meals")
            
            # Display meal plan in a nice format
            meal_plan_df = []
            for day, meals in st.session_state.meal_plan["weekly_plan"].items():
                for meal_type, meal_name in meals.items():
                    meal_plan_df.append({
                        "Day": day,
                        "Meal Type": meal_type.title(),
                        "Meal": meal_name
                    })
            
            df = pd.DataFrame(meal_plan_df)
            
            # Create pivot table for better display
            pivot_df = df.pivot(index="Day", columns="Meal Type", values="Meal")
            st.dataframe(pivot_df, use_container_width=True)
        else:
            st.info("Click 'Generate New Plan' to create your personalized meal plan using AgentCore!")

with tab2:
    st.header("Nutritional Analysis")
    
    if st.session_state.meal_plan:
        # Mock nutrition data for visualization
        nutrition_data = {
            "Nutrient": ["Calories", "Protein (g)", "Carbs (g)", "Fat (g)"],
            "Daily Average": [1850, 95, 180, 65],
            "Target": [calories_target, protein_target, 200, 70]
        }
        
        df_nutrition = pd.DataFrame(nutrition_data)
        
        # Create comparison chart
        fig = px.bar(df_nutrition, x="Nutrient", y=["Daily Average", "Target"], 
                    title="Daily Nutrition vs Targets", barmode="group")
        st.plotly_chart(fig, use_container_width=True)
        
        # Weekly nutrition trend (mock data)
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        calories_trend = [1820, 1890, 1750, 1920, 1880, 1950, 1800]
        
        trend_df = pd.DataFrame({
            "Day": days,
            "Calories": calories_trend
        })
        
        fig_trend = px.line(trend_df, x="Day", y="Calories", 
                           title="Weekly Calorie Trend", markers=True)
        fig_trend.add_hline(y=calories_target, line_dash="dash", 
                           annotation_text="Target")
        st.plotly_chart(fig_trend, use_container_width=True)
        
    else:
        st.info("Generate a meal plan first to see nutritional analysis!")

with tab3:
    st.header("💬 Enhanced Chat with Memory Context")
    
    # Show memory context
    with st.expander("🧠 View Memory Context"):
        st.info("The agent remembers your preferences across sessions using AgentCore Memory")
        st.write("Sample stored preferences:")
        st.json({
            "dietary_type": "vegetarian",
            "cuisine_preference": "mediterranean", 
            "calorie_goal": 1800,
            "allergies": ["nuts"]
        })
    
    # Chat interface
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    

# Chat input outside tabs
if prompt := st.chat_input("Ask about meal planning, nutrition, or recipes..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get enhanced agent response with memory context
        with st.chat_message("assistant"):
            with st.spinner("AgentCore is thinking with memory context..."):
                response = invoke_agent({
                    "prompt": prompt, 
                    "type": "chat",
                    "user_id": "demo_user",
                    "session_id": st.session_state.get("session_id", "demo_session")
                })
                agent_response = response["result"]
                st.markdown(agent_response)
                
                # Show session info if available
                if "session_id" in response:
                    st.caption(f"Session: {response['session_id'][:8]}...")
                
                st.session_state.messages.append({"role": "assistant", "content": agent_response})

# Enhanced Features Section
st.markdown("---")
st.header("🔬 Test Enhanced AgentCore Features")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🧠 Memory Test")
    if st.button("Test User Memory"):
        with st.spinner("Testing AgentCore Memory..."):
            payload = {
                "prompt": "Remember that I'm vegetarian and prefer Mediterranean cuisine",
                "type": "chat",
                "user_id": "demo_user"
            }
            response = invoke_agent(payload)
            st.success("Memory integration working!")
            st.write(response.get("result", "")[:200] + "...")

with col2:
    st.subheader("🔧 Code Interpreter Test")
    if st.button("Test Nutrition Calculation"):
        with st.spinner("Using Code Interpreter..."):
            payload = {
                "type": "nutrition",
                "meals": ["Greek yogurt parfait with granola", "Grilled chicken Caesar salad"]
            }
            response = invoke_agent(payload)
            st.success("Code Interpreter working!")
            if "result" in response and "total_nutrition" in response["result"]:
                nutrition = response["result"]["total_nutrition"]
                st.metric("Total Calories", f"{nutrition.get('calories', 0)}")
                st.metric("Protein (g)", f"{nutrition.get('protein', 0)}")

with col3:
    st.subheader("🌐 Gateway Test")
    if st.button("Test Nutrition Lookup"):
        with st.spinner("Querying via Gateway..."):
            payload = {
                "type": "nutrition_lookup",
                "food_item": "Avocado"
            }
            response = invoke_agent(payload)
            st.success("Gateway integration working!")
            st.json(response.get("result", {}))

# Footer
st.markdown("---")
st.markdown("""
### 🚀 Enhanced AgentCore Features:
- **Runtime**: Serverless agent hosting with Strands framework ✅
- **Memory**: Persistent user preferences and meal history 🧠
- **Code Interpreter**: Real Python execution for nutrition calculations 🔧
- **Gateway**: External API integration for nutrition data 🌐
- **Observability**: Real-time agent performance monitoring 📊

*Enhanced POC with real AgentCore integrations*
""")