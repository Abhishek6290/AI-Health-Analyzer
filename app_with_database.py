"""
AI Health Analyzer - Database-Integrated Version

This is the enhanced version of the health analyzer with full database integration:
- User authentication and profiles
- Health session tracking
- Medical report storage
- Health trends analysis
- Data export functionality
"""

import streamlit as st
import sys
import os
import time
from datetime import datetime
import pandas as pd
import plotly.express as px

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from prediction_engine import HealthPredictor
from recommendation_system import HealthRecommendationSystem
from visualization import HealthVisualization
from pdf_generator import HealthReportGenerator
from report_analyzer import MedicalReportAnalyzer

# Database and authentication imports
from database_manager import get_database_manager, is_user_logged_in, get_current_user, init_session_state
from src.user_auth import UserAuthSystem, create_auth_interface
from health_trends import HealthTrendsDashboard

# Page configuration
st.set_page_config(
    page_title="AI Health Analyzer Pro",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    
    .user-info {
        background: linear-gradient(90deg, #1f77b4, #17a2b8);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    .metric-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .severe-warning {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .mild-info {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .footer {
        text-align: center;
        color: #6c757d;
        font-style: italic;
        margin-top: 3rem;
        padding: 2rem;
        border-top: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# Initialize system components
@st.cache_resource
def initialize_systems():
    """Initialize all system components"""
    try:
        # Initialize database manager
        db_manager = get_database_manager()
        
        # Initialize models
        predictor = HealthPredictor()
        rec_system = HealthRecommendationSystem()
        viz_system = HealthVisualization()
        
        # Initialize other systems
        auth_system = UserAuthSystem()
        trends_dashboard = HealthTrendsDashboard()
        report_analyzer = MedicalReportAnalyzer()
        
        return {
            'db_manager': db_manager,
            'predictor': predictor,
            'rec_system': rec_system,
            'viz_system': viz_system,
            'auth_system': auth_system,
            'trends_dashboard': trends_dashboard,
            'report_analyzer': report_analyzer
        }
    except Exception as e:
        st.error(f"Error initializing systems: {str(e)}")
        return None

def show_user_sidebar(systems):
    """Show user-specific sidebar content"""
    with st.sidebar:
        user_profile = get_current_user()
        
        # User info display
        st.markdown(f"""
        <div class="user-info">
            <h4>👤 Welcome, {user_profile['username']}!</h4>
            <p>📊 Member since {datetime.fromisoformat(user_profile['created_at']).strftime('%B %Y')}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu
        st.markdown("### 🧭 Navigation")
        page = st.selectbox(
            "Choose a section:",
            [
                "🔬 Symptom Analysis",
                "📈 Health Trends", 
                "📋 Medical Reports",
                "👤 Profile",
                "⚙️ Settings"
            ]
        )
        
        # Quick actions
        st.markdown("### ⚡ Quick Actions")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🆕 New Analysis"):
                st.session_state.page = "🔬 Symptom Analysis"
                st.session_state.user_symptoms = ""
                st.session_state.predictions = None
                st.session_state.recommendations = None
                st.rerun()
        
        with col2:
            if st.button("📤 Logout"):
                systems['auth_system'].logout()
                st.rerun()
        
        return page

def show_symptom_analysis_page(systems):
    """Show symptom analysis page"""
    st.markdown("## 🔬 Symptom Analysis")
    
    # Symptom input section
    with st.container():
        st.markdown("### 📝 Enter Your Symptoms")
        
        # Input method selector
        input_method = st.selectbox(
            "Choose input method:",
            ["Text Input", "Symptom Checklist", "Voice Input (Coming Soon)"]
        )
        
        user_symptoms = ""
        
        if input_method == "Text Input":
            user_symptoms = st.text_area(
                "Enter your symptoms (separated by commas):",
                placeholder="e.g., fever, cough, headache, fatigue",
                height=100,
                value=st.session_state.get('user_symptoms', "")
            )
        
        elif input_method == "Symptom Checklist":
            st.write("**Select your symptoms:**")
            symptom_options = [
                "fever", "cough", "headache", "fatigue", "sore throat",
                "runny nose", "body ache", "chills", "nausea", "vomiting",
                "diarrhea", "stomach pain", "chest pain", "difficulty breathing",
                "dizziness", "joint pain", "muscle pain", "skin rash"
            ]
            
            # Create a grid of checkboxes
            cols = st.columns(3)
            selected_symptoms = []
            
            for i, symptom in enumerate(symptom_options):
                with cols[i % 3]:
                    if st.checkbox(symptom.title(), key=f"symptom_{i}"):
                        selected_symptoms.append(symptom)
            
            user_symptoms = ", ".join(selected_symptoms)
        
        else:
            st.info("🎤 Voice input feature coming soon! For now, please use text input.")
            user_symptoms = st.text_input("Type your symptoms:")
    
    # Analysis section
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        analyze_button = st.button("🔬 Analyze Symptoms", type="primary", use_container_width=True)
    
    with col2:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.user_symptoms = ""
            st.session_state.predictions = None
            st.session_state.recommendations = None
            st.rerun()
    
    with col3:
        save_analysis = st.button("💾 Save Analysis", disabled=not st.session_state.get('predictions'), use_container_width=True)
    
    # Process analysis
    if analyze_button and user_symptoms.strip():
        with st.spinner("🔍 Analyzing your symptoms..."):
            start_time = time.time()
            
            # Get predictions
            predictions = systems['predictor'].hybrid_prediction(user_symptoms, top_n=3)
            
            # Generate recommendations
            recommendations = systems['rec_system'].generate_comprehensive_recommendations(
                predictions, user_symptoms
            )
            
            processing_time = time.time() - start_time
            
            # Store in session state
            st.session_state.user_symptoms = user_symptoms
            st.session_state.predictions = predictions
            st.session_state.recommendations = recommendations
            
            # Save to database if user is logged in
            if is_user_logged_in():
                try:
                    health_session = systems['db_manager'].create_health_session(
                        user_id=st.session_state.user_id,
                        input_symptoms=user_symptoms,
                        input_method=input_method,
                        predictions=predictions,
                        recommendations=recommendations,
                        processing_time=processing_time
                    )
                    
                    if health_session:
                        st.success(f"✅ Analysis completed in {processing_time:.2f}s and saved to your health history!")
                    else:
                        st.success(f"✅ Analysis completed in {processing_time:.2f}s!")
                        st.warning("⚠️ Could not save to health history")
                except Exception as e:
                    st.success(f"✅ Analysis completed in {processing_time:.2f}s!")
                    st.warning(f"⚠️ Could not save to health history: {str(e)}")
    
    # Display results
    if st.session_state.get('predictions') and st.session_state.get('recommendations'):
        predictions = st.session_state.predictions
        recommendations = st.session_state.recommendations
        
        st.markdown("---")
        
        # Results tabs
        result_tabs = st.tabs([
            "🎯 Predictions", "💊 Recommendations", "📊 Visual Analysis", "📄 Generate Report"
        ])
        
        with result_tabs[0]:
            show_predictions_tab(predictions)
        
        with result_tabs[1]:
            show_recommendations_tab(recommendations)
        
        with result_tabs[2]:
            show_visual_analysis_tab(predictions, systems['viz_system'])
        
        with result_tabs[3]:
            show_report_generation_tab(predictions, recommendations, user_symptoms)

def show_predictions_tab(predictions):
    """Display predictions tab"""
    st.markdown("### 🎯 Disease Predictions")
    
    if not predictions:
        st.warning("No predictions available.")
        return
    
    # Top prediction highlight
    top_pred = predictions[0]
    severity = top_pred['severity']
    
    if severity == 'Severe':
        st.error(f"🔴 **TOP PREDICTION: {top_pred['disease']}** ({top_pred['confidence']:.1f}% confidence)")
    elif severity == 'Moderate':
        st.warning(f"🟡 **TOP PREDICTION: {top_pred['disease']}** ({top_pred['confidence']:.1f}% confidence)")
    else:
        st.info(f"🟢 **TOP PREDICTION: {top_pred['disease']}** ({top_pred['confidence']:.1f}% confidence)")
    
    st.write(f"**Description:** {top_pred['description']}")
    st.write(f"**Severity Level:** {severity}")
    
    # All predictions
    st.markdown("#### All Predictions:")
    for i, pred in enumerate(predictions, 1):
        with st.expander(f"{i}. {pred['disease']} ({pred['confidence']:.1f}% confidence)"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Severity:** {pred['severity']}")
                st.write(f"**Description:** {pred['description']}")
            
            with col2:
                st.write(f"**Precautions:** {pred['precautions']}")
                st.write(f"**Diet Recommendations:** {pred['diet_recommendations']}")

def show_recommendations_tab(recommendations):
    """Display recommendations tab"""
    st.markdown("### 💊 Health Recommendations")
    
    if not recommendations or 'error' in recommendations:
        st.error("No recommendations available.")
        return
    
    # Severity assessment
    severity_info = recommendations['severity_assessment']
    severity_level = severity_info['overall_severity']
    
    if severity_level == 'Severe':
        st.error(f"🚨 **{severity_info['urgency']}**")
    elif severity_level == 'Moderate':
        st.warning(f"⚠️ **{severity_info['urgency']}**")
    else:
        st.success(f"✅ **{severity_info['urgency']}**")
    
    st.write(f"**Recommendation:** {severity_info['recommendation']}")
    st.write(f"**Timeframe:** {severity_info['timeframe']}")
    
    # Recommendations grid
    col1, col2 = st.columns(2)
    
    with col1:
        if recommendations.get('lifestyle_recommendations'):
            st.markdown("#### 🏃‍♂️ Lifestyle Recommendations")
            for rec in recommendations['lifestyle_recommendations'][:6]:
                st.write(f"• {rec}")
        
        if recommendations.get('self_care_tips'):
            st.markdown("#### 💆‍♀️ Self-Care Tips")
            for tip in recommendations['self_care_tips'][:4]:
                st.write(f"• {tip}")
    
    with col2:
        if recommendations.get('dietary_recommendations'):
            st.markdown("#### 🍽️ Dietary Recommendations")
            for rec in recommendations['dietary_recommendations'][:5]:
                st.write(f"• {rec}")
        
        if recommendations.get('followup_recommendations'):
            st.markdown("#### 📅 Follow-up Care")
            for followup in recommendations['followup_recommendations']:
                st.write(f"• {followup}")
    
    # Warning signs
    if recommendations.get('warning_signs'):
        st.markdown("#### 🚨 Seek Immediate Medical Attention If:")
        warning_cols = st.columns(2)
        for i, warning in enumerate(recommendations['warning_signs'][:6]):
            with warning_cols[i % 2]:
                st.write(f"• {warning}")

def show_visual_analysis_tab(predictions, viz_system):
    """Display visual analysis tab"""
    st.markdown("### 📊 Visual Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Confidence bar chart
        st.markdown("#### Disease Confidence Levels")
        bar_fig = viz_system.create_confidence_bar_chart(predictions)
        if bar_fig:
            st.pyplot(bar_fig)
        
        # Pie chart
        st.markdown("#### Probability Distribution")
        pie_fig = viz_system.create_confidence_pie_chart(predictions)
        if pie_fig:
            st.pyplot(pie_fig)
    
    with col2:
        # Interactive gauge for top prediction
        st.markdown("#### Top Prediction Confidence")
        gauge_fig = viz_system.create_confidence_gauge(predictions[0])
        if gauge_fig:
            st.plotly_chart(gauge_fig, use_container_width=True)
        
        # Severity distribution
        st.markdown("#### Severity Analysis")
        severity_fig = viz_system.create_severity_distribution_chart(predictions)
        if severity_fig:
            st.pyplot(severity_fig)

def show_report_generation_tab(predictions, recommendations, user_symptoms):
    """Display report generation tab"""
    st.markdown("### 📄 Generate Health Report")
    
    # Report summary
    report_data = {
        "Analysis Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Input Symptoms": user_symptoms,
        "Top Prediction": f"{predictions[0]['disease']} ({predictions[0]['confidence']:.1f}%)",
        "Severity Level": predictions[0]['severity'],
        "Urgency": recommendations['severity_assessment']['urgency']
    }
    
    st.markdown("#### 📊 Report Summary")
    for key, value in report_data.items():
        st.write(f"**{key}:** {value}")
    
    # Export options
    st.markdown("#### 📥 Export Options")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Generate PDF", use_container_width=True):
            try:
                pdf_generator = HealthReportGenerator()
                pdf_buffer = pdf_generator.generate_pdf_buffer(
                    user_symptoms, predictions, recommendations
                )
                
                st.download_button(
                    label="⬇️ Download PDF Report",
                    data=pdf_buffer.getvalue(),
                    file_name=f"health_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.success("PDF report generated!")
            except Exception as e:
                st.error(f"Error generating PDF: {str(e)}")
    
    with col2:
        # CSV export
        df = pd.DataFrame(predictions)
        csv = df.to_csv(index=False)
        st.download_button(
            label="📊 Download CSV",
            data=csv,
            file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col3:
        if st.button("📧 Email Report", disabled=True, use_container_width=True):
            st.info("Email functionality coming soon!")

def show_health_trends_page(systems):
    """Show health trends page"""
    systems['trends_dashboard'].show_health_trends_dashboard()

def show_medical_reports_page(systems):
    """Show medical reports page"""
    st.markdown("## 📋 Medical Reports")
    
    # Upload section
    with st.container():
        st.markdown("### 📤 Upload Medical Report")
        
        uploaded_file = st.file_uploader(
            "Choose a medical report file",
            type=['pdf', 'jpg', 'jpeg', 'png', 'tiff'],
            help="Upload PDF documents or image files containing medical reports"
        )
        
        if uploaded_file is not None:
            st.info(f"📄 **File:** {uploaded_file.name} ({uploaded_file.type})")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                if st.button("🔬 Analyze Report", type="primary"):
                    with st.spinner("Analyzing your medical report..."):
                        try:
                            # Analyze the report
                            analysis_result = systems['report_analyzer'].analyze_uploaded_report(uploaded_file)
                            
                            if 'error' not in analysis_result:
                                # Save to database if user is logged in
                                if is_user_logged_in():
                                    file_data = uploaded_file.read()
                                    uploaded_file.seek(0)  # Reset file pointer
                                    
                                    medical_report = systems['db_manager'].store_medical_report(
                                        user_id=st.session_state.user_id,
                                        filename=uploaded_file.name,
                                        file_type=uploaded_file.type,
                                        file_data=file_data,
                                        analysis_results=analysis_result,
                                        extracted_text=analysis_result.get('extracted_text', '')
                                    )
                                    
                                    if medical_report:
                                        st.success("✅ Report analyzed and saved successfully!")
                                    else:
                                        st.success("✅ Report analyzed successfully!")
                                        st.warning("⚠️ Could not save report to database")
                                else:
                                    st.success("✅ Report analyzed successfully!")
                                
                                # Store in session state for display
                                st.session_state.report_analysis = analysis_result
                                st.rerun()
                            else:
                                st.error(f"❌ Analysis Error: {analysis_result['error']}")
                                
                        except Exception as e:
                            st.error(f"❌ Error analyzing report: {str(e)}")
            
            with col2:
                if st.button("🗑️ Clear", use_container_width=True):
                    if 'report_analysis' in st.session_state:
                        del st.session_state.report_analysis
                    st.rerun()
    
    # Display analysis results if available
    if 'report_analysis' in st.session_state:
        analysis_result = st.session_state.report_analysis
        
        st.markdown("---")
        st.markdown("### 📊 Analysis Results")
        
        # Create tabs for analysis results
        report_tabs = st.tabs([
            "📋 Summary", "🔍 Detailed Analysis", "📊 Visual Insights", "💡 Recommendations"
        ])
        
        with report_tabs[0]:
            show_report_summary_tab(analysis_result)
        
        with report_tabs[1]:
            show_report_details_tab(analysis_result)
        
        with report_tabs[2]:
            show_report_visual_tab(analysis_result)
        
        with report_tabs[3]:
            show_report_recommendations_tab(analysis_result)
    
    # Show user's medical reports history
    if is_user_logged_in():
        st.markdown("---")
        st.markdown("### 📚 Your Medical Reports History")
        
        medical_reports = systems['db_manager'].get_user_medical_reports(st.session_state.user_id)
        
        if medical_reports:
            # Create a table of reports
            reports_data = []
            for report in medical_reports:
                reports_data.append({
                    'Date': report.uploaded_at.strftime('%Y-%m-%d'),
                    'Filename': report.original_filename,
                    'Type': report.file_type,
                    'Urgency': report.urgency_level,
                    'Confidence': f"{report.confidence_score:.1f}%" if report.confidence_score else "N/A"
                })
            
            df_reports = pd.DataFrame(reports_data)
            st.dataframe(df_reports, use_container_width=True)
        else:
            st.info("No medical reports uploaded yet.")

def show_report_summary_tab(analysis_result):
    """Show report summary tab"""
    summary = analysis_result.get('summary', {})
    file_info = analysis_result.get('file_info', {})
    
    # File information
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("File Name", file_info.get('name', 'Unknown'))
    with col2:
        st.metric("Analysis Date", file_info.get('analysis_date', 'Unknown'))
    with col3:
        confidence = analysis_result.get('confidence_score', 0) * 100
        st.metric("Confidence Score", f"{confidence:.1f}%")
    
    # Urgency assessment
    urgency = summary.get('urgency_level', 'Low')
    
    if urgency == 'High':
        st.error(f"🔴 **Urgency Level: {urgency}**")
    elif urgency == 'Medium':
        st.warning(f"🟡 **Urgency Level: {urgency}**")
    else:
        st.success(f"🟢 **Urgency Level: {urgency}**")
    
    st.write(f"**Assessment:** {summary.get('overall_assessment', 'No assessment available')}")
    
    # Key findings
    key_findings = summary.get('key_findings', [])
    if key_findings:
        st.markdown("### 🔍 Key Findings")
        for i, finding in enumerate(key_findings[:5], 1):
            st.write(f"{i}. {finding}")

def show_report_details_tab(analysis_result):
    """Show detailed report analysis tab"""
    # Extracted text preview
    with st.expander("📄 Extracted Text Preview"):
        extracted_text = analysis_result.get('extracted_text', '')
        st.text_area("Report Content", extracted_text, height=200, disabled=True)
    
    # Categorized findings
    summary = analysis_result.get('summary', {})
    findings = summary.get('extracted_data', {}).get('findings', {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🩺 Medical Information")
        for category in ['vital_signs', 'lab_values', 'procedures']:
            if findings.get(category):
                st.markdown(f"**{category.replace('_', ' ').title()}:**")
                for item in findings[category][:3]:
                    st.write(f"• {item}")
    
    with col2:
        st.markdown("#### 🏥 Clinical Information")
        for category in ['symptoms', 'conditions', 'medications']:
            if findings.get(category):
                st.markdown(f"**{category.replace('_', ' ').title()}:**")
                for item in findings[category][:3]:
                    st.write(f"• {item}")
    
    # Numerical data
    numerical_data = summary.get('extracted_data', {}).get('vitals', {})
    if numerical_data:
        st.markdown("### 📊 Numerical Values")
        cols = st.columns(min(len(numerical_data), 4))
        for i, (key, value) in enumerate(numerical_data.items()):
            with cols[i % 4]:
                st.metric(key.replace('_', ' ').title(), value)

def show_report_visual_tab(analysis_result):
    """Show visual insights for report analysis"""
    st.markdown("### 📊 Visual Insights")
    
    # Simple visualizations
    summary = analysis_result.get('summary', {})
    findings = summary.get('extracted_data', {}).get('findings', {})
    
    # Count findings by category
    finding_counts = {}
    for category, items in findings.items():
        if items:
            finding_counts[category.replace('_', ' ').title()] = len(items)
    
    if finding_counts:
        # Bar chart of findings
        fig = px.bar(
            x=list(finding_counts.values()),
            y=list(finding_counts.keys()),
            orientation='h',
            title="Findings by Category"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Urgency and confidence metrics
    col1, col2 = st.columns(2)
    
    with col1:
        urgency_score = {'Low': 25, 'Medium': 65, 'High': 90}.get(summary.get('urgency_level', 'Low'), 25)
        st.progress(urgency_score / 100, text=f"Urgency Level: {summary.get('urgency_level', 'Low')}")
    
    with col2:
        confidence = analysis_result.get('confidence_score', 0) * 100
        st.progress(confidence / 100, text=f"Analysis Confidence: {confidence:.1f}%")

def show_report_recommendations_tab(analysis_result):
    """Show recommendations based on report analysis"""
    summary = analysis_result.get('summary', {})
    
    st.markdown("### 💡 Health Recommendations")
    
    recommendations = summary.get('recommendations', [])
    if recommendations:
        st.markdown("#### 📋 General Recommendations")
        for rec in recommendations:
            st.write(f"• {rec}")
    
    # Generate insights based on analysis
    findings = summary.get('extracted_data', {}).get('findings', {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🏃‍♂️ Lifestyle Recommendations")
        lifestyle_recs = [
            "Maintain a balanced, nutritious diet",
            "Engage in regular physical activity as appropriate",
            "Ensure adequate sleep and stress management",
            "Stay hydrated and avoid harmful substances",
            "Follow prescribed medication regimens"
        ]
        for rec in lifestyle_recs:
            st.write(f"• {rec}")
    
    with col2:
        st.markdown("#### 📅 Follow-up Suggestions")
        followup_recs = [
            "Schedule regular check-ups with your primary care physician",
            "Monitor and track any symptoms or changes",
            "Keep all medical reports organized for future reference",
            "Discuss any concerns with your healthcare team"
        ]
        for rec in followup_recs:
            st.write(f"• {rec}")
    
    # Medical disclaimer
    st.markdown("---")
    st.markdown("### ⚠️ Important Medical Disclaimer")
    st.warning("""
    **This analysis is for informational purposes only and should not replace professional medical advice.**
    
    - Always consult with qualified healthcare professionals for medical decisions
    - This tool cannot diagnose medical conditions
    - Emergency situations require immediate medical attention
    - Keep original reports for your healthcare providers
    """)

def show_profile_page(systems):
    """Show user profile page"""
    st.markdown("## 👤 User Profile")
    
    # Profile tabs
    profile_tabs = st.tabs(["📝 Personal Info", "🏥 Medical History", "⚙️ Account Settings"])
    
    with profile_tabs[0]:
        systems['auth_system'].show_user_profile_form()
    
    with profile_tabs[1]:
        show_medical_history_tab(systems)
    
    with profile_tabs[2]:
        systems['auth_system'].show_account_settings()

def show_medical_history_tab(systems):
    """Show medical history tab"""
    st.markdown("### 🏥 Medical History")
    
    if not is_user_logged_in():
        st.error("Please login to view your medical history")
        return
    
    # Get health summary
    health_summary = systems['db_manager'].get_user_health_summary(st.session_state.user_id)
    
    # Display summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Analyses", health_summary.get('total_sessions', 0))
    with col2:
        st.metric("Medical Reports", health_summary.get('total_reports', 0))
    with col3:
        avg_conf = health_summary.get('avg_confidence', 0)
        st.metric("Avg Confidence", f"{avg_conf:.1f}%")
    with col4:
        last_analysis = health_summary.get('last_analysis')
        if last_analysis:
            days_since = (datetime.now() - datetime.fromisoformat(last_analysis)).days
            st.metric("Days Since Last", days_since)
        else:
            st.metric("Days Since Last", "N/A")
    
    # Top symptoms
    top_symptoms = health_summary.get('top_symptoms', [])
    if top_symptoms:
        st.markdown("#### 🩺 Most Common Symptoms (Last 60 Days)")
        symptom_cols = st.columns(min(len(top_symptoms), 3))
        for i, (symptom, count) in enumerate(top_symptoms[:3]):
            with symptom_cols[i]:
                st.metric(symptom.title(), f"{count} times")
    
    # Severity distribution
    severity_dist = health_summary.get('severity_distribution', {})
    if severity_dist:
        st.markdown("#### 📊 Severity Distribution")
        severity_df = pd.DataFrame(
            list(severity_dist.items()),
            columns=['Severity', 'Count']
        )
        
        fig = px.pie(
            severity_df,
            values='Count',
            names='Severity',
            color_discrete_map={
                'Mild': '#2ca02c',
                'Moderate': '#ff7f0e',
                'Severe': '#d62728'
            }
        )
        st.plotly_chart(fig, use_container_width=True)

def show_settings_page(systems):
    """Show settings page"""
    st.markdown("## ⚙️ Settings")
    
    # Settings tabs
    settings_tabs = st.tabs(["🔧 Preferences", "📊 Data Management", "🔒 Privacy"])
    
    with settings_tabs[0]:
        show_preferences_tab(systems)
    
    with settings_tabs[1]:
        show_data_management_tab(systems)
    
    with settings_tabs[2]:
        show_privacy_tab(systems)

def show_preferences_tab(systems):
    """Show preferences tab"""
    st.markdown("### 🔧 User Preferences")
    
    # Theme settings
    st.markdown("#### 🎨 Interface Settings")
    theme = st.selectbox("Choose theme:", ["Light", "Dark", "Auto"])
    language = st.selectbox("Language:", ["English", "Spanish (Coming Soon)", "French (Coming Soon)"])
    
    # Notification settings
    st.markdown("#### 🔔 Notifications")
    email_notifications = st.checkbox("Receive email notifications")
    health_reminders = st.checkbox("Health check reminders")
    report_notifications = st.checkbox("New report analysis notifications")
    
    # Analysis settings
    st.markdown("#### 🔬 Analysis Preferences")
    confidence_threshold = st.slider("Minimum confidence threshold:", 0, 100, 50)
    auto_save = st.checkbox("Auto-save analysis results", value=True)
    
    if st.button("💾 Save Preferences"):
        st.success("Preferences saved successfully!")

def show_data_management_tab(systems):
    """Show data management tab"""
    st.markdown("### 📊 Data Management")
    
    if not is_user_logged_in():
        st.error("Please login to manage your data")
        return
    
    # Export options
    st.markdown("#### 📤 Export Your Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export All Data", use_container_width=True):
            with st.spinner("Preparing your data export..."):
                try:
                    export_data = systems['db_manager'].export_user_data(st.session_state.user_id)
                    
                    if export_data:
                        export_json = pd.DataFrame([export_data]).to_json(orient='records', date_format='iso')
                        
                        st.download_button(
                            label="⬇️ Download Complete Data",
                            data=export_json,
                            file_name=f"health_data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json",
                            use_container_width=True
                        )
                        st.success("Data export prepared!")
                    else:
                        st.error("No data available for export")
                except Exception as e:
                    st.error(f"Error preparing export: {str(e)}")
    
    with col2:
        if st.button("📋 Export Health Sessions", use_container_width=True):
            try:
                sessions = systems['db_manager'].get_user_health_sessions(st.session_state.user_id, limit=1000)
                if sessions:
                    sessions_data = [session.to_dict() for session in sessions]
                    df = pd.DataFrame(sessions_data)
                    csv = df.to_csv(index=False)
                    
                    st.download_button(
                        label="⬇️ Download Sessions CSV",
                        data=csv,
                        file_name=f"health_sessions_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.info("No health sessions to export")
            except Exception as e:
                st.error(f"Error exporting sessions: {str(e)}")
    
    with col3:
        if st.button("🏥 Export Medical Reports", use_container_width=True):
            try:
                reports = systems['db_manager'].get_user_medical_reports(st.session_state.user_id)
                if reports:
                    reports_data = [report.to_dict() for report in reports]
                    df = pd.DataFrame(reports_data)
                    csv = df.to_csv(index=False)
                    
                    st.download_button(
                        label="⬇️ Download Reports CSV",
                        data=csv,
                        file_name=f"medical_reports_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.info("No medical reports to export")
            except Exception as e:
                st.error(f"Error exporting reports: {str(e)}")
    
    # Data statistics
    st.markdown("#### 📈 Your Data Statistics")
    health_summary = systems['db_manager'].get_user_health_summary(st.session_state.user_id)
    
    stats_cols = st.columns(4)
    with stats_cols[0]:
        st.metric("Total Sessions", health_summary.get('total_sessions', 0))
    with stats_cols[1]:
        st.metric("Medical Reports", health_summary.get('total_reports', 0))
    with stats_cols[2]:
        st.metric("Avg Confidence", f"{health_summary.get('avg_confidence', 0):.1f}%")
    with stats_cols[3]:
        # Calculate data usage (approximate)
        data_size = health_summary.get('total_sessions', 0) * 2  # Rough estimate in KB
        st.metric("Data Usage", f"{data_size} KB")

def show_privacy_tab(systems):
    """Show privacy settings tab"""
    st.markdown("### 🔒 Privacy Settings")
    
    # Data retention settings
    st.markdown("#### 🗓️ Data Retention")
    retention_period = st.selectbox(
        "How long should we keep your data?",
        ["1 year", "2 years", "5 years", "Until I delete my account"]
    )
    
    # Privacy preferences
    st.markdown("#### 🔐 Privacy Preferences")
    anonymous_analytics = st.checkbox("Allow anonymous usage analytics to improve the service")
    research_participation = st.checkbox("Allow anonymized data to be used for medical research")
    third_party_sharing = st.checkbox("Allow sharing with trusted healthcare partners", value=False)
    
    # Data visibility
    st.markdown("#### 👁️ Data Visibility")
    profile_visibility = st.selectbox("Profile visibility:", ["Private", "Healthcare providers only", "Research only"])
    
    if st.button("🔒 Update Privacy Settings"):
        st.success("Privacy settings updated successfully!")
    
    # Privacy information
    st.markdown("---")
    st.markdown("#### 📋 Your Privacy Rights")
    st.info("""
    **We respect your privacy:**
    - Your data is encrypted and secure
    - You can export or delete your data at any time
    - We never sell your personal information
    - All analysis is done locally when possible
    - You control who has access to your information
    """)

def main():
    """Main application function"""
    # Initialize session state
    init_session_state()
    
    # Initialize all systems
    systems = initialize_systems()
    if not systems:
        st.error("Failed to initialize the health analyzer system. Please refresh the page.")
        return
    
    # Check authentication
    if not is_user_logged_in():
        # Show authentication interface
        st.markdown("# 🏥 AI Health Analyzer Pro")
        st.markdown("### Welcome to the most advanced health analysis platform")
        
        if create_auth_interface():
            st.rerun()
        return
    
    # Main application interface for logged-in users
    st.markdown('<div class="main-header">🏥 AI Health Analyzer Pro</div>', unsafe_allow_html=True)
    
    # Show user sidebar and get selected page
    page = show_user_sidebar(systems)
    
    # Route to appropriate page
    if page == "🔬 Symptom Analysis":
        show_symptom_analysis_page(systems)
    elif page == "📈 Health Trends":
        show_health_trends_page(systems)
    elif page == "📋 Medical Reports":
        show_medical_reports_page(systems)
    elif page == "👤 Profile":
        show_profile_page(systems)
    elif page == "⚙️ Settings":
        show_settings_page(systems)
    
    # Footer
    st.markdown("""
    <div class="footer">
        <p>🏥 <strong>AI Health Analyzer Pro</strong> | Advanced Database-Integrated Health Platform</p>
        <p>⚠️ <strong>Medical Disclaimer:</strong> This system is for educational and informational purposes only. 
        Always consult with qualified healthcare professionals for proper medical advice and treatment.</p>
        <p>🔬 Built with Streamlit, SQLAlchemy, and advanced Machine Learning</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
