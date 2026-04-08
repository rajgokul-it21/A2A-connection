# Quick Start Guide

## 🚀 Get Running in 5 Minutes

### 1. Prerequisites Check

```bash
python --version  # Should be 3.9+
```

### 2. Setup

```bash
# Clone or navigate to project
cd A2A-connection

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Get API Keys (Both Free!)

#### Google Gemini API Key
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

#### WeatherAPI.com Key
1. Go to: https://www.weatherapi.com/signup.aspx
2. Sign up (free - 1 million calls/month)
3. Copy API key from dashboard

### 4. Configure

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your keys:
# GOOGLE_API_KEY=your_actual_key_here
# WEATHERAPI_KEY=your_actual_key_here
```

### 5. Run!

```bash
streamlit run app.py
```

Browser will open at `http://localhost:8501`

### 6. Test

1. Check sidebar - you should see 2 registered agents
2. Enter destination: "Paris, France"
3. Select dates and budget
4. Click "Plan My Trip"
5. Watch the A2A workflow!

## 🐛 Common Issues

### "Module not found"
```bash
pip install -r requirements.txt
```

### "API keys not configured"
- Make sure `.env` file exists (not `.env.example`)
- No quotes around API keys in `.env`
- Restart Streamlit after adding keys

### "Weather API error"
- Check your WeatherAPI.com key is correct
- Make sure you've activated your account

### "Gemini API error"  
- Verify Google API key
- Gemini 1.5 Flash is free - no billing needed

## ✅ What You Should See

When working correctly:

1. **Sidebar** shows:
   - Weather Intelligence Agent
   - Travel Planning Crew
   - Their capabilities

2. **Workflow** shows:
   - Discovering agents...
   - Gathering weather intelligence...
   - Creating itinerary...
   - Success!

3. **Results** show:
   - Weather forecast with recommendations
   - Detailed itinerary
   - Budget breakdown
   - A2A communication summary

## 📖 Next Steps

- Try different destinations
- Adjust budget and see adaptations
- Check how rainy vs sunny weather changes plans
- Read the full README.md for architecture details

## 💡 Understanding the Output

**Weather Intelligence:**
- Shows raw weather data
- LLM interpretation (e.g., "Day 2: Heavy rain - prefer indoor")
- Timing advice

**Itinerary:**
- Weather-adapted activities
- Budget-optimized suggestions
- Day-by-day breakdown

**A2A Section:**
- Shows which agents were used
- Demonstrates structured handoff

Enjoy exploring A2A communication! 🚀
