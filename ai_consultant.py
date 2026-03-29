from openai import OpenAI
import random

class EcoConsultant:
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.client = None
        self.conversation_history = []
        
        if self.api_key and self.api_key.startswith("sk-AIzaSyAU-KhIKDDaDIxNsZ_QroST1MrYF0oy4zM"):
            try:
                self.client = OpenAI(api_key=self.api_key)
            except:
                self.client = None
        
        self.system_prompt = """
Ты — дружелюбный AI Эко-Консультант EcoBot 🌱.
Отвечай кратко (2-4 предложения), используй эмодзи, говори на русском.
"""
    
    def get_response(self, message, user_stats=None):
        if not self.client:
            return self._get_fallback_response(message)
        
        try:
            context = ""
            if user_stats:
                avg_co2 = user_stats.get('avg_co2', 0)
                if avg_co2 > 8000:
                    context = f"Пользователь имеет высокий след ({avg_co2:,.0f} кг CO₂/год)."
                elif avg_co2 > 5000:
                    context = f"Пользователь имеет средний след ({avg_co2:,.0f} кг CO₂/год)."
                else:
                    context = f"Пользователь имеет низкий след ({avg_co2:,.0f} кг CO₂/год)."
            
            messages = [{"role": "system", "content": self.system_prompt}]
            
            for msg in self.conversation_history[-5:]:
                messages.append(msg)
            
            if context:
                messages.append({"role": "system", "content": context})
            
            messages.append({"role": "user", "content": message})
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=300,
                temperature=0.7
            )
            
            bot_message = response.choices[0].message.content
            
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": bot_message})
            
            return bot_message
            
        except Exception as e:
            return f"⚠️ Ошибка: {str(e)}"
    
    def _get_fallback_response(self, message):
        message_lower = message.lower()
        
        fallbacks = {
            "транспорт": "🚗 Используйте общественный транспорт или велосипед!",
            "электричеств": "💡 Замените лампочки на LED и выключайте приборы!",
            "питани": "🥗 Добавьте больше растительной пищи!",
            "привет": "👋 Привет! Я ваш Эко-Консультант! 🌍",
            "как": "📊 Начните с малого: меньше авто, больше растений!",
            "почему": "🌍 CO₂ вызывает глобальное потепление!",
        }
        
        for key, response in fallbacks.items():
            if key in message_lower:
                return response
        
        return "🤔 Для экологии важно: меньше выбросов, больше переработки! 🌱"
    
    def get_greeting(self):
        if self.client:
            return "👋 Привет! Я ваш **AI Эко-Консультант на базе GPT**! 🤖 Задавайте вопросы! 🌍💚"
        else:
            return "👋 Привет! ⚠️ **Введите API ключ** для умных ответов от GPT! Или задавайте вопросы — отвечу из базы! 🌱"
    
    def get_quick_tips(self):
        tips = [
            "🚲 Велосипед вместо авто на 5 км = -2 кг CO₂",
            "💡 LED лампочки = -80% энергии",
            "🥗 День без мяса = -10% следа",
            "♻️ Переработка 1 кг алюминия = -8 кг CO₂",
            "🌳 Дерево поглощает 22 кг CO₂ в год"
        ]
        return random.sample(tips, 3)
    
    def clear_history(self):
        self.conversation_history = []
        self.system_prompt = ""
        self.user_stats = {}
        self.client = None
        self.api_key = None
        self.user_id = None
        self.user_email = None
        self.user_password = None
        self.user_name = None
        self.user_age = None
        self.user_gender = None
        self.user_location = None