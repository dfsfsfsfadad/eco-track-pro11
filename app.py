import streamlit as st
import pandas as pd
import plotly.express as px
from database import (
    init_db, register_user, login_user, save_calculation, 
    get_user_history, get_user_stats, get_user_progress,
    get_achievements, get_daily_tip, get_leaderboard, 
    get_user_rank, get_total_users, get_user_points
)
from ai_consultant import EcoConsultant
from datetime import datetime
import time

# Настройка страницы
st.set_page_config(
    page_title="🌱 EcoTrack Pro",
    page_icon="🌍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Инициализация БД
init_db()

# Session State
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = "login"
if 'ai_consultant' not in st.session_state:
    st.session_state.ai_consultant = EcoConsultant()
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []
if 'chat_open' not in st.session_state:
    st.session_state.chat_open = False
if 'api_key_saved' not in st.session_state:
    st.session_state.api_key_saved = False
if 'last_result' not in st.session_state:
    st.session_state.last_result = None
if 'new_achievements' not in st.session_state:
    st.session_state.new_achievements = []
if 'show_leaderboard' not in st.session_state:
    st.session_state.show_leaderboard = False

# ============== 🎨 ULTRA MODERN DESIGN ==============
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
        box-sizing: border-box;
    }
    
    .stApp {
        background: linear-gradient(-45deg, #1a1a2e, #16213e, #0f3460, #533483, #1a1a2e);
        background-size: 500% 500%;
        animation: gradientFlow 20s ease infinite;
    }
    
    @keyframes gradientFlow {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .earth-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }
    
    .earth {
        position: absolute;
        font-size: 4rem;
        opacity: 0.15;
        animation: rotateEarth 20s linear infinite, floatEarth 15s ease-in-out infinite;
        filter: drop-shadow(0 0 20px rgba(0, 217, 255, 0.5));
    }
    
    @keyframes rotateEarth {
        0% { transform: rotate(0deg) scale(1); }
        50% { transform: rotate(180deg) scale(1.2); }
        100% { transform: rotate(360deg) scale(1); }
    }
    
    @keyframes floatEarth {
        0%, 100% { transform: translateY(0) rotate(0deg); }
        25% { transform: translateY(-30px) rotate(90deg); }
        50% { transform: translateY(-60px) rotate(180deg); }
        75% { transform: translateY(-30px) rotate(270deg); }
    }
    
    .earth-1 { left: 5%; top: 10%; animation-delay: 0s; font-size: 5rem; }
    .earth-2 { left: 20%; top: 60%; animation-delay: 2s; font-size: 3rem; }
    .earth-3 { left: 50%; top: 30%; animation-delay: 4s; font-size: 6rem; }
    .earth-4 { left: 70%; top: 70%; animation-delay: 6s; font-size: 4rem; }
    .earth-5 { left: 85%; top: 20%; animation-delay: 8s; font-size: 3.5rem; }
    .earth-6 { left: 40%; top: 80%; animation-delay: 10s; font-size: 4.5rem; }
    .earth-7 { left: 15%; top: 40%; animation-delay: 12s; font-size: 3rem; }
    .earth-8 { left: 90%; top: 50%; animation-delay: 14s; font-size: 5rem; }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 2.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.3);
        animation: glassSlideUp 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    @keyframes glassSlideUp {
        from { opacity: 0; transform: translateY(60px) scale(0.95); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    
    h1 {
        font-size: 2.8rem !important;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(135deg, #00d9ff, #00ff88);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 10px !important;
    }
    
    h2 {
        font-size: 1.8rem !important;
        font-weight: 700;
        color: #ffffff !important;
        text-align: center;
        margin-bottom: 20px !important;
    }
    
    h3 {
        font-size: 1.3rem !important;
        font-weight: 600;
        color: #00d9ff !important;
        margin-top: 25px !important;
    }
    
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 2px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 14px !important;
        padding: 16px 20px !important;
        font-size: 15px !important;
        color: #ffffff !important;
        transition: all 0.4s ease !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #00d9ff !important;
        box-shadow: 0 0 25px rgba(0, 217, 255, 0.4) !important;
        background: rgba(255, 255, 255, 0.1) !important;
    }
    
    .stTextInput label,
    .stNumberInput label,
    .stSelectbox label {
        color: #00d9ff !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #00d9ff 0%, #00ff88 100%) !important;
        color: #1a1a2e !important;
        border: none !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        padding: 14px 28px !important;
        transition: all 0.4s ease !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button:hover {
        transform: translateY(-4px) scale(1.02);
        box-shadow: 0 15px 40px rgba(0, 217, 255, 0.5) !important;
    }
    
    [data-testid="stSecondaryButton"] > button {
        background: rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
        border: 2px solid rgba(255, 255, 255, 0.3) !important;
    }
    
    .metric-box {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        border-radius: 20px;
        padding: 25px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.4s ease;
    }
    
    .metric-box:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 40px rgba(0, 217, 255, 0.2);
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d9ff, #00ff88);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .metric-label {
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.9rem;
        margin-top: 8px;
        text-transform: uppercase;
    }
    
    .result-container {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.2) 0%, rgba(0, 255, 136, 0.1) 100%);
        border-radius: 24px;
        padding: 40px;
        text-align: center;
        border: 2px solid rgba(0, 217, 255, 0.3);
        box-shadow: 0 0 60px rgba(0, 217, 255, 0.3);
        animation: resultPulse 2s ease-in-out infinite;
    }
    
    @keyframes resultPulse {
        0%, 100% { box-shadow: 0 0 60px rgba(0, 217, 255, 0.3); }
        50% { box-shadow: 0 0 100px rgba(0, 217, 255, 0.6); }
    }
    
    .result-container.medium {
        background: linear-gradient(135deg, rgba(253, 203, 110, 0.2) 0%, rgba(243, 156, 18, 0.1) 100%);
        border-color: rgba(253, 203, 110, 0.5);
    }
    
    .result-container.high {
        background: linear-gradient(135deg, rgba(231, 76, 60, 0.2) 0%, rgba(192, 57, 43, 0.1) 100%);
        border-color: rgba(231, 76, 60, 0.5);
    }
    
    .co2-display {
        font-size: 4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #ffffff, #00d9ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .level-badge {
        display: inline-block;
        padding: 12px 30px;
        border-radius: 30px;
        background: linear-gradient(135deg, #00d9ff, #00ff88);
        color: #1a1a2e;
        font-weight: 700;
        font-size: 1.2rem;
        margin: 20px 0;
    }
    
    .history-item {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 18px 25px;
        margin: 12px 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-left: 4px solid #00d9ff;
        transition: all 0.3s ease;
    }
    
    .history-item:hover {
        background: rgba(255, 255, 255, 0.1);
        transform: translateX(10px);
    }
    
    .history-date {
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.95rem;
    }
    
    .history-value {
        font-size: 1.4rem;
        font-weight: 700;
        color: #00ff88;
    }
    
    .icon-emoji {
        font-size: 3.5rem;
        display: block;
        text-align: center;
        margin-bottom: 15px;
    }
    
    .custom-alert {
        padding: 15px 25px;
        border-radius: 12px;
        margin: 15px 0;
        font-weight: 600;
    }
    
    /* 🏆 Достижения */
    .achievement-card {
        background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 170, 0, 0.1) 100%);
        border-radius: 15px;
        padding: 15px 20px;
        margin: 10px 0;
        display: flex;
        align-items: center;
        gap: 15px;
        border: 1px solid rgba(255, 215, 0, 0.3);
        animation: achievementSlide 0.5s ease;
    }
    
    @keyframes achievementSlide {
        from { opacity: 0; transform: translateX(-30px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    .achievement-icon {
        font-size: 2.5rem;
    }
    
    .achievement-info h4 {
        margin: 0;
        color: #ffd700;
        font-size: 1.1rem;
    }
    
    .achievement-info p {
        margin: 5px 0 0 0;
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.85rem;
    }
    
    /* 💡 Совет дня */
    .daily-tip {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.2) 0%, rgba(0, 255, 136, 0.1) 100%);
        border-radius: 15px;
        padding: 20px;
        border-left: 4px solid #00d9ff;
        margin: 20px 0;
    }
    
    .daily-tip-title {
        color: #00d9ff;
        font-weight: 700;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .daily-tip-text {
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.1rem;
        line-height: 1.6;
    }
    
    /* 🔥 Серия дней */
    .streak-badge {
        display: inline-block;
        background: linear-gradient(135deg, #ff6b6b, #feca57);
        padding: 8px 16px;
        border-radius: 20px;
        color: white;
        font-weight: 700;
        font-size: 0.9rem;
        animation: streakPulse 2s infinite;
    }
    
    @keyframes streakPulse {
        0%, 100% { box-shadow: 0 0 10px rgba(255, 107, 107, 0.5); }
        50% { box-shadow: 0 0 25px rgba(255, 107, 107, 0.8); }
    }
    
    /* ⭐ Баллы */
    .points-display {
        background: linear-gradient(135deg, #ffd700, #ffaa00);
        padding: 15px 30px;
        border-radius: 20px;
        display: inline-block;
        color: #1a1a2e;
        font-weight: 800;
        font-size: 1.5rem;
        animation: pointsGlow 2s infinite;
    }
    
    @keyframes pointsGlow {
        0%, 100% { box-shadow: 0 0 20px rgba(255, 215, 0, 0.5); }
        50% { box-shadow: 0 0 40px rgba(255, 215, 0, 0.8); }
    }
    
    /* 🏆 Лидерборд */
    .leaderboard-item {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 15px 20px;
        margin: 8px 0;
        display: flex;
        align-items: center;
        gap: 15px;
        transition: all 0.3s ease;
    }
    
    .leaderboard-item:hover {
        background: rgba(255, 255, 255, 0.1);
        transform: translateX(5px);
    }
    
    .leaderboard-item.current-user {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.3), rgba(0, 255, 136, 0.2));
        border: 2px solid #00d9ff;
    }
    
    .rank-badge {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.2rem;
    }
    
    .rank-1 { background: linear-gradient(135deg, #ffd700, #ffaa00); color: #1a1a2e; }
    .rank-2 { background: linear-gradient(135deg, #c0c0c0, #a0a0a0); color: #1a1a2e; }
    .rank-3 { background: linear-gradient(135deg, #cd7f32, #b87333); color: white; }
    .rank-other { background: rgba(255, 255, 255, 0.2); color: white; }
    
    .leaderboard-info {
        flex: 1;
    }
    
    .leaderboard-email {
        color: white;
        font-weight: 600;
        font-size: 1rem;
    }
    
    .leaderboard-stats {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.85rem;
    }
    
    .leaderboard-points {
        color: #ffd700;
        font-weight: 700;
        font-size: 1.2rem;
    }
    
    /* Уровень пользователя */
    .user-level {
        background: linear-gradient(135deg, #667eea, #764ba2);
        padding: 10px 20px;
        border-radius: 15px;
        color: white;
        font-weight: 600;
        display: inline-block;
        margin: 10px 0;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {visibility: hidden;}
    header {visibility: hidden;}
    
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        margin: 25px 0;
    }
    
    @media (max-width: 768px) {
        .glass-card { padding: 1.5rem; }
        h1 { font-size: 2rem !important; }
        .co2-display { font-size: 2.5rem; }
        .earth { font-size: 2rem !important; }
    }
    </style>
    
    <!-- Earth Background -->
    <div class="earth-container">
        <div class="earth earth-1">🌍</div>
        <div class="earth earth-2">🌎</div>
        <div class="earth earth-3">🌏</div>
        <div class="earth earth-4">🌍</div>
        <div class="earth earth-5">🌎</div>
        <div class="earth earth-6">🌏</div>
        <div class="earth earth-7">🌍</div>
        <div class="earth earth-8">🌎</div>
    </div>
""", unsafe_allow_html=True)

# ============== 🎬 ФУНКЦИИ ==============

def show_login():
    """Экран входа"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <div class="glass-card">
                <div style="text-align: center;">
                    <span class="icon-emoji">🌍</span>
                    <h1>EcoTrack Pro</h1>
                    <p style="color: rgba(255,255,255,0.6); font-size: 1.1rem; margin-bottom: 35px;">
                        Рассчитай свой углеродный след и спаси планету 🌱
                    </p>
                </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🔐 Вход в аккаунт")
        
        email = st.text_input("Email", key="login_email", placeholder="name@example.com")
        password = st.text_input("Пароль", type="password", key="login_pass", placeholder="••••••••")
        
        if st.button("🚀 Войти", use_container_width=True, key="btn_login"):
            with st.spinner(""):
                time.sleep(0.5)
                success, result = login_user(email, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.user = result
                    st.balloons()
                    st.rerun()
                else:
                    st.markdown(f'<div class="custom-alert" style="background: rgba(231,76,60,0.3); color: #ff6b6b; border: 1px solid rgba(231,76,60,0.5);">❌ {result}</div>', unsafe_allow_html=True)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        if st.button("📝 Создать аккаунт", use_container_width=True, key="btn_to_register", type="secondary"):
            st.session_state.page = "register"
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)

def show_register():
    """Экран регистрации"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <div class="glass-card">
                <div style="text-align: center;">
                    <span class="icon-emoji">🚀</span>
                    <h1>Регистрация</h1>
                    <p style="color: rgba(255,255,255,0.6); font-size: 1.1rem; margin-bottom: 35px;">
                        Присоединяйся к эко-движению! 💚
                    </p>
                </div>
        """, unsafe_allow_html=True)
        
        email = st.text_input("Email", key="reg_email", placeholder="name@example.com")
        password = st.text_input("Пароль", type="password", key="reg_pass", placeholder="Минимум 6 символов")
        confirm_pass = st.text_input("Подтвердите пароль", type="password", key="reg_confirm", placeholder="Повторите пароль")
        
        if st.button("🎉 Создать аккаунт", use_container_width=True, key="btn_register"):
            with st.spinner(""):
                time.sleep(0.5)
                if password != confirm_pass:
                    st.markdown('<div class="custom-alert" style="background: rgba(231,76,60,0.3); color: #ff6b6b; border: 1px solid rgba(231,76,60,0.5);">❌ Пароли не совпадают!</div>', unsafe_allow_html=True)
                elif len(password) < 6:
                    st.markdown('<div class="custom-alert" style="background: rgba(231,76,60,0.3); color: #ff6b6b; border: 1px solid rgba(231,76,60,0.5);">❌ Пароль должен быть не менее 6 символов</div>', unsafe_allow_html=True)
                elif not email or '@' not in email:
                    st.markdown('<div class="custom-alert" style="background: rgba(231,76,60,0.3); color: #ff6b6b; border: 1px solid rgba(231,76,60,0.5);">❌ Введите корректный email</div>', unsafe_allow_html=True)
                else:
                    success, message = register_user(email, password)
                    if success:
                        st.markdown('<div class="custom-alert" style="background: rgba(0,217,255,0.3); color: #00ff88; border: 1px solid rgba(0,217,255,0.5);">✅ Регистрация успешна!</div>', unsafe_allow_html=True)
                        st.snow()
                        time.sleep(1)
                        st.session_state.page = "login"
                        st.rerun()
                    else:
                        st.markdown(f'<div class="custom-alert" style="background: rgba(231,76,60,0.3); color: #ff6b6b; border: 1px solid rgba(231,76,60,0.5);">❌ {message}</div>', unsafe_allow_html=True)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        if st.button("← Назад ко входу", use_container_width=True, key="btn_back_login", type="secondary"):
            st.session_state.page = "login"
            st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)

def show_leaderboard():
    """Показать список лидеров"""
    st.markdown("### 🏆 Список лидеров")
    
    leaderboard = get_leaderboard(10)
    total_users = get_total_users()
    user_rank = get_user_rank(st.session_state.user['id'])
    user_points = st.session_state.user.get('points', 0)
    
    # Уровень пользователя
    if user_points < 500:
        level = "🌱 Новичок"
    elif user_points < 2000:
        level = "🌿 Эко-друг"
    elif user_points < 5000:
        level = "🌳 Эко-герой"
    elif user_points < 10000:
        level = "🏆 Чемпион"
    else:
        level = "💎 Легенда"
    
    st.markdown(f"""
        <div style="text-align: center; margin: 20px 0;">
            <div class="user-level">{level}</div>
            <div class="points-display">⭐ {user_points:,} баллов</div>
            <p style="color: rgba(255,255,255,0.6); margin-top: 10px;">
                Ваш ранг: #{user_rank} из {total_users}
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    if leaderboard:
        for i, (email, points, calc_count, avg_footprint) in enumerate(leaderboard):
            is_current_user = email == st.session_state.user['email']
            rank = i + 1
            
            if rank == 1:
                rank_class = "rank-1"
                rank_emoji = "🥇"
            elif rank == 2:
                rank_class = "rank-2"
                rank_emoji = "🥈"
            elif rank == 3:
                rank_class = "rank-3"
                rank_emoji = "🥉"
            else:
                rank_class = "rank-other"
                rank_emoji = f"#{rank}"
            
            avg_footprint_str = f"{round(avg_footprint):,}" if avg_footprint else "0"
            
            st.markdown(f"""
                <div class="leaderboard-item {'current-user' if is_current_user else ''}">
                    <div class="rank-badge {rank_class}">{rank_emoji}</div>
                    <div class="leaderboard-info">
                        <div class="leaderboard-email">{'👤 ' if is_current_user else ''}{email.split('@')[0]}</div>
                        <div class="leaderboard-stats">📊 {calc_count} расчетов | 🌍 {avg_footprint_str} кг CO₂</div>
                    </div>
                    <div class="leaderboard-points">⭐ {points:,}</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.info("📊 Пока нет пользователей. Будьте первыми!")

def show_achievements(user_id):
    """Показать достижения"""
    achievements = get_achievements(user_id)
    
    st.markdown("### 🏆 Ваши достижения")
    
    if achievements:
        total_points = sum(a[2] for a in achievements)
        st.markdown(f"""
            <div style="text-align: center; margin-bottom: 20px;">
                <span class="points-display">🎁 +{total_points:,} баллов за достижения</span>
            </div>
        """, unsafe_allow_html=True)
        
        for icon, name, points, date in achievements:
            date_str = datetime.strptime(date, '%Y-%m-%d %H:%M:%S.%f').strftime('%d.%m.%Y')
            st.markdown(f"""
                <div class="achievement-card">
                    <div class="achievement-icon">{icon}</div>
                    <div class="achievement-info">
                        <h4>{name} (+{points} ⭐)</h4>
                        <p>Получено: {date_str}</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; padding: 30px; color: rgba(255,255,255,0.5);">
                <span style="font-size: 3rem;">🔒</span>
                <p>Сделайте расчет чтобы получить первое достижение!</p>
            </div>
        """, unsafe_allow_html=True)

def show_progress_chart(user_id):
    """Показать график прогресса"""
    progress = get_user_progress(user_id)
    
    if progress:
        df = pd.DataFrame(progress, columns=['CO₂ (кг)', 'Дата'])
        df['Дата'] = pd.to_datetime(df['Дата']).dt.strftime('%d.%m')
        
        fig = px.line(df, x='Дата', y='CO₂ (кг)', 
                      title='📈 Ваш прогресс',
                      markers=True,
                      line_shape='spline')
        
        fig.update_traces(line=dict(width=3, color='#00d9ff'),
                         marker=dict(size=8, color='#00ff88'))
        fig.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='rgba(0,0,0,0)',
                         font=dict(color='white'))
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📊 Сделайте несколько расчетов чтобы увидеть прогресс!")

def show_daily_tip():
    """Показать совет дня"""
    tip_text, tip_category = get_daily_tip()
    
    category_icons = {
        "транспорт": "🚗",
        "электричество": "💡",
        "питание": "🍔",
        "общее": "🌍"
    }
    
    icon = category_icons.get(tip_category, "💡")
    
    st.markdown(f"""
        <div class="daily-tip">
            <div class="daily-tip-title">{icon} Совет дня</div>
            <div class="daily-tip-text">{tip_text}</div>
        </div>
    """, unsafe_allow_html=True)

def show_ai_chat():
    """AI Консультант"""
    st.markdown("""
        <div class="glass-card" style="margin-top: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h3 style="margin: 0; color: #00d9ff;">🤖 AI Эко-Консультант</h3>
            </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🔑 Настройка API Key")
    st.markdown("Получите ключ на [platform.openai.com](https://platform.openai.com/api-keys)")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        api_key_input = st.text_input(
            "OpenAI API Key", 
            type="password",
            key="api_key_field",
            placeholder="sk-...",
            label_visibility="collapsed"
        )
    with col2:
        if st.button("💾 Сохранить", key="save_api_key", use_container_width=True):
            if api_key_input and api_key_input.startswith("sk-"):
                st.session_state.ai_consultant = EcoConsultant(api_key=api_key_input)
                st.session_state.api_key_saved = True
                st.success("✅ Ключ сохранён!")
                st.rerun()
            else:
                st.error("❌ Неверный формат!")
    
    if st.session_state.api_key_saved:
        st.success("🟢 AI активен!")
    else:
        st.warning("🟡 Режим базы знаний. Введите API ключ для GPT!")
    
    st.markdown("---")
    
    if len(st.session_state.chat_messages) == 0:
        greeting = st.session_state.ai_consultant.get_greeting()
        st.session_state.chat_messages.append({"role": "bot", "message": greeting})
    
    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            st.markdown(f"""
                <div style="display: flex; justify-content: flex-end; margin: 10px 0;">
                    <div style="background: linear-gradient(135deg, #00d9ff, #00ff88); 
                                color: #1a1a2e; padding: 12px 18px; border-radius: 18px 18px 0 18px; 
                                max-width: 70%; font-weight: 500;">
                        {msg["message"]}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div style="display: flex; justify-content: flex-start; margin: 10px 0;">
                    <div style="background: rgba(255,255,255,0.1); 
                                color: #ffffff; padding: 12px 18px; border-radius: 18px 18px 18px 0; 
                                max-width: 70%; border: 1px solid rgba(0,217,255,0.3);">
                        🤖 {msg["message"]}
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    with st.expander("💡 Быстрые советы", expanded=False):
        tips = st.session_state.ai_consultant.get_quick_tips()
        for tip in tips:
            st.markdown(f"`{tip}`")
    
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Задайте вопрос...", 
            key="chat_input",
            placeholder="Например: Как уменьшить выбросы?",
            label_visibility="collapsed"
        )
    with col2:
        send_button = st.button("📤", key="send_chat", use_container_width=True)
    
    if send_button and user_input:
        st.session_state.chat_messages.append({"role": "user", "message": user_input})
        
        try:
            stats = get_user_stats(st.session_state.user['id'])
            user_stats = {'avg_co2': stats[0] if stats[0] else 0}
        except:
            user_stats = None
        
        with st.spinner("🤖 AI думает..."):
            bot_response = st.session_state.ai_consultant.get_response(user_input, user_stats)
        
        st.session_state.chat_messages.append({"role": "bot", "message": bot_response})
        st.rerun()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🗑️ Очистить", key="clear_chat", use_container_width=True):
            st.session_state.chat_messages = []
            st.session_state.ai_consultant.clear_history()
            st.rerun()
    with col2:
        if st.button("💡 Советы", key="get_tips", use_container_width=True):
            tips = st.session_state.ai_consultant.get_quick_tips()
            st.session_state.chat_messages.append({
                "role": "bot", 
                "message": "📌 Советы:\n\n" + "\n\n".join(tips)
            })
            st.rerun()
    with col3:
        if st.button("❓ FAQ", key="show_faq", use_container_width=True):
            faq = "❓ **Частые вопросы:**\n\n• Что такое углеродный след?\n• Как уменьшить выбросы?\n• Почему это важно?"
            st.session_state.chat_messages.append({"role": "bot", "message": faq})
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

def show_dashboard():
    """Главная панель"""
    user = st.session_state.user
    
    # Обновляем баллы пользователя
    st.session_state.user['points'] = get_user_points(user['id'])
    
    # Верхняя панель
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    with col1:
        st.markdown("<h2 style='text-align: left; margin: 0;'>🌱 Калькулятор</h2>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div style='background: rgba(0,217,255,0.2); padding: 10px 20px; border-radius: 20px; text-align: center;'><span style='color: #00d9ff; font-weight: 600;'>👤 {user['email'].split('@')[0]}</span></div>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div style='text-align: center;'><span class='points-display' style='font-size: 1.2rem; padding: 10px 20px;'>⭐ {user['points']:,}</span></div>", unsafe_allow_html=True)
    with col4:
        if st.button("🚪", key="logout_btn", help="Выйти"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()
    
    # 💡 Совет дня
    show_daily_tip()
    
    # Кнопки навигации
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🏆 Список лидеров", key="btn_leaderboard", use_container_width=True):
            st.session_state.show_leaderboard = not st.session_state.show_leaderboard
            st.rerun()
    with col2:
        if st.button("🤖 AI Консультант", key="btn_chat", use_container_width=True):
            st.session_state.chat_open = not st.session_state.chat_open
            st.rerun()
    
    # Показываем лидерборд
    if st.session_state.show_leaderboard:
        st.markdown("<div class='glass-card' style='margin-top: 20px;'>", unsafe_allow_html=True)
        show_leaderboard()
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Показываем AI чат
    if st.session_state.chat_open:
        show_ai_chat()
    
    # Статистика
    stats = get_user_stats(user['id'])
    if stats[3] > 0:
        st.markdown("<h3 style='text-align: center;'>📊 Ваша статистика</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{stats[3]}</div>
                    <div class="metric-label">📝 Расчетов</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{round(stats[0]):,}</div>
                    <div class="metric-label">📈 Средний</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{round(stats[1]):,}</div>
                    <div class="metric-label">🏆 Лучший</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-value">{round(stats[2]):,}</div>
                    <div class="metric-label">⚠️ Худший</div>
                </div>
            """, unsafe_allow_html=True)
    
    # 🔥 Серия дней
    from database import check_streak
    streak = check_streak(user['id'])
    if streak > 0:
        st.markdown(f"""
            <div style="text-align: center; margin: 20px 0;">
                <span class="streak-badge">🔥 {streak} дней подряд!</span>
            </div>
        """, unsafe_allow_html=True)
    
    # Форма калькулятора
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 📊 Новый расчет")
    
    col1, col2 = st.columns(2)
    
    with col1:
        transport = st.number_input("🚗 Транспорт (км/мес)", min_value=0, value=0, key="input_transport", placeholder="500")
        electricity = st.number_input("💡 Электричество (кВт·ч/мес)", min_value=0, value=0, key="input_electricity", placeholder="150")
    
    with col2:
        food_type = st.selectbox("🍔 Питание", ["Вегетарианец", "Обычное", "Много мяса"], key="input_food")
    
    food_co2_map = {"Вегетарианец": 1000, "Обычное": 2000, "Много мяса": 3500}
    
    if st.button("🔢 Рассчитать", use_container_width=True, key="btn_calculate"):
        with st.spinner(""):
            time.sleep(0.8)
        
        transport_co2 = transport * 0.2 * 12
        electricity_co2 = electricity * 0.5 * 12
        food_co2 = food_co2_map[food_type]
        total_co2 = round(transport_co2 + electricity_co2 + food_co2)
        
        if total_co2 < 3000:
            level = "🌿 Низкий"
            level_class = "low"
            tip = "Отлично! Вы эко-герой! 🦸"
            emoji = "🎉"
        elif total_co2 < 8000:
            level = "⚠️ Средний"
            level_class = "medium"
            tip = "Хорошо, но можно лучше! 💡"
            emoji = "💡"
        else:
            level = "🚨 Высокий"
            level_class = "high"
            tip = "Нужно действовать! ⚡"
            emoji = "⚡"
        
        save_calculation(user['id'], transport_co2, electricity_co2, food_co2, total_co2, level)
        
        # Проверяем новые достижения
        new_achievements = get_achievements(user['id'])[-3:]
        
        # Обновляем баллы
        st.session_state.user['points'] = get_user_points(user['id'])
        
        st.session_state.last_result = {
            'transport_co2': transport_co2,
            'electricity_co2': electricity_co2,
            'food_co2': food_co2,
            'total_co2': total_co2,
            'level_class': level_class,
            'level': level,
            'tip': tip,
            'emoji': emoji
        }
        
        st.session_state.new_achievements = new_achievements
        
        st.balloons()
        st.rerun()
    
    # Показываем новые достижения
    if st.session_state.new_achievements:
        st.markdown("### 🎉 Новые достижения!")
        for icon, name, points in st.session_state.new_achievements:
            st.markdown(f"""
                <div class="achievement-card">
                    <div class="achievement-icon">{icon}</div>
                    <div class="achievement-info">
                        <h4>{name} (+{points} ⭐)</h4>
                        <p>Поздравляем!</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        st.session_state.new_achievements = []
    
    # Показываем результат если есть
    if st.session_state.last_result:
        result = st.session_state.last_result
        
        st.markdown(f"""
            <div class="result-container {result['level_class']}">
                <div style="font-size: 4rem;">{result['emoji']}</div>
                <div style="color: rgba(255,255,255,0.8);">Ваш углеродный след</div>
                <div class="co2-display">{result['total_co2']:,} кг</div>
                <div style="color: rgba(255,255,255,0.6);">CO₂ в год</div>
                <div class="level-badge">{result['level']}</div>
                <p style="color: rgba(255,255,255,0.9);">{result['tip']}</p>
            </div>
        """, unsafe_allow_html=True)
        
        # 📈 График прогресса
        st.markdown("### 📈 Ваш прогресс")
        show_progress_chart(user['id'])
        
        # График структуры
        st.markdown("### 📊 Структура выбросов")
        
        df = pd.DataFrame({
            'Категория': ['🚗 Транспорт', '💡 Электричество', '🍔 Питание'],
            'CO₂ (кг)': [round(result['transport_co2']), round(result['electricity_co2']), result['food_co2']],
        })
        
        fig = px.pie(df, values='CO₂ (кг)', names='Категория',
                     color='Категория',
                     color_discrete_map={'🚗 Транспорт': '#0984e3', 
                                        '💡 Электричество': '#fdcb6e', 
                                        '🍔 Питание': '#d63031'},
                     hole=0.4)
        
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(showlegend=True, height=350, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        
        st.plotly_chart(fig, use_container_width=True)
        
        with st.expander("💡 Как уменьшить след?", expanded=False):
            st.markdown("""
                **🚗 Транспорт:** Велосипед, общественный транспорт, карпулинг
                
                **💡 Электричество:** LED лампочки, выключайте приборы, солнечные панели
                
                **🍔 Питание:** Больше растений, меньше мяса, локальные продукты
            """)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 🏆 Достижения
    st.markdown("<div class='glass-card' style='margin-top: 20px;'>", unsafe_allow_html=True)
    show_achievements(user['id'])
    st.markdown("</div>", unsafe_allow_html=True)
    
    # История
    st.markdown("<div class='glass-card' style='margin-top: 20px;'>", unsafe_allow_html=True)
    st.markdown("### 📜 История расчетов")
    
    history = get_user_history(user['id'])
    if history:
        for i, (co2, level, date, points) in enumerate(history):
            date_str = pd.to_datetime(date).strftime('%d.%m.%Y %H:%M')
            level_emoji = "🌿" if "Низкий" in level else ("⚠️" if "Средний" in level else "🚨")
            
            st.markdown(f"""
                <div class="history-item">
                    <div class="history-date">{level_emoji} {date_str}</div>
                    <div class="history-value">{co2:,.0f} кг | +{points} ⭐</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; padding: 40px; color: rgba(255,255,255,0.5);">
                <span style="font-size: 3rem;">📭</span>
                <p>Пока нет расчетов</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

# ============== 🎯 ОСНОВНАЯ ЛОГИКА ==============

if st.session_state.logged_in:
    show_dashboard()
else:
    if st.session_state.page == "register":
        show_register()
    else:
        show_login()