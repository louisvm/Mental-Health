import streamlit as st
import numpy as np
import pandas as pd

# Set page configuration
st.set_page_config(
    page_title="Mental Health Risk Profiling Tool",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Logistic regression coefficients from your research
COEFFICIENTS = {
    'income': {
        '<$20K': {'b': 0, 'or': 1.0},
        '$20-49K': {'b': -0.123, 'or': 0.884},
        '$50-74K': {'b': -0.168, 'or': 0.845},
        '$75K+': {'b': -0.492, 'or': 0.611}
    },
    'age': {
        '18-20': {'b': 0, 'or': 1.0},
        '21-23': {'b': 0.003, 'or': 1.003},
        '24-25': {'b': -0.140, 'or': 0.869},
        '26-29': {'b': -0.239, 'or': 0.788},
        '30-34': {'b': -0.455, 'or': 0.634},
        '35-49': {'b': -0.865, 'or': 0.421},
        '50-64': {'b': -1.595, 'or': 0.203},
        '65+': {'b': -2.575, 'or': 0.076}
    },
    'gender': {
        'Female': {'b': 0, 'or': 1.0},
        'Male': {'b': -0.452, 'or': 0.636}
    },
    'education': {
        '<HS': {'b': 0, 'or': 1.0},
        'High School': {'b': -0.027, 'or': 0.973},
        'Some College': {'b': 0.200, 'or': 1.221},
        'College+': {'b': 0.037, 'or': 1.037}
    },
    'employment': {
        'Full-time': {'b': 0, 'or': 1.0},
        'Part-time': {'b': 0.192, 'or': 1.212},
        'Unemployed': {'b': 0.382, 'or': 1.466},
        'Other': {'b': 0.087, 'or': 1.091}
    },
    'insurance': {
        'No': {'b': 0, 'or': 1.0},
        'Yes': {'b': 0.090, 'or': 1.095}
    },
    'race': {
        'Asian': {'b': 0, 'or': 1.0},
        'Black': {'b': 0.031, 'or': 1.032},
        'Hispanic': {'b': 0.140, 'or': 1.151},
        'White': {'b': 0.622, 'or': 1.862},
        'Native American': {'b': 0.373, 'or': 1.452},
        'Pacific Islander': {'b': 0.117, 'or': 1.124},
        'Multiracial': {'b': 0.790, 'or': 2.203}
    }
}


def calculate_risk_score(demographics):
    total_b = 0
    contributing_factors = []

    for factor, value in demographics.items():
        if factor in COEFFICIENTS and value in COEFFICIENTS[factor]:
            coeff = COEFFICIENTS[factor][value]
            total_b += coeff['b']

            if coeff['or'] > 1.5:
                impact = "High Risk Factor"
            elif coeff['or'] > 1.1:
                impact = "Moderate Risk Factor"
            elif coeff['or'] < 0.7:
                impact = "Strong Protective Factor"
            elif coeff['or'] < 0.9:
                impact = "Moderate Protective Factor"
            else:
                impact = "Neutral Factor"

            contributing_factors.append({
                'factor': factor.title(),
                'value': value,
                'or': coeff['or'],
                'impact': impact
            })

    overall_or = np.exp(total_b)

    if overall_or >= 2.0:
        risk_level = "Very High Risk"
        risk_color = "#FF4B4B"
    elif overall_or >= 1.5:
        risk_level = "High Risk"
        risk_color = "#FF8C00"
    elif overall_or >= 1.2:
        risk_level = "Moderate Risk"
        risk_color = "#FFD700"
    elif overall_or >= 0.8:
        risk_level = "Baseline Risk"
        risk_color = "#32CD32"
    else:
        risk_level = "Low Risk"
        risk_color = "#228B22"

    return {
        'odds_ratio': overall_or,
        'log_odds': total_b,
        'risk_level': risk_level,
        'risk_color': risk_color,
        'percent_change': (overall_or - 1) * 100,
        'contributing_factors': contributing_factors
    }


def get_intervention_recommendations(risk_result):
    recommendations = []

    if risk_result['odds_ratio'] >= 1.5:
        recommendations.extend([
            "Priority for Mental Health Screening Programs",
            "Enhanced Clinical Outreach",
            "Proactive Mental Health Check-ins"
        ])

    for factor in risk_result['contributing_factors']:
        if factor['or'] > 1.3:
            if 'unemployed' in factor['value'].lower():
                recommendations.append("Employment Support Services")
            elif 'income' in factor['factor'].lower() and factor['or'] > 1:
                recommendations.append("Financial Assistance Programs")
            elif 'multiracial' in factor['value'].lower() or 'white' in factor['value'].lower():
                recommendations.append("Culturally-Responsive Mental Health Services")
            elif factor['factor'] == 'Age' and factor['or'] > 1:
                recommendations.append("Age-Specific Support Groups")

    if risk_result['odds_ratio'] < 0.8:
        recommendations.append("Include in Peer Support/Mentorship Programs")

    return list(set(recommendations))


def main():
    st.title("Mental Health Risk Profiling Tool")
    st.markdown("### Research-Based Population Health Intervention Targeting")

    with st.expander("Important Disclaimer - Please Read"):
        st.warning("""
        RESEARCH TOOL ONLY: This application is designed for population health research and intervention planning. 
        It is NOT intended for individual clinical diagnosis or personal mental health assessment.

        Key Limitations:
        - Based on research with known prediction errors
        - Requires model calibration before clinical use
        - Should not replace professional mental health evaluation

        Purpose: Demonstrate how demographic risk factors can inform targeted public health interventions.
        """)

    # SIDEBAR INPUTS (with reset)
    with st.sidebar:
        st.header("Demographic Profile")

        if st.button("Reset Inputs"):
            for key in ['age', 'gender', 'income', 'education', 'employment', 'insurance', 'race']:
                st.session_state[key] = list(COEFFICIENTS[key].keys())[0]
            st.rerun()

        demographics = {
            'age': st.selectbox("Age Group", list(COEFFICIENTS['age'].keys()), index=0, key='age'),
            'gender': st.selectbox("Gender", list(COEFFICIENTS['gender'].keys()), index=0, key='gender'),
            'income': st.selectbox("Annual Income", list(COEFFICIENTS['income'].keys()), index=0, key='income'),
            'education': st.selectbox("Education Level", list(COEFFICIENTS['education'].keys()), index=0, key='education'),
            'employment': st.selectbox("Employment Status", list(COEFFICIENTS['employment'].keys()), index=0, key='employment'),
            'insurance': st.selectbox("Health Insurance", list(COEFFICIENTS['insurance'].keys()), index=0, key='insurance'),
            'race': st.selectbox("Race/Ethnicity", list(COEFFICIENTS['race'].keys()), index=0, key='race')
        }

    # MAIN PANEL
    risk_result = calculate_risk_score(demographics)

    st.markdown("## Population Risk Assessment Overview")

    risk_level_html = f"""
    <div style="background-color:{risk_result['risk_color']};
                padding: 0.75rem 1rem;
                border-radius: 10px;
                text-align: center;
                font-size: 20px;
                font-weight: 600;
                color: white;
                margin-top: 10px;
                margin-bottom: 1.25rem;
                box-shadow: 0px 2px 5px rgba(0, 0, 0, 0.2);">
        {risk_result['risk_level']}
    </div>
    """
    col1, col2 = st.columns([2.2, 1])

    with col1:
        st.markdown("### Risk Classification")
        st.markdown(risk_level_html, unsafe_allow_html=True)

        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Odds Ratio", f"{risk_result['odds_ratio']:.3f}", f"{risk_result['percent_change']:+.1f}% vs baseline")
        col_b.metric("Log Odds", f"{risk_result['log_odds']:.3f}")
        comparison = "Higher Risk" if risk_result['odds_ratio'] > 1 else "Lower Risk"
        col_c.metric("Compared to Baseline", comparison)

    with col2:
        st.markdown("### Intervention Priority")
        if risk_result['odds_ratio'] >= 2.0:
            st.success("Critical Priority")
            st.caption("Immediate intervention warranted")
        elif risk_result['odds_ratio'] >= 1.5:
            st.warning("High Priority")
            st.caption("Enhanced screening recommended")
        elif risk_result['odds_ratio'] >= 1.2:
            st.info("Moderate Priority")
            st.caption("Regular monitoring suggested")
        else:
            st.caption("Low Priority")
            st.caption("Standard population screening")

    st.markdown("## Contributing Factors Analysis")
    factors_df = pd.DataFrame(risk_result['contributing_factors'])

    for _, factor in factors_df.iterrows():
        with st.expander(f"{factor['factor']}: {factor['value']} (OR: {factor['or']:.3f})"):
            st.markdown(f"**Impact**: {factor['impact']}")
            if factor['or'] > 1:
                st.write(f"Increases risk by {((factor['or'] - 1) * 100):.1f}%")
            else:
                st.write(f"Decreases risk by {((1 - factor['or']) * 100):.1f}%")

    st.markdown("## Recommended Public Health Interventions")
    recommendations = get_intervention_recommendations(risk_result)

    if recommendations:
        for rec in recommendations:
            st.markdown(f"- {rec}")
    else:
        st.info("Standard population-level interventions recommended.")

    with st.expander("Research Background"):
        st.markdown("""
        **Study Details:**
        - Data Source: National Survey on Drug Use and Mental Health (NSDUH) 2024
        - Sample Size: N = 45,133 adults
        - Outcome: Serious Psychological Distress (19.6% prevalence)
        - Method: Logistic regression analysis

        **Key Findings:**
        - Age and Race/Ethnicity are strongest predictors
        - Income provides significant protection at higher levels
        - Employment stability matters for mental health
        - Gender disparities exist (males lower risk)

        **Model Performance:**
        - Balanced Random Forest achieved 69% recall for high-risk cases
        - Significant prediction errors noted - requires calibration
        - Best used for population-level targeting, not individual prediction
        """)


if __name__ == "__main__":
    main()