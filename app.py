import streamlit as st
import json
import os
from datetime import datetime
import random
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO
import base64

# Page configuration
st.set_page_config(
    page_title="Edu_salone - Education for All",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .login-card {
        background: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        margin: 20px 0;
    }
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .achievement-badge {
        display: inline-block;
        background: gold;
        padding: 8px 20px;
        border-radius: 25px;
        margin: 5px;
        font-weight: bold;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize default school and admin
if 'schools' not in st.session_state:
    st.session_state.schools = {
        'Demo School': {
            'logo': None,
            'admin': {'username': 'admin', 'password': 'admin123', 'name': 'Admin User'},
            'teachers': {
                'teacher1': {'password': 'teacher123', 'name': 'John Teacher', 'subjects': ['Mathematics', 'Science']}
            },
            'students': {},
            'courses': {
                'Mathematics': {
                    'lessons': [
                        {
                            'id': 'math_1',
                            'title': 'Introduction to Algebra',
                            'content': 'Learn basic algebraic concepts and equations',
                            'files': [],
                            'quiz': [
                                {'q': 'What is 2x + 3 = 7? Solve for x', 'options': ['2', '3', '4', '5'], 'correct': 0},
                                {'q': 'Simplify: 3x + 2x', 'options': ['5x', '6x', '5x²', '6'], 'correct': 0}
                            ]
                        }
                    ]
                },
                'Science': {
                    'lessons': [
                        {
                            'id': 'sci_1',
                            'title': 'The Scientific Method',
                            'content': 'Understanding observation, hypothesis, and experimentation',
                            'files': [],
                            'quiz': [
                                {'q': 'What is the first step of the scientific method?', 'options': ['Hypothesis', 'Observation', 'Experiment', 'Conclusion'], 'correct': 1}
                            ]
                        }
                    ]
                }
            },
            'analytics': {
                'total_students': 0,
                'total_lessons': 2,
                'completed_lessons': 0,
                'active_students': 0
            }
        }
    }

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_type = None
    st.session_state.username = None
    st.session_state.school_name = None
    st.session_state.current_view = 'home'

# AI Chatbot function (simple rule-based for offline)
def ai_chatbot(question):
    question = question.lower()
    
    responses = {
        'hello': "Hello! I'm here to help you with your learning. How can I assist you today?",
        'help': "I can help you with:\n- Understanding lessons\n- Answering questions about courses\n- Study tips\n- Technical support\nWhat do you need?",
        'courses': f"Available courses: {', '.join(st.session_state.schools[st.session_state.school_name]['courses'].keys())}",
        'progress': "You can check your progress in the Dashboard section!",
        'teacher': "To contact a teacher, please use the messaging system or ask your admin.",
        'study': "Here are some study tips:\n1. Review notes daily\n2. Practice problems regularly\n3. Ask questions when confused\n4. Take breaks during study sessions",
    }
    
    for key in responses:
        if key in question:
            return responses[key]
    
    return "I'm here to help! Could you rephrase your question? Try asking about courses, progress, study tips, or say 'help' to see what I can do."

# Save/Load functions
def save_data():
    try:
        with open('edu_salone_data.json', 'w') as f:
            # Convert data to JSON-serializable format
            data_to_save = st.session_state.schools.copy()
            json.dump(data_to_save, f)
    except Exception as e:
        st.error(f"Error saving data: {e}")

def load_data():
    try:
        if os.path.exists('edu_salone_data.json'):
            with open('edu_salone_data.json', 'r') as f:
                st.session_state.schools = json.load(f)
    except Exception as e:
        st.error(f"Error loading data: {e}")

# Load data on startup
load_data()

# LOGIN SCREEN
if not st.session_state.logged_in:
    st.markdown('<div class="main-header"><h1>🎓 Edu_salone</h1><p>Education for Everyone, Everywhere - Sierra Leone</p></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 🔐 Login")
        
        # School selection
        school_name = st.selectbox("Select School:", list(st.session_state.schools.keys()))
        
        # User type selection
        user_type = st.selectbox("Login as:", ["Student", "Teacher", "Admin"])
        
        # Login form
        username = st.text_input("Username:")
        password = st.text_input("Password:", type="password")
        
        if st.button("🚀 Login", type="primary", use_container_width=True):
            school = st.session_state.schools[school_name]
            
            if user_type == "Admin":
                if username == school['admin']['username'] and password == school['admin']['password']:
                    st.session_state.logged_in = True
                    st.session_state.user_type = 'admin'
                    st.session_state.username = username
                    st.session_state.school_name = school_name
                    st.success("✅ Admin login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid admin credentials")
            
            elif user_type == "Teacher":
                if username in school['teachers'] and school['teachers'][username]['password'] == password:
                    st.session_state.logged_in = True
                    st.session_state.user_type = 'teacher'
                    st.session_state.username = username
                    st.session_state.school_name = school_name
                    st.success("✅ Teacher login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid teacher credentials")
            
            elif user_type == "Student":
                if username in school['students'] and school['students'][username]['password'] == password:
                    st.session_state.logged_in = True
                    st.session_state.user_type = 'student'
                    st.session_state.username = username
                    st.session_state.school_name = school_name
                    st.success("✅ Student login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid student credentials")
    
    with col2:
        st.markdown("### 📋 Demo Credentials")
        st.info("""
        **Demo School**
        
        **Admin:**
        - Username: `admin`
        - Password: `admin123`
        
        **Teacher:**
        - Username: `teacher1`
        - Password: `teacher123`
        
        **Student:**
        - Register as new student
        """)
        
        # Student Registration
        with st.expander("📝 New Student Registration"):
            reg_name = st.text_input("Full Name:", key="reg_name")
            reg_username = st.text_input("Choose Username:", key="reg_username")
            reg_password = st.text_input("Choose Password:", type="password", key="reg_password")
            
            if st.button("Register"):
                if reg_name and reg_username and reg_password:
                    if reg_username not in st.session_state.schools[school_name]['students']:
                        st.session_state.schools[school_name]['students'][reg_username] = {
                            'password': reg_password,
                            'name': reg_name,
                            'points': 0,
                            'completed_lessons': [],
                            'achievements': []
                        }
                        save_data()
                        st.success("✅ Registration successful! You can now login.")
                        st.rerun()
                    else:
                        st.error("Username already exists")
                else:
                    st.error("Please fill all fields")

# MAIN APPLICATION (After Login)
else:
    school = st.session_state.schools[st.session_state.school_name]
    
    # Header with school logo
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown(f'<div class="main-header"><h1>🎓 {st.session_state.school_name}</h1><p>{st.session_state.user_type.title()} Portal</p></div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        if st.session_state.user_type == 'admin':
            st.success(f"👤 Admin: {school['admin']['name']}")
        elif st.session_state.user_type == 'teacher':
            st.success(f"👨‍🏫 Teacher: {school['teachers'][st.session_state.username]['name']}")
        else:
            st.success(f"👨‍🎓 Student: {school['students'][st.session_state.username]['name']}")
        
        st.markdown("---")
        
        # Navigation based on user type
        if st.session_state.user_type == 'admin':
            menu = st.radio("📋 Menu", [
                "🏠 Dashboard",
                "👥 Manage Users",
                "📚 Manage Courses",
                "📊 Analytics",
                "🎨 School Settings",
                "💬 AI Assistant"
            ])
        elif st.session_state.user_type == 'teacher':
            menu = st.radio("📋 Menu", [
                "🏠 Dashboard",
                "📚 My Courses",
                "➕ Add Lesson",
                "📤 Upload Files",
                "📊 Student Progress",
                "💬 AI Assistant"
            ])
        else:  # student
            menu = st.radio("📋 Menu", [
                "🏠 Home",
                "📖 My Courses",
                "📊 My Progress",
                "🏆 Achievements",
                "💬 AI Assistant"
            ])
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_type = None
            st.rerun()
    
    # ADMIN PORTAL
    if st.session_state.user_type == 'admin':
        if menu == "🏠 Dashboard":
            st.header("📊 Admin Dashboard")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown('<div class="stat-card"><h3>👥</h3><h2>' + str(len(school['students'])) + '</h2><p>Students</p></div>', unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="stat-card"><h3>👨‍🏫</h3><h2>' + str(len(school['teachers'])) + '</h2><p>Teachers</p></div>', unsafe_allow_html=True)
            with col3:
                st.markdown('<div class="stat-card"><h3>📚</h3><h2>' + str(len(school['courses'])) + '</h2><p>Courses</p></div>', unsafe_allow_html=True)
            with col4:
                total_lessons = sum(len(course['lessons']) for course in school['courses'].values())
                st.markdown('<div class="stat-card"><h3>📝</h3><h2>' + str(total_lessons) + '</h2><p>Lessons</p></div>', unsafe_allow_html=True)
        
        elif menu == "👥 Manage Users":
            st.header("👥 User Management")
            
            tab1, tab2 = st.tabs(["Teachers", "Students"])
            
            with tab1:
                st.subheader("➕ Add New Teacher")
                col1, col2, col3 = st.columns(3)
                with col1:
                    t_name = st.text_input("Teacher Name:")
                with col2:
                    t_username = st.text_input("Username:")
                with col3:
                    t_password = st.text_input("Password:", type="password")
                
                t_subjects = st.multiselect("Subjects:", list(school['courses'].keys()))
                
                if st.button("Add Teacher"):
                    if t_name and t_username and t_password:
                        school['teachers'][t_username] = {
                            'password': t_password,
                            'name': t_name,
                            'subjects': t_subjects
                        }
                        save_data()
                        st.success(f"✅ Teacher {t_name} added!")
                        st.rerun()
                
                st.markdown("---")
                st.subheader("Current Teachers")
                for username, teacher in school['teachers'].items():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**{teacher['name']}** - {username}")
                        st.caption(f"Subjects: {', '.join(teacher['subjects'])}")
                    with col2:
                        if st.button("🗑️", key=f"del_teacher_{username}"):
                            del school['teachers'][username]
                            save_data()
                            st.rerun()
            
            with tab2:
                st.subheader("Students")
                for username, student in school['students'].items():
                    col1, col2, col3 = st.columns([2, 2, 1])
                    with col1:
                        st.write(f"**{student['name']}**")
                    with col2:
                        st.write(f"Points: {student['points']}")
                    with col3:
                        if st.button("🗑️", key=f"del_student_{username}"):
                            del school['students'][username]
                            save_data()
                            st.rerun()
        
        elif menu == "📚 Manage Courses":
            st.header("📚 Course Management")
            
            # Add new course
            with st.expander("➕ Add New Course"):
                new_course = st.text_input("Course Name:")
                if st.button("Create Course"):
                    if new_course and new_course not in school['courses']:
                        school['courses'][new_course] = {'lessons': []}
                        save_data()
                        st.success(f"✅ Course '{new_course}' created!")
                        st.rerun()
            
            # Display courses
            for course_name, course_data in school['courses'].items():
                with st.expander(f"📘 {course_name} ({len(course_data['lessons'])} lessons)"):
                    for lesson in course_data['lessons']:
                        st.write(f"**{lesson['title']}**")
                        st.caption(lesson['content'])
                        if lesson.get('files'):
                            st.write(f"📎 Files: {len(lesson['files'])}")
        
        elif menu == "📊 Analytics":
            st.header("📊 School Analytics")
            
            # Student Progress Chart
            if school['students']:
                student_names = [s['name'] for s in school['students'].values()]
                student_points = [s['points'] for s in school['students'].values()]
                
                fig = px.bar(x=student_names, y=student_points, 
                            labels={'x': 'Students', 'y': 'Points'},
                            title='Student Performance')
                st.plotly_chart(fig, use_container_width=True)
            
            # Course Completion
            total_lessons = sum(len(course['lessons']) for course in school['courses'].values())
            completed = sum(len(s['completed_lessons']) for s in school['students'].values())
            
            fig2 = go.Figure(data=[go.Pie(labels=['Completed', 'Remaining'], 
                                          values=[completed, total_lessons * len(school['students']) - completed])])
            fig2.update_layout(title='Overall Course Completion')
            st.plotly_chart(fig2, use_container_width=True)
        
        elif menu == "🎨 School Settings":
            st.header("🎨 School Settings")
            
            # School name
            new_name = st.text_input("School Name:", value=st.session_state.school_name)
            
            # Logo upload
            st.subheader("Upload School Logo")
            uploaded_logo = st.file_uploader("Choose logo image", type=['png', 'jpg', 'jpeg'])
            
            if st.button("💾 Save Settings"):
                if new_name != st.session_state.school_name:
                    # Rename school
                    st.session_state.schools[new_name] = st.session_state.schools.pop(st.session_state.school_name)
                    st.session_state.school_name = new_name
                
                if uploaded_logo:
                    # Save logo
                    school['logo'] = base64.b64encode(uploaded_logo.read()).decode()
                
                save_data()
                st.success("✅ Settings saved!")
                st.rerun()
    
    # TEACHER PORTAL
    elif st.session_state.user_type == 'teacher':
        teacher = school['teachers'][st.session_state.username]
        
        if menu == "🏠 Dashboard":
            st.header("👨‍🏫 Teacher Dashboard")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("My Subjects", len(teacher['subjects']))
            with col2:
                total_lessons = sum(len(school['courses'][subj]['lessons']) 
                                  for subj in teacher['subjects'] if subj in school['courses'])
                st.metric("Total Lessons", total_lessons)
            with col3:
                st.metric("Students", len(school['students']))
        
        elif menu == "📚 My Courses":
            st.header("📚 My Courses")
            
            for subject in teacher['subjects']:
                if subject in school['courses']:
                    with st.expander(f"📘 {subject}"):
                        for lesson in school['courses'][subject]['lessons']:
                            st.write(f"**{lesson['title']}**")
                            st.caption(lesson['content'])
        
        elif menu == "➕ Add Lesson":
            st.header("➕ Add New Lesson")
            
            subject = st.selectbox("Select Subject:", teacher['subjects'])
            lesson_title = st.text_input("Lesson Title:")
            lesson_content = st.text_area("Lesson Content:", height=200)
            
            st.subheader("Quiz Questions")
            num_questions = st.number_input("Number of questions:", 1, 10, 2)
            
            quiz = []
            for i in range(num_questions):
                st.markdown(f"**Question {i+1}**")
                q = st.text_input(f"Question:", key=f"q_{i}")
                opts = []
                for j in range(4):
                    opt = st.text_input(f"Option {j+1}:", key=f"q_{i}_opt_{j}")
                    opts.append(opt)
                correct = st.selectbox("Correct answer:", [1,2,3,4], key=f"q_{i}_correct") - 1
                
                if q and all(opts):
                    quiz.append({'q': q, 'options': opts, 'correct': correct})
            
            if st.button("💾 Save Lesson"):
                if lesson_title and lesson_content and len(quiz) == num_questions:
                    lesson_id = f"{subject.lower()[:3]}_{len(school['courses'][subject]['lessons']) + 1}"
                    school['courses'][subject]['lessons'].append({
                        'id': lesson_id,
                        'title': lesson_title,
                        'content': lesson_content,
                        'files': [],
                        'quiz': quiz
                    })
                    save_data()
                    st.success("✅ Lesson saved!")
                    st.balloons()
                    st.rerun()
        
        elif menu == "📤 Upload Files":
            st.header("📤 Upload Learning Materials")
            
            subject = st.selectbox("Select Subject:", teacher['subjects'])
            if subject in school['courses'] and school['courses'][subject]['lessons']:
                lesson = st.selectbox("Select Lesson:", 
                                    [l['title'] for l in school['courses'][subject]['lessons']])
                
                uploaded_file = st.file_uploader("Upload file (PDF, DOCX, images)")
                
                if uploaded_file and st.button("Upload"):
                    # Find lesson and add file
                    for les in school['courses'][subject]['lessons']:
                        if les['title'] == lesson:
                            if 'files' not in les:
                                les['files'] = []
                            les['files'].append({
                                'name': uploaded_file.name,
                                'data': base64.b64encode(uploaded_file.read()).decode(),
                                'type': uploaded_file.type
                            })
                            save_data()
                            st.success(f"✅ File uploaded to {lesson}!")
                            break
        
        elif menu == "📊 Student Progress":
            st.header("📊 Student Progress")
            
            if school['students']:
                for username, student in school['students'].items():
                    with st.expander(f"👨‍🎓 {student['name']}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Points", student['points'])
                        with col2:
                            st.metric("Completed Lessons", len(student['completed_lessons']))
                        
                        if student['completed_lessons']:
                            st.write("**Completed:**")
                            st.write(", ".join(student['completed_lessons']))
            else:
                st.info("No students enrolled yet")
    
    # STUDENT PORTAL
    else:  # student
        student = school['students'][st.session_state.username]
        
        if menu == "🏠 Home":
            st.header(f"Welcome back, {student['name']}! 👋")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🏆 Total Points", student['points'])
            with col2:
                st.metric("✅ Completed", len(student['completed_lessons']))
            with col3:
                st.metric("🎯 Achievements", len(student.get('achievements', [])))
            
            st.markdown("---")
            st.subheader("📚 Available Courses")
            for course_name in school['courses'].keys():
                st.button(f"📘 {course_name}", use_container_width=True)
        
        elif menu == "📖 My Courses":
            st.header("📖 My Courses")
            
            for course_name, course_data in school['courses'].items():
                with st.expander(f"📘 {course_name}"):
                    for lesson in course_data['lessons']:
                        is_completed = lesson['id'] in student['completed_lessons']
                        
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            status = "✅" if is_completed else "📝"
                            st.write(f"{status} **{lesson['title']}**")
                            st.caption(lesson['content'])
                        with col2:
                            if not is_completed:
                                if st.button("Start", key=f"start_{lesson['id']}"):
                                    st.session_state.current_lesson = lesson
                                    st.session_state.current_course = course_name
                                    st.session_state.quiz_mode = True
                                    st.rerun()
                            else:
                                st.success("Done!")
            
            # Quiz Mode
            if 'quiz_mode' in st.session_state and st.session_state.quiz_mode:
                st.markdown("---")
                lesson = st.session_state.current_lesson
                
                st.header(f"📝 {lesson['title']}")
                st.info(lesson['content'])
                
                if 'quiz_answers' not in st.session_state:
                    st.session_state.quiz_answers = {}
                
                if not st.session_state.get('quiz_submitted'):
                    for i, q in enumerate(lesson['quiz']):
                        st.write(f"**Q{i+1}: {q['q']}**")
                        ans = st.radio("", q['options'], key=f"quiz_{i}")
                        st.session_state.quiz_answers[i] = q['options'].index(ans)
                    
                    if st.button("Submit Quiz", type="primary"):
                        st.session_state.quiz_submitted = True
                        st.rerun()
                else:
                    correct = sum(1 for i, q in enumerate(lesson['quiz']) 
                                if st.session_state.quiz_answers.get(i) == q['correct'])
                    score = (correct / len(lesson['quiz'])) * 100
                    
                    if score >= 70:
                        st.success(f"🎉 Passed! Score: {score:.0f}%")
                        if lesson['id'] not in student['completed_lessons']:
                            student['completed_lessons'].append(lesson['id'])
                            student['points'] += 10
                            save_data()
                        st.balloons()
                    else:
                        st.warning(f"Score: {score:.0f}%. Need 70% to pass.")
                    
                    if st.button("Back to Courses"):
                        st.session_state.quiz_mode = False
                        st.session_state.quiz_submitted = False
                        st.rerun()
        
        elif menu == "📊 My Progress":
            st.header("📊 My Progress")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Points", student['points'])
                st.metric("Lessons Completed", len(student['completed_lessons']))
            
            # Progress by course
            st.subheader("Progress by Course")
            for course_name, course_data in school['courses'].items():
                total = len(course_data['lessons'])
                completed = sum(1 for l in course_data['lessons'] 
                              if l['id'] in student['completed_lessons'])
                progress = completed / total if total > 0 else 0
                
                st.write(f"**{course_name}**")
                st.progress(progress)
                st.caption(f"{completed}/{total} lessons")
        
        elif menu == "🏆 Achievements":
            st.header("🏆 Your Achievements")
            
            achievements = student.get('achievements', [])
            if achievements:
                for ach in achievements:
                    st.markdown(f'<div class="achievement-badge">{ach}</div>', unsafe_allow_html=True)
            else:
                st.info("Complete lessons to earn achievements!")
    
    # AI ASSISTANT (Available to all)
    if menu == "💬 AI Assistant":
        st.header("💬 AI Learning Assistant")
        st.info("Ask me anything about your courses, studying, or the platform!")
        
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Display chat history
        for chat in st.session_state.chat_history:
            if chat['type'] == 'user':
                st.markdown(f"**You:** {chat['message']}")
            else:
                st.markdown(f"**🤖 Assistant:** {chat['message']}")
            st.markdown("---")
        
        # Chat input
        user_question = st.text_input("Type your question:", key="chat_input")
        
        if st.button("Send"):
            if user_question:
                st.session_state.chat_history.append({'type': 'user', 'message': user_question})
                response = ai_chatbot(user_question)
                st.session_state.chat_history.append({'type': 'bot', 'message': response})
                st.rerun()

# Footer
st.markdown("---")
st.caption("🌍 Edu_salone - Education for Everyone, Everywhere | Sierra Leone | Made with ❤️")
