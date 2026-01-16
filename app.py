import streamlit as st
from groq import Groq
import json
from datetime import datetime

client = Groq(api_key="GROQ_api_key_here")  
def _prompt_generate_recipes(ingredients, cuisine, diet, max_time, servings, style):
    # instruction prompt: ask model to create 3 recipe options, with structured JSON
    p = f"""
You are an expert chef and recipe writer. Create *3 distinct recipe options* that use the following available ingredients (use as many as practical): {ingredients}.

Constraints:
- Cuisine: {cuisine or 'any'}
- Dietary preference: {diet or 'none'}
- Max cook+prep time (minutes): {max_time or 'no limit'}
- Servings: {servings or '2'}
- Output must be valid JSON with this top-level structure:
[
  {{
    "title": "...",
    "description": "...",            # one-sentence
    "ingredients": ["ingredient - amount optional", ...],
    "steps": ["step 1", "step 2", ...],
    "prep_time_minutes": number,
    "cook_time_minutes": number,
    "total_time_minutes": number,
    "servings": number,
    "difficulty": "Easy|Medium|Hard",
    "estimated_calories_per_serving": "approx number or 'unknown'",
    "notes": "tips or substitutions"
  }},
  ...
]

Make each recipe different (different techniques or dish types). Keep amounts approximate. Use the specified style: {style or 'clear and practical'}.
Return only the JSON array (no extra explanation).
"""
    return p.strip()


def _prompt_shopping_list_and_nutrition(transcript_text):
    # given a recipe block extract shopping list and short nutrition summary
    p = f"""
You are an assistant. Given the following recipe text (title, ingredients and steps combined), produce a JSON with:
{{
  "shopping_list": ["item (suggested amount)"],
  "nutrition_summary": "a 1-2 sentence estimate of calories, protein, fat, carbs per serving (approx)"
}}

Recipe text:
{transcript_text}

Return ONLY the JSON.
"""
    return p.strip()

# ---------- Groq calls ----------
def generate_recipes(ingredients, cuisine=None, diet=None, max_time=None, servings=2, style=None):
    prompt = _prompt_generate_recipes(ingredients, cuisine, diet, max_time, servings, style)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200
    )
    # model returns JSON as plain text; try parse
    text = response.choices[0].message.content
    try:
        recipes = json.loads(text)
    except Exception as e:
        # fallback: attempt to find first JSON substring
        import re
        m = re.search(r'(\[.*\])', text, flags=re.S)
        if m:
            recipes = json.loads(m.group(1))
        else:
            raise RuntimeError("Could not parse JSON from model response.") from e
    return recipes

def extract_shopping_and_nutrition(recipe_text):
    prompt = _prompt_shopping_list_and_nutrition(recipe_text)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400
    )
    text = response.choices[0].message.content
    try:
        out = json.loads(text)
    except Exception:
        import re
        m = re.search(r'(\{.*\})', text, flags=re.S)
        if m:
            out = json.loads(m.group(1))
        else:
            out = {"shopping_list": [], "nutrition_summary": "Unavailable"}
    return out

# ---------- Streamlit UI ----------
st.set_page_config(page_title="AI Recipe Generator", layout="centered")
st.title("🍳 AI Recipe Creator (Groq)")

with st.form("recipe_form"):
    st.markdown("*Enter available ingredients (comma separated)*")
    ingredients = st.text_area("Ingredients (e.g. chicken, tomato, onion, garlic, pasta)", height=80)
    col1, col2 = st.columns(2)
    cuisine = col1.text_input("Cuisine (optional)", placeholder="e.g. Italian, Indian")
    diet = col2.text_input("Diet (optional)", placeholder="e.g. vegetarian, keto, gluten-free")
    col3, col4 = st.columns(2)
    max_time = col3.number_input("Max total time (minutes, optional)", min_value=0, step=5, value=0)
    servings = col4.number_input("Servings", min_value=1, value=2)
    style = st.selectbox("Recipe style", ["Practical and quick", "Gourmet", "Healthy", "Comfort food"])
    submitted = st.form_submit_button("Generate Recipes")

if submitted:
    if not ingredients.strip():
        st.warning("Please provide at least one ingredient.")
    else:
        with st.spinner("Generating recipes..."):
            # Use None if user typed 0 meaning no preference
            mt = int(max_time) if max_time and max_time > 0 else None
            try:
                recipes = generate_recipes(ingredients, cuisine or None, diet or None, mt, servings, style)
            except Exception as e:
                st.error("Error generating recipes: " + str(e))
                recipes = []

        if recipes:
            st.success(f"Generated {len(recipes)} recipe options")
            for i, r in enumerate(recipes, start=1):
                st.markdown(f"### {i}. {r.get('title','Untitled')}")
                st.write(r.get("description",""))
                st.markdown("*Ingredients*")
                for it in r.get("ingredients", []):
                    st.write(f"- {it}")
                st.markdown("*Steps*")
                for idx, step in enumerate(r.get("steps", []), start=1):
                    st.write(f"{idx}. {step}")
                st.write(f"*Prep:* {r.get('prep_time_minutes','?')} min • *Cook:* {r.get('cook_time_minutes','?')} min • *Total:* {r.get('total_time_minutes','?')} min")
                st.write(f"*Servings:* {r.get('servings','?')} • *Difficulty:* {r.get('difficulty','?')}")
                st.write(f"*Calories (est):* {r.get('estimated_calories_per_serving','?')}")
                st.write("*Notes:*", r.get("notes",""))

                # shopping list and nutrition extraction for each recipe
                combine_text = json.dumps(r)
                try:
                    extra = extract_shopping_and_nutrition(combine_text)
                except Exception:
                    extra = {"shopping_list": [], "nutrition_summary": "Unavailable"}

                if extra.get("shopping_list"):
                    st.markdown("*Shopping list (suggested)*")
                    for s in extra["shopping_list"]:
                        st.write(f"- {s}")

                st.markdown("*Nutrition summary:*")
                st.write(extra.get("nutrition_summary","Unavailable"))

                # Download button for each recipe
                recipe_notes = f"Title: {r.get('title')}\n\nDescription: {r.get('description')}\n\nIngredients:\n"
                for it in r.get("ingredients", []):
                    recipe_notes += f"- {it}\n"
                recipe_notes += "\nSteps:\n"
                for idx, step in enumerate(r.get("steps", []), start=1):
                    recipe_notes += f"{idx}. {step}\n"
                recipe_notes += f"\nNotes: {r.get('notes','')}\nNutrition: {extra.get('nutrition_summary','')}\n"
                filename = f"recipe_{i}{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"
                st.download_button("Download Recipe", recipe_notes, file_name=filename)

        else:
            st.info("No recipes returned. Try changing ingredients or constraints.")