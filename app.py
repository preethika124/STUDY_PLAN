import streamlit as st
import pandas as pd
from scheduler import StudyScheduler
import io

def main():
    st.set_page_config(
        page_title="AI Study Schedule Planner",
        page_icon="📚",
        layout="wide"
    )
    
    st.title("📚 AI Study Schedule Planner")
    st.markdown("Generate an intelligent day-wise study schedule based on your syllabus, timeline, and difficulty preferences.")
    
    # Create columns for better layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Subject name input
        subject_name = st.text_input(
            "Subject Name",
            placeholder="e.g., Mathematics, Physics, History"
        )
        
        # Syllabus content input
        syllabus_content = st.text_area(
            "Syllabus Content",
            height=300,
            placeholder="""Enter your syllabus topics, one per line or separated by bullet points. For example:

• Linear Algebra
• Calculus I
• Probability Theory
• Statistics
• Graph Theory

Or:

Chapter 1: Introduction to Algorithms
Chapter 2: Data Structures
Chapter 3: Sorting Algorithms
Chapter 4: Graph Algorithms
Chapter 5: Dynamic Programming""",
            help="Enter topics separated by new lines, bullet points, or chapters"
        )
    
    with col2:
        st.markdown("### ⚙️ Study Parameters")
        
        # Days until exam
        days_until_exam = st.number_input(
            "Days Until Exam",
            min_value=1,
            max_value=365,
            value=30,
            help="Number of days available for studying"
        )
        
        # Difficulty level
        difficulty_level = st.selectbox(
            "Difficulty Level",
            options=["Easy", "Medium", "Hard"],
            index=1,
            help="Easy: Basic review, Medium: Balanced study, Hard: Intensive preparation"
        )
        
        # Generate button
        generate_schedule = st.button(
            "🚀 Generate Study Schedule",
            type="primary",
            use_container_width=True
        )
    
    # Process and display results
    if generate_schedule:
        if not subject_name.strip():
            st.error("❌ Please enter a subject name.")
            return
            
        if not syllabus_content.strip():
            st.error("❌ Please enter syllabus content.")
            return
        
        try:
            # Initialize scheduler
            scheduler = StudyScheduler()
            
            # Generate schedule
            with st.spinner("🤖 AI is creating your personalized study schedule..."):
                schedule_df = scheduler.create_schedule(
                    syllabus_content=syllabus_content,
                    days_available=days_until_exam,
                    difficulty_level=difficulty_level
                )
            
            if schedule_df is not None and not schedule_df.empty:
                st.success(f"✅ Study schedule generated successfully for **{subject_name}**!")
                
                # Display schedule
                st.markdown("### 📅 Your Personalized Study Schedule")
                
                # Add some metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Topics", len(scheduler.get_unique_topics()))
                with col2:
                    st.metric("Study Days", days_until_exam)
                with col3:
                    st.metric("Difficulty Level", difficulty_level)
                
                # Display the schedule table
                st.dataframe(
                    schedule_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download button
                csv_buffer = io.StringIO()
                schedule_df.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()
                
                st.download_button(
                    label="📥 Download Schedule as CSV",
                    data=csv_data,
                    file_name=f"{subject_name.replace(' ', '_').lower()}_study_schedule.csv",
                    mime="text/csv",
                    use_container_width=True
                )
                
                # Study tips based on difficulty
                st.markdown("### 💡 Study Tips")
                tips = scheduler.get_study_tips(difficulty_level)
                for tip in tips:
                    st.info(tip)
                    
            else:
                st.error("❌ Could not generate schedule. Please check your input and try again.")
                
        except Exception as e:
            st.error(f"❌ An error occurred while generating the schedule: {str(e)}")
            st.info("💡 Try simplifying your syllabus content or reducing the number of topics.")

if __name__ == "__main__":
    main()
