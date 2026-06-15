from flask import Flask, render_template, request, redirect, url_for
import sqlite3

# 初始化Flask应用
app = Flask(__name__)
DATABASE = "book.db"

# 数据库初始化：创建图书表（仅首次运行生效）
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    # 表结构：id(主键)、书名、作者、库存
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_name TEXT NOT NULL,
        author TEXT NOT NULL,
        stock INTEGER NOT NULL
    )
    ''')
    # 插入初始测试数据
    cursor.execute("SELECT * FROM books")
    if not cursor.fetchall():
        init_data = [
            ("西游记", "吴承恩", 5),
            ("三国演义", "罗贯中", 3),
            ("水浒传", "施耐庵", 4),
            ("红楼梦", "曹雪芹", 2)
        ]
        cursor.executemany("INSERT INTO books (book_name, author, stock) VALUES (?,?,?)", init_data)
    conn.commit()
    conn.close()

# 数据库查询函数
def query_db(sql, args=(), one=False):
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cur = conn.execute(sql, args)
    rv = cur.fetchall()
    conn.close()
    return (rv[0] if rv else None) if one else rv

# 数据库执行增删改函数
def execute_db(sql, args=()):
    conn = sqlite3.connect(DATABASE)
    cur = conn.execute(sql, args)
    conn.commit()
    conn.close()
    return cur.rowcount

# 主页路由：展示所有图书 + 页面
@app.route('/')
def index():
    books = query_db("SELECT * FROM books")
    return render_template('index.html', books=books)

# 1. 新增/入库图书
@app.route('/add', methods=['POST'])
def add_book():
    book_name = request.form.get('book_name')
    author = request.form.get('author')
    stock = request.form.get('stock')
    try:
        stock = int(stock)
    except:
        return "数量必须为数字！<a href='/'>返回首页</a>"
    
    # 判断书籍是否已存在
    exist = query_db("SELECT * FROM books WHERE book_name=?", (book_name,), one=True)
    if exist:
        # 已有书籍，累加库存
        new_stock = exist['stock'] + stock
        execute_db("UPDATE books SET stock=? WHERE book_name=?", (new_stock, book_name))
    else:
        # 新增书籍
        execute_db("INSERT INTO books (book_name, author, stock) VALUES (?,?,?)", (book_name, author, stock))
    return redirect(url_for('index'))

# 2. 借阅图书
@app.route('/borrow/<int:book_id>')
def borrow_book(book_id):
    book = query_db("SELECT * FROM books WHERE id=?", (book_id,), one=True)
    if book and book['stock'] > 0:
        execute_db("UPDATE books SET stock=stock-1 WHERE id=?", (book_id,))
    return redirect(url_for('index'))

# 3. 归还图书
@app.route('/return/<int:book_id>')
def return_book(book_id):
    execute_db("UPDATE books SET stock=stock+1 WHERE id=?", (book_id,))
    return redirect(url_for('index'))

# 4. 搜索图书
@app.route('/search', methods=['POST'])
def search_book():
    keyword = request.form.get('keyword')
    books = query_db("SELECT * FROM books WHERE book_name LIKE ?", (f'%{keyword}%',))
    return render_template('index.html', books=books, keyword=keyword)

# 程序入口
if __name__ == '__main__':
    init_db()  # 初始化数据库
    # host=0.0.0.0 允许局域网内其他电脑访问
    app.run(host='0.0.0.0', port=5000, debug=True)