import streamlit as st
import pandas as pd
import random

# --- CONFIGURATION & RULES ---
# Quotas based on the March 2026 agreed list
QUOTAS = {
    "ALILICHE S. / ANNAB T.": 6,
    "ALIDRA K. / ABDELMALEK A.": 6,
    "AIMER H. / KHELIL H.": 6,
    "ABBAZ M. / (Mixed F Binome)": 5,
    "ALLAOUA R. / BOUZITOUNA M.": 4,
    "AYADI A. / BADECHE L.": 4,
    "BAKIRI A. / (Mixed M Binome)": 2,
    "AMRI F. / KOUIDER A.": 1
}

# Days in March 2026
DAYS_IN_MONTH = list(range(1, 32))

# Hardcoded Holidays (March 2026)
WAQFA_DATE = 19
EID_DATE = 21 # Adjust to 20 if needed

st.title("🏥 CHUC Biochemistry - March 2026 Garde Scheduler")
st.write("Select your binome, pick the dates you want, and block out the dates you can't work.")

# --- USER INPUT SECTION ---
if 'preferences' not in st.session_state:
    st.session_state.preferences = {binome: {'preferred': [], 'blackout': []} for binome in QUOTAS.keys()}

selected_binome = st.selectbox("Select your Binome:", list(QUOTAS.keys()))

col1, col2 = st.columns(2)
with col1:
    pref_dates = st.multiselect("Preferred Dates (Bonus points):", DAYS_IN_MONTH, default=st.session_state.preferences[selected_binome]['preferred'])
with col2:
    black_dates = st.multiselect("Blackout Dates (Cannot work):", DAYS_IN_MONTH, default=st.session_state.preferences[selected_binome]['blackout'])

if st.button("Save My Preferences"):
    st.session_state.preferences[selected_binome]['preferred'] = pref_dates
    st.session_state.preferences[selected_binome]['blackout'] = black_dates
    st.success(f"Preferences saved for {selected_binome}!")

st.divider()

# --- THE SCHEDULING ALGORITHM ---
if st.button("🧠 Generate Fair Schedule"):
    schedule = {day: None for day in DAYS_IN_MONTH}
    shift_counts = {binome: 0 for binome in QUOTAS.keys()}
    last_worked = {binome: -10 for binome in QUOTAS.keys()} # Track rest days

    # Step 1: Lock in the Hard Constraints (Holidays)
    schedule[WAQFA_DATE] = "ALLAOUA R. / BOUZITOUNA M."
    shift_counts["ALLAOUA R. / BOUZITOUNA M."] += 1
    last_worked["ALLAOUA R. / BOUZITOUNA M."] = WAQFA_DATE

    schedule[EID_DATE] = "AYADI A. / BADECHE L."
    shift_counts["AYADI A. / BADECHE L."] += 1
    last_worked["AYADI A. / BADECHE L."] = EID_DATE

    # Step 2: Fill the rest of the days algorithmically
    for day in DAYS_IN_MONTH:
        if schedule[day] is not None:
            continue # Skip days already assigned
            
        best_candidates = []
        highest_score = -999

        for binome, quota in QUOTAS.items():
            if shift_counts[binome] >= quota:
                continue # Quota filled
            
            if day in st.session_state.preferences[binome]['blackout']:
                continue # Cannot work this day
                
            days_since_last = day - last_worked[binome]
            if days_since_last < 3:
                continue # Hard constraint: Need at least 2 full days of rest
                
            # Calculate Score
            score = days_since_last # Base score: prioritize those who rested longest
            
            if day in st.session_state.preferences[binome]['preferred']:
                score += 10 # Big bonus for preferred dates
                
            if score > highest_score:
                highest_score = score
                best_candidates = [binome]
            elif score == highest_score:
                best_candidates.append(binome)

        # Assign the day
        if best_candidates:
            chosen = random.choice(best_candidates)
            schedule[day] = chosen
            shift_counts[chosen] += 1
            last_worked[chosen] = day
        else:
            schedule[day] = "⚠️ UNASSIGNED - CONFLICT"

    # --- DISPLAY RESULTS ---
    st.subheader("🗓️ Optimized Schedule")
    df = pd.DataFrame(list(schedule.items()), columns=["Date (March)", "Assigned Binome"])
    st.table(df)
    
    st.subheader("📊 Shift Count Check")
    st.write(shift_counts)