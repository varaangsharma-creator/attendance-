import mysql.connector

class Config:
    SECRET_KEY = 'your-secret-key-here-12345'
    SESSION_PERMANENT = False
    SESSION_TYPE = 'filesystem'
    
    # Database configuration
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': 'Varaang@10',
        'database': 'college_attendance'
    }
    
    # QR settings
    QR_VALIDITY_MINUTES = 15

def get_db():
    return mysql.connector.connect(**Config.DB_CONFIG)