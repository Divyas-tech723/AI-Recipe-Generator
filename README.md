# 🍳 AI Recipe Generator (Groq + Streamlit)

AI Recipe Generator is an intelligent web application that creates *custom recipes in real time* based on the ingredients you have.  
It uses *Groq LLMs* for fast inference and *Streamlit* for a clean, interactive user interface.

---

## 🚀 Features
- 🧠 Generates *3 unique recipe options* for given ingredients
- 🍽 Supports cuisine preferences (Italian, Indian, etc.)
- 🥗 Supports dietary preferences (vegetarian, keto, gluten-free)
- ⏱ Allows maximum cooking time constraints
- 👨‍👩‍👧 Adjustable number of servings
- 📋 Step-by-step cooking instructions
- 🛒 Automatically generates a *shopping list*
- 🥑 Provides *approximate nutrition summary*
- 📥 Download recipes as text files
- ⚡ Powered by *Groq LLaMA 3.3 (70B)* for ultra-fast responses

---

## 🧩 How It Works
1. User enters available ingredients
2. Selects cuisine, diet, cooking time, and style
3. Groq LLM generates structured recipe data in JSON
4. App displays recipes with ingredients, steps, and timing
5. Additional AI call extracts shopping list & nutrition summary

---

## 🛠 Technologies Used
- *Python*
- *Streamlit* – UI framework
- *Groq API* – Large Language Model inference
- *LLaMA 3.3 (70B)* – Recipe generation
- *JSON* – Structured data handling
- *Datetime module* – File naming & timestamps

---