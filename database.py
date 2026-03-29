import sqlite3
from passlib.hash import pbkdf2_sha256
from datetime import datetime

DB_NAME = "eco_tracker.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            points INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Добавляем колонку points если её нет
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN points INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    
    # Таблица расчетов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transport_co2 REAL,
            electricity_co2 REAL,
            food_co2 REAL,
            total_co2 REAL,
            level TEXT,
            points_earned INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Добавляем колонку points_earned если её нет
    try:
        cursor.execute("ALTER TABLE calculations ADD COLUMN points_earned INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    
    # Таблица достижений
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            achievement_name TEXT NOT NULL,
            achievement_icon TEXT,
            points_reward INTEGER DEFAULT 0,
            unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # ⚠️ Добавляем колонку points_reward если её нет
    try:
        cursor.execute("ALTER TABLE achievements ADD COLUMN points_reward INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    
    # Таблица советов дня
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_tips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tip_text TEXT NOT NULL,
            tip_category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Добавляем советы если пусто
    cursor.execute("SELECT COUNT(*) FROM daily_tips")
    if cursor.fetchone()[0] == 0:
        tips = [
            ("🚲 Используйте велосипед для коротких поездок", "транспорт"),
            ("💡 Замените лампочки на LED — экономия 80% энергии", "электричество"),
            ("🥗 Один день без мяса в неделю снижает след на 10%", "питание"),
            ("♻️ Перерабатывайте отходы — это экономит ресурсы", "общее"),
            ("🌳 Посадите дерево — поглощает 22 кг CO₂ в год", "общее"),
            ("🔌 Выключайте приборы из розетки когда не используете", "электричество"),
            ("🚌 Общественный транспорт вместо авто — меньше выбросов", "транспорт"),
            ("🛒 Покупайте локальные продукты — меньше транспортировки", "питание"),
            ("💧 Экономьте воду — её обработка требует энергии", "общее"),
            ("🌞 Используйте естественное освещение днём", "электричество"),
        ]
        for tip, category in tips:
            cursor.execute("INSERT INTO daily_tips (tip_text, tip_category) VALUES (?, ?)", (tip, category))
    
    conn.commit()
    conn.close()

def register_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        hashed_pw = pbkdf2_sha256.hash(password)
        cursor.execute("INSERT INTO users (email, password, points) VALUES (?, ?, 0)", (email, hashed_pw))
        conn.commit()
        return True, "Регистрация успешна!"
    except sqlite3.IntegrityError:
        return False, "Email уже зарегистрирован"
    finally:
        conn.close()

def login_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, email, password, points FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    
    if user and pbkdf2_sha256.verify(password, user[2]):
        return True, {"id": user[0], "email": user[1], "points": user[3]}
    return False, "Неверный email или пароль"

def calculate_points(total_co2, level):
    base_points = 10
    if "Низкий" in level:
        level_bonus = 50
    elif "Средний" in level:
        level_bonus = 20
    else:
        level_bonus = 5
    return base_points + level_bonus

def add_points(user_id, points):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET points = points + ? WHERE id = ?", (points, user_id))
    conn.commit()
    conn.close()

def get_user_points(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT points FROM users WHERE id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def save_calculation(user_id, transport, electricity, food, total, level):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    points_earned = calculate_points(total, level)
    
    cursor.execute('''
        INSERT INTO calculations (user_id, transport_co2, electricity_co2, food_co2, total_co2, level, points_earned)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, transport, electricity, food, total, level, points_earned))
    
    cursor.execute("UPDATE users SET points = points + ? WHERE id = ?", (points_earned, user_id))
    
    conn.commit()
    conn.close()
    
    check_achievements(user_id, total, points_earned)

def get_user_history(user_id, limit=10):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT total_co2, level, created_at, points_earned
        FROM calculations 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT ?
    ''', (user_id, limit))
    
    history = cursor.fetchall()
    conn.close()
    return history

def get_user_stats(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT AVG(total_co2), MIN(total_co2), MAX(total_co2), COUNT(*)
        FROM calculations 
        WHERE user_id = ?
    ''', (user_id,))
    
    stats = cursor.fetchone()
    conn.close()
    return stats

def get_user_progress(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT total_co2, created_at 
        FROM calculations 
        WHERE user_id = ? 
        ORDER BY created_at ASC
    ''', (user_id,))
    
    progress = cursor.fetchall()
    conn.close()
    return progress

def check_achievements(user_id, total_co2, points_earned):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    achievements = [
        ("🌱 Новичок", "Первый расчет", 50, lambda: get_calc_count(user_id) >= 1),
        ("🌿 Эко-друг", "5 расчетов", 100, lambda: get_calc_count(user_id) >= 5),
        ("🌳 Эко-герой", "След ниже 3000 кг", 200, lambda: total_co2 < 3000),
        ("🏆 Чемпион", "10 расчетов", 300, lambda: get_calc_count(user_id) >= 10),
        ("💚 Мастер", "Средний след ниже 4000 кг", 500, lambda: get_avg_footprint(user_id) < 4000),
        ("🔥 Неделя экологии", "7 дней подряд", 1000, lambda: check_streak(user_id) >= 7),
        ("⭐ Месяц экологии", "30 дней активности", 5000, lambda: check_streak(user_id) >= 30),
        ("💎 Легенда", "10000+ баллов", 2000, lambda: get_user_points(user_id) >= 10000),
    ]
    
    new_achievements = []
    
    for icon, name, points, condition in achievements:
        cursor.execute("SELECT id FROM achievements WHERE user_id = ? AND achievement_name = ?", (user_id, name))
        if not cursor.fetchone() and condition():
            cursor.execute('''
                INSERT INTO achievements (user_id, achievement_name, achievement_icon, points_reward)
                VALUES (?, ?, ?, ?)
            ''', (user_id, name, icon, points))
            add_points(user_id, points)
            new_achievements.append((icon, name, points))
    
    conn.commit()
    conn.close()
    
    return new_achievements

def get_achievements(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT achievement_icon, achievement_name, points_reward, unlocked_at 
        FROM achievements 
        WHERE user_id = ?
        ORDER BY unlocked_at DESC
    ''', (user_id,))
    
    achievements = cursor.fetchall()
    conn.close()
    return achievements

def get_calc_count(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM calculations WHERE user_id = ?", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_avg_footprint(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(total_co2) FROM calculations WHERE user_id = ?", (user_id,))
    avg = cursor.fetchone()[0]
    conn.close()
    return avg or 99999

def check_streak(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT DATE(created_at) 
        FROM calculations 
        WHERE user_id = ? 
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) DESC
    ''', (user_id,))
    
    dates = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    if not dates:
        return 0
    
    streak = 1
    for i in range(1, len(dates)):
        prev = datetime.strptime(dates[i-1], '%Y-%m-%d')
        curr = datetime.strptime(dates[i], '%Y-%m-%d')
        if (prev - curr).days == 1:
            streak += 1
        else:
            break
    
    return streak

def get_daily_tip():
    import random
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT tip_text, tip_category FROM daily_tips")
    tips = cursor.fetchall()
    conn.close()
    
    if tips:
        return random.choice(tips)
    return ("🌍 Берегите планету — она у нас одна!", "общее")

def get_leaderboard(limit=10):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT email, points, 
               (SELECT COUNT(*) FROM calculations WHERE user_id = users.id) as calc_count,
               (SELECT AVG(total_co2) FROM calculations WHERE user_id = users.id) as avg_footprint
        FROM users 
        ORDER BY points DESC 
        LIMIT ?
    ''', (limit,))
    
    leaderboard = cursor.fetchall()
    conn.close()
    return leaderboard

def get_user_rank(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) + 1 as rank
        FROM users 
        WHERE points > (SELECT points FROM users WHERE id = ?)
    ''', (user_id,))
    
    rank = cursor.fetchone()[0]
    conn.close()
    return rank

def get_total_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count