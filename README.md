# 🍽️ Smart Meal Planner - AgentCore POC

A proof-of-concept demonstrating Amazon Bedrock AgentCore capabilities through an intelligent meal planning agent.

## 🚀 Features Demonstrated

### AgentCore Services Used:
- **Runtime**: Serverless agent hosting with Strands framework
- **Memory**: User preferences and meal history storage
- **Code Interpreter**: Nutritional calculations and meal optimization
- **Gateway**: Integration with nutrition APIs
- **Observability**: Real-time agent performance monitoring

### Application Features:
- 🗓️ **Weekly Meal Planning**: AI-generated personalized meal plans
- 📊 **Nutrition Tracking**: Calorie and macro tracking with visualizations
- 💬 **Conversational Interface**: Chat with your meal planning assistant
- 🎯 **Preference Learning**: Remembers dietary preferences and restrictions

## 🛠️ Quick Setup

### Prerequisites
- Python 3.10+
- AWS Account with credentials configured
- Anthropic Claude Sonnet 4.0 model access enabled

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your AWS credentials
```

3. **Deploy AgentCore agent:**
```bash
python deploy.py
```

4. **Run the Streamlit app:**
```bash
streamlit run streamlit_app.py
```

## 📖 Manual Deployment



1. **Install AgentCore toolkit:**
```bash
pip install bedrock-agentcore-starter-toolkit
```

2. **Configure agent:**
```bash
agentcore configure -e meal_planner_agent.py
```

3. **Deploy to Runtime:**
```bash
agentcore launch
```

4. **Test the agent:**
```bash
agentcore invoke '{"prompt": "create a healthy meal plan"}'
```

## 🎯 Demo Scenarios

### 1. Meal Plan Generation
- Select dietary preferences (Vegetarian, Keto, etc.)
- Set calorie and protein targets
- Generate AI-powered weekly meal plans

### 2. Nutrition Analysis
- View daily nutrition breakdown
- Compare against personal targets
- Track weekly nutrition trends

### 3. Conversational Planning
- Ask questions about recipes
- Get meal suggestions based on ingredients
- Discuss dietary restrictions and alternatives

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Streamlit     │    │   AgentCore      │    │   Bedrock       │
│   Frontend      │◄──►│   Runtime        │◄──►│   Models        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                       ┌────────▼────────┐
                       │   AgentCore     │
                       │   Services      │
                       │                 │
                       │ • Memory        │
                       │ • Gateway       │
                       │ • Code Interp.  │
                       │ • Observability │
                       └─────────────────┘
```

## 📊 AgentCore Benefits Showcased

1. **Serverless Scaling**: No infrastructure management
2. **Framework Flexibility**: Works with any Python agent framework
3. **Built-in Security**: Session isolation and secure execution
4. **Enterprise Ready**: Observability and monitoring included
5. **Cost Effective**: Pay only for actual usage

## 🔧 Customization

### Adding New Features:
- Modify `meal_planner_agent.py` for new agent capabilities
- Update `streamlit_app.py` for UI enhancements
- Add new meal data or integrate real APIs

### Production Considerations:
- Replace mock data with real nutrition APIs
- Implement proper user authentication
- Add persistent storage for user preferences
- Enable real-time AgentCore observability

## 📝 Blog Post Highlights

This POC demonstrates:
- **5-minute setup** from code to deployed agent
- **Zero infrastructure** management required
- **Enterprise-grade** security and observability
- **Framework agnostic** - works with any Python agent
- **Cost-effective** consumption-based pricing

Perfect for showcasing how AgentCore accelerates AI agent development from prototype to production.

## 🤝 Contributing

This is a POC for demonstration purposes. For production use:
1. Implement proper error handling
2. Add comprehensive testing
3. Integrate real nutrition APIs
4. Add user authentication and data persistence

## 📄 License

MIT License - Feel free to use this POC for learning and demonstration purposes.