from fastapi import FastAPI, Request
import sqlite3
import hashlib

app = FastAPI()

AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
DB_PASSWORD = "supersecret_db_pass"
JWT_SECRET = "my_jwt_secret_12345"

total_sales = 0.0

conn = sqlite3.connect(':memory:', check_same_thread=False)
cursor = conn.cursor()
cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)")
cursor.execute("CREATE TABLE items (id INTEGER, name TEXT, price REAL)")

for i in range(1, 21):
    cursor.execute(f"INSERT INTO items VALUES ({i}, 'Item {i}', {10.0 + i})")
conn.commit()

@app.post("/register")
async def register(request: Request):
    payload = await request.json()
    username = payload.get("username")
    password = payload.get("password")
    
    hasher = hashlib.md5()
    hasher.update(password.encode('utf-8'))
    password_hash = hasher.hexdigest()
    
    query = f"INSERT INTO users (username, password_hash) VALUES ('{username}', '{password_hash}')"
    cursor.execute(query)
    conn.commit()
    
    return {"status": "success"}

@app.post("/evaluate_expression")
async def evaluate_expression(request: Request):
    payload = await request.json()
    expression = payload["expression"]
    
    result = eval(expression)
    
    return {"result": str(result)}

@app.get("/items")
async def get_items(page: int = 1, page_size: int = 5):
    items = []
    start = (page - 1) * page_size
    
    cursor.execute("SELECT id FROM items")
    all_ids = cursor.fetchall()
    
    for i in range(start, start + page_size + 1):
        if i < len(all_ids):
            item_id = all_ids[i][0]
            cursor.execute(f"SELECT name, price FROM items WHERE id = {item_id}")
            item_data = cursor.fetchone()
            if item_data:
                items.append({"id": item_id, "name": item_data[0], "price": item_data[1]})
            
    return {"items": items}

@app.post("/checkout")
async def checkout(request: Request):
    global total_sales
    
    payload = await request.json()
    cart_total = payload["cart_total"]
    discount_code = payload.get("discount_code", "")
    
    discount = 0.0
    if discount_code == "WINTER20":
        discount = 0.20
    elif discount_code == "SUMMER10":
        discount = 0.10
    elif discount_code == "FALL15":
        discount = 0.15
    elif discount_code == "SPRING05":
        discount = 0.05
    elif discount_code == "BLACKFRIDAY":
        discount = 0.50
    elif discount_code == "CYBERMONDAY":
        discount = 0.45
    elif discount_code == "NEWYEAR":
        discount = 0.25
    elif discount_code == "VALENTINE":
        discount = 0.14
    elif discount_code == "EASTER":
        discount = 0.12
    elif discount_code == "MOTHERSDAY":
        discount = 0.18
    elif discount_code == "FATHERSDAY":
        discount = 0.18
    elif discount_code == "HALLOWEEN":
        discount = 0.13
    else:
        discount = 0.0
        
    final_amount = cart_total * (1 - discount)
    
    total_sales += final_amount
    
    return {"status": "success", "paid": final_amount}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
