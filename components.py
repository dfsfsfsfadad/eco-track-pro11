import streamlit as st

def animated_card(content, card_id=""):
    """Создать анимированную карточку с появлением"""
    st.markdown(f"""
        <div class="animated-card {card_id}">
            {content}
        </div>
    """, unsafe_allow_html=True)

def pulsing_button(label, key, color="#00b894"):
    """Создать пульсирующую кнопку"""
    st.markdown(f"""
        <style>
        .pulse-btn-{key} {{
            background: linear-gradient(135deg, {color} 0%, {color}dd 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 14px 28px;
            font-weight: bold;
            font-size: 16px;
            cursor: pointer;
            animation: pulse 2s infinite;
            transition: all 0.3s ease;
        }}
        .pulse-btn-{key}:hover {{
            transform: scale(1.05);
            box-shadow: 0 8px 25px {color}66;
        }}
        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 {color}88; }}
            70% {{ box-shadow: 0 0 0 15px {color}00; }}
            100% {{ box-shadow: 0 0 0 0 {color}00; }}
        }}
        </style>
    """, unsafe_allow_html=True)

def loading_spinner():
    """Показать анимированный спиннер"""
    st.markdown("""
        <style>
        .loader {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #00b894;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        </style>
        <div class="loader"></div>
    """, unsafe_allow_html=True)

def confetti_effect():
    """Эффект конфетти при успехе"""
    st.markdown("""
        <style>
        @keyframes confetti {
            0% { transform: translateY(-100vh) rotate(0deg); opacity: 1; }
            100% { transform: translateY(100vh) rotate(720deg); opacity: 0; }
        }
        .confetti {
            position: fixed;
            width: 10px;
            height: 10px;
            background: #f00;
            animation: confetti 3s linear forwards;
        }
        </style>
    """, unsafe_allow_html=True)