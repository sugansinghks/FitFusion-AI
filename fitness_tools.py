"""Adult fitness estimates and personalized RAG prompt builders."""
import streamlit as st

TOOLS = ['BMI Calculator', 'Calorie Calculator', 'Protein & Macro Calculator', 'Workout Generator', 'Indian Diet Planner', 'Water Intake Calculator']

def bmi(weight, height):
    return weight / (height / 100) ** 2

def calories(weight, height, age, sex, activity):
    return (10 * weight + 6.25 * height - 5 * age + (5 if sex == 'Male' else -161)) * activity

def macros(energy, protein, fat_percent):
    fat = energy * fat_percent / 100 / 9
    return protein, (energy - 4 * protein - 9 * fat) / 4, fat

def render_tool(tool, ask_question, scroll_view=None):
    st.subheader(tool)
    st.caption('General adult fitness estimates, not medical advice. Not intended for pregnancy, minors or medical dietary restrictions.')
    with st.form('fitness_tool_' + tool):
        if tool == TOOLS[0]:
            weight = st.number_input('Weight (kg)', 30.0, 300.0, 70.0)
            height = st.number_input('Height (cm)', 100.0, 250.0, 170.0)
        elif tool == TOOLS[1]:
            weight = st.number_input('Weight (kg)', 30.0, 300.0, 70.0)
            height = st.number_input('Height (cm)', 100.0, 250.0, 170.0)
            age = st.number_input('Age', 18, 100, 25)
            sex = st.radio('Sex used in Mifflin–St Jeor equation', ['Male', 'Female'])
            levels = {'Sedentary': 1.2, 'Lightly active': 1.375, 'Moderately active': 1.55, 'Very active': 1.725}
            activity = st.selectbox('Activity level', list(levels))
            goal = st.selectbox('Goal', ['Maintain weight', 'Gradual fat loss', 'Gradual weight gain'])
        elif tool == TOOLS[2]:
            weight = st.number_input('Weight (kg)', 30.0, 300.0, 70.0)
            energy = st.number_input('Daily calories (kcal)', 1200, 6000, 2200, 50)
            ratio = st.slider('Protein (g per kg)', 0.8, 2.2, 1.6, 0.1)
            fat_percent = st.slider('Calories from fat (%)', 20, 35, 25)
        elif tool == TOOLS[3]:
            goal = st.selectbox('Goal', ['General fitness', 'Build muscle', 'Strength', 'Fat loss'])
            experience = st.selectbox('Experience', ['Beginner', 'Intermediate', 'Advanced'])
            days = st.slider('Training days per week', 1, 6, 3)
            minutes = st.slider('Minutes per session', 15, 90, 45, 5)
            equipment = st.selectbox('Equipment', ['Full gym', 'Dumbbells', 'Bodyweight only'])
            limitations = st.text_area('Exercise limitations or preferences (optional)', max_chars=500)
        elif tool == TOOLS[4]:
            goal = st.selectbox('Goal', ['Maintain weight', 'Build muscle', 'Gradual fat loss'])
            diet = st.selectbox('Diet preference', ['Vegetarian', 'Non-vegetarian', 'Eggetarian', 'Vegan'])
            budget = st.number_input('Daily food budget (₹)', 50, 5000, 200, 25)
            meals = st.slider('Meals per day', 2, 6, 3)
            region = st.selectbox('Cuisine', ['South Indian', 'North Indian', 'Mixed Indian'])
            restrictions = st.text_area('Allergies, restrictions or preferences (optional)', max_chars=500)
        else:
            weight = st.number_input('Weight (kg)', 30.0, 300.0, 70.0)
        submitted = st.form_submit_button('Generate plan' if tool in TOOLS[3:5] else 'Calculate', use_container_width=True)
    if not submitted:
        return
    if tool not in TOOLS[3:5]:
        st.html('<div id="ff-tool-results" style="scroll-margin-top:70px"></div>')
        if scroll_view:
            scroll_view("ff-tool-results")
    if tool == TOOLS[0]:
        value = bmi(weight, height)
        category = 'Underweight' if value < 18.5 else 'Healthy range' if value < 25 else 'Overweight' if value < 30 else 'Obesity range'
        st.metric('BMI', f'{value:.1f} kg/m²')
        st.write('Standard adult BMI category: ' + category)
        st.caption('BMI is a screening measure, not a diagnosis; body composition and ethnicity can affect interpretation.')
    elif tool == TOOLS[1]:
        bmr = calories(weight, height, age, sex, 1)
        tdee = calories(weight, height, age, sex, levels[activity])
        a,b = st.columns(2)
        a.metric('BMR', f'{bmr:,.0f} kcal/day'); b.metric('Maintenance', f'{tdee:,.0f} kcal/day')
        target = tdee + {'Maintain weight': 0, 'Gradual fat loss': -250, 'Gradual weight gain': 250}[goal]
        if target < 1500:
            st.info('A personalized target should be reviewed with a qualified professional; no reduced calorie target is suggested here.')
        else:
            st.metric('Estimated goal intake', f'{target:,.0f} kcal/day')
        st.caption('Mifflin–St Jeor estimate; actual needs vary.')
    elif tool == TOOLS[2]:
        p,c,f = macros(energy, weight * ratio, fat_percent)
        if c < 0:
            st.error('These targets exceed your calorie budget. Adjust calories, protein or fat.'); return
        for col,label,value in zip(st.columns(3), ['Protein','Carbohydrates','Fat'], [p,c,f]):
            col.metric(label, f'{value:.0f} g/day')
    elif tool == TOOLS[3]:
        ask_question(f'Create a personalized adult weekly workout plan. Goal: {goal}; experience: {experience}; {days} days/week; {minutes} minutes/session; equipment: {equipment}; limitations/preferences: {limitations or "None stated"}. Include sets, reps, rest, warm-up, progression and recovery. Respect limitations, avoid diagnosis, and cite retrieved sources when available.')
    elif tool == TOOLS[4]:
        ask_question(f'Create a practical one-day adult Indian meal plan. Goal: {goal}; diet: {diet}; budget ₹{budget}/day; {meals} meals; cuisine: {region}; restrictions: {restrictions or "None stated"}. Respect allergies, include portions, approximate nutrition and estimated costs, affordable substitutions, and cite retrieved sources when available. Do not invent exact prices or medical advice.')
    else:
        st.metric('Rough daily fluid estimate', f'{weight * .03:.1f}–{weight * .035:.1f} L')
        st.caption('30–35 mL/kg is a rough heuristic, not a prescription. Adjust for heat, sweat and food moisture; follow any clinician-directed fluid limits and avoid forcing excessive water.')
