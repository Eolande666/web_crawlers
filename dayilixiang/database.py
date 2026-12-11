import sqlite3,os
DATABASE = 'users.db'
def connect(DATABASE):
    if not os.path.exists(DATABASE):
        db = sqlite3.connect(DATABASE)
        cur = db.cursor()
        cur.execute('''
        CREATE TABLE IF NOT EXISTS users_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        ''')
        db.commit()
        cur.close()
        db.close()
        
def seek(username):
    db = sqlite3.connect(DATABASE)
    cur = db.cursor()
    cur.execute("SELECT * FROM users_info WHERE username=?", (username,))
    data = cur.fetchall()
    cur.close()
    db.close()
    return data

def add(data):
    db = sqlite3.connect(DATABASE)
    cur = db.cursor()
    insert_users_sql = "insert into users_info(username,password)values(?,?)"
    try:
        cur.execute(insert_users_sql,(data[0],data[1]))
        db.commit() 
        print("数据插入成功")
    except Exception as error:
        print(error)
        db.rollback()
        print("数据插入失败")
    finally:
        cur.close()
        db.close()

def change(data):
    db = sqlite3.connect(DATABASE)
    cur = db.cursor()
    cur.execute("UPDATE users_info SET password = ? WHERE username = ?",(data[1],data[0]))  
    db.commit()
    cur.close()
    # 关闭链接
    db.close()

def delete(username):
    db = sqlite3.connect(DATABASE)
    cur = db.cursor()
    cur.execute("DELETE FROM users_info WHERE username= ?",(username,))  
    db.commit()
    cur.close()
    # 关闭链接
    db.close()



