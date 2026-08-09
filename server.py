import http.server
import socketserver
import urllib.parse
import os
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

PORT = 8000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORDERS_FILE = os.path.join(BASE_DIR, "orders.txt")
LOGINS_FILE = os.path.join(BASE_DIR, "logins.txt")
USERS_FILE = os.path.join(BASE_DIR, "users.txt")

PRICES = {
    "Chocolate Whey Shake": 180,
    "Vanilla Protein Shake": 180, 
    "Strawberry Casein": 200,
    "Berry Blast Smoothie": 160,
    "Boiled Eggs (4)": 80,
    "Grilled Chicken Breast": 250,
    "Grilled Salmon Steak": 450,
    "Turkey & Avocado Wrap": 220,
    "High-Protein Oats": 110,
    "Paneer Tikka Salad": 160,
    "Greek Yogurt Bowl": 140,
    "Banana & PB Smoothie": 120,
    "Sweet Potato Fries": 90,
    "Quinoa Salad": 180,
    "Tuna Salad": 210,
    "Almond Milk Shake": 150
}

def send_order_email(customer_email, customer_name, food_items, qty, total_price):
    """Sends a confirmation email to the user."""
    if not customer_email:
        print("No customer email provided, skipping email.")
        return

    sender_email = "narawadevedant0@gmail.com" 
    sender_password = "jvtkjyjxzwtfsrqi" 
    
    subject = "Order Confirmed - GymFuel Nutrition"
    body = f"""
    Hello {customer_name},

    Thank you for ordering from us! Your fuel is being prepared.

    Order Summary:
    - Items: {food_items}
    - Quantity: {qty}
    - Total Amount: ₹{total_price}

    Your order is successful. Thank you for choosing GymFuel!
    """
    
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = customer_email

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)

class GymFoodOrderHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Directly open login page on root access
        if self.path == '/' or self.path == '/login' or self.path == '/login.html':
            self.path = 'login.html'
        elif self.path == '/register' or self.path == '/register.html':
            self.path = 'register.html'
        elif self.path == '/menu' or self.path == '/index.html':
            self.path = 'index.html'
        elif self.path == '/logout':
            self.send_response(303)
            self.send_header('Location', '/login')
            self.end_headers()
            return
            
        return super().do_GET()

    def send_html_response(self, html_content, status_code=200):
        encoded_content = html_content.encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(encoded_content)))
        self.end_headers()
        self.wfile.write(encoded_content)

    def handle_order_submission(self, parsed_data):
        """Logic to process order, save to file, send email and return success HTML."""
        name = parsed_data.get('fullname', [''])[0]
        email = parsed_data.get('email', [''])[0]
        phone = parsed_data.get('phone', [''])[0]
        food_items_list = parsed_data.get('food_items', [])
        food_items_str = ", ".join(food_items_list)
        qty_str = parsed_data.get('quantity', ['1'])[0]
        qty = int(qty_str) if qty_str.isdigit() else 1
        address = parsed_data.get('address', [''])[0].replace('\n', ' ')
        
        # Determine specific payment method for records
        method = parsed_data.get('payment_method', ['COD'])[0]
        pay_type = parsed_data.get('pay_type', [''])[0]
        if method == 'Online':
            if pay_type == 'QR':
                method = "Online (QR Scanner)"
            elif pay_type == 'Card':
                card = parsed_data.get('card_no', ['****'])[0]
                method = f"Online (Card: *{card[-4:] if len(card)>=4 else card})"
            elif pay_type == 'UPI':
                method = f"Online (UPI: {parsed_data.get('upi_id', [''])[0]})"

        # Calculate Total
        total_price = sum(PRICES.get(item, 0) for item in food_items_list) * qty
        
        # Generate Order List HTML
        items_html = "".join([f"<li>{item}</li>" for item in food_items_list])

        # Save to orders.txt
        with open(ORDERS_FILE, "a", encoding='utf-8') as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Name: {name} | Food: {food_items_str} | Qty: {qty} | Total: ₹{total_price} | Payment: {method} | Address: {address}\n")

        # Attempt to send email
        try:
            send_order_email(email, name, food_items_str, qty, total_price)
        except Exception as email_err:
            print(f"Email Error: {email_err}")

        success_html = f"""
        <html>
        <head><title>Success</title><style>
            body {{ font-family: 'Poppins', sans-serif; background: #ffffff; color: #1a1a1a; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; margin: 0; }}
            .card {{ background: #f8f9fa; border: 2px solid #27ae60; padding: 40px; border-radius: 20px; text-align: center; box-shadow: 0 15px 35px rgba(0,0,0,0.1); max-width: 500px; width: 90%; }}
            h1 {{ color: #27ae60; margin-bottom: 10px; }}
            .details {{ text-align: left; background: white; padding: 20px; border-radius: 10px; margin: 20px 0; border: 1px solid #eee; }}
            ul {{ padding-left: 20px; color: #555; }}
            .total {{ font-size: 1.5rem; font-weight: bold; color: #1a1a1a; border-top: 2px dashed #ddd; padding-top: 15px; }}
            a {{ background: #111; color: white; text-decoration: none; font-weight: bold; padding: 12px 25px; border-radius: 5px; margin-top: 20px; display: inline-block; transition: 0.3s; }}
            a:hover {{ background: #27ae60; }}
        </style></head>
        <body>
            <div class="card">
                <h1>Order is Successful!</h1>
                <p>Thank you for ordering from us, <b>{name}</b>. Your fuel is on the way!</p>
                <div class="details">
                    <b>Items Ordered:</b>
                    <ul>{items_html}</ul>
                    <p><b>Quantity:</b> {qty}</p>
                    <p><b>Payment:</b> {method}</p>
                    <div class="total">Total: ₹{total_price}</div>
                </div>
                <a href="/">Back to Home</a>
            </div>
        </body>
        </html>
        """
        self.send_html_response(success_html)

    def do_POST(self):
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            parsed_data = urllib.parse.parse_qs(post_data)
            payment_method = parsed_data.get('payment_method', [''])[0]

            if self.path == '/details':
                food_items = parsed_data.get('food_items', [])
                hidden_inputs = "".join([f'<input type="hidden" name="food_items" value="{item}">' for item in food_items])
                item_total = sum(PRICES.get(item, 0) for item in food_items)

                with open(os.path.join(BASE_DIR, "details.html"), "r", encoding='utf-8') as f:
                    html = f.read()
                
                html = html.replace("{{HIDDEN_FOOD_ITEMS}}", hidden_inputs)
                html = html.replace("{{ESTIMATED_TOTAL}}", f"₹{item_total}")
                self.send_html_response(html)

            elif self.path == '/payment':
                if payment_method == 'COD':
                    self.handle_order_submission(parsed_data)
                    return

                food_items = parsed_data.get('food_items', [])
                qty_str = parsed_data.get('quantity', ['1'])[0]
                qty = int(qty_str) if qty_str.isdigit() else 1
                
                total_price = 0
                summary_list = "<ul>"
                for item in food_items:
                    price = PRICES.get(item, 0)
                    item_total = price * qty
                    total_price += item_total
                    summary_list += f"<li>{item} (₹{price} x {qty}) = ₹{item_total}</li>"
                
                summary_list += f"</ul><div class='total-line'><strong>Final Total: ₹{total_price}</strong></div><hr>"
                
                # Inject Simplified Online Payment Options
                payment_options_html = """
                <div class="payment-selection">
                    <h3>Complete Your Online Payment:</h3>
                    <label><input type="radio" name="pay_type" value="QR" required onclick="document.getElementById('p_opts').innerHTML='<p>Scan to pay:</p><img src=\\'https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=GymFuelPayment\\' style=\\'margin-top:10px; border:4px solid #fff; box-shadow:0 0 10px rgba(0,0,0,0.1);\\'>'"> QR Scanner</label><br>
                    <label><input type="radio" name="pay_type" value="Card" required onclick="document.getElementById('p_opts').innerHTML='<input type=\\'text\\' name=\\'card_no\\' placeholder=\\'16-digit Card Number\\' pattern=\\'\\\\d{16}\\' title=\\'16 digits required\\' style=\\'width:100%;padding:10px;margin-top:10px;border:1px solid #ccc;border-radius:4px;\\' required>'"> Credit/Debit Card</label><br>
                    <label><input type="radio" name="pay_type" value="UPI" required onclick="document.getElementById('p_opts').innerHTML='<input type=\\'text\\' name=\\'upi_id\\' placeholder=\\'UPI ID (name@upi)\\' style=\\'width:100%;padding:10px;margin-top:10px;border:1px solid #ccc;border-radius:4px;\\' required>'"> UPI ID</label>
                    <div id="p_opts" style="margin-top:15px; background:#f9f9f9; padding:15px; border-radius:8px; min-height:60px; color:#666; border:1px dashed #ddd; font-style:italic;">Choose a method above to continue...</div>
                </div>
                <style>
                    .payment-selection label { display: block; margin: 10px 0; cursor: pointer; font-weight: bold; }
                    .payment-selection h3 { color: #27ae60; margin-top: 0; }
                </style>
                """
                summary_list += payment_options_html
                
                hidden_inputs = ""
                for key, values in parsed_data.items():
                    for val in values:
                        hidden_inputs += f'<input type="hidden" name="{key}" value="{val}">'
                
                with open(os.path.join(BASE_DIR, "payment.html"), "r", encoding='utf-8') as f:
                    html = f.read()
                html = html.replace("{{HIDDEN_ALL_DATA}}", hidden_inputs)
                html = html.replace("{{ORDER_SUMMARY_HTML}}", summary_list)
                self.send_html_response(html)

            elif self.path == '/register_submit':
                username = parsed_data.get('username', [''])[0]
                password = parsed_data.get('password', [''])[0]
                
                with open(USERS_FILE, "a", encoding='utf-8') as f:
                    f.write(f"{username}:{password}\n")
                
                self.send_response(303)
                self.send_header('Location', '/login')
                self.end_headers()

            elif self.path == '/login_submit':
                username = parsed_data.get('username', ['Guest'])[0]
                password = parsed_data.get('password', [''])[0]
                
                authenticated = False
                if os.path.exists(USERS_FILE):
                    with open(USERS_FILE, "r", encoding='utf-8') as f:
                        for line in f:
                            line = line.strip()
                            if not line or ':' not in line:
                                continue
                            u, p = line.split(':', 1)
                            if u == username and p == password:
                                authenticated = True
                                break
                
                if authenticated:
                    with open(LOGINS_FILE, "a", encoding='utf-8') as f:
                        f.write(f"User: {username} | Logged In: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    self.send_response(303)
                    self.send_header('Location', '/menu')
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write(b"<html><body><h1>Invalid Login</h1><a href='/login'>Try Again</a></body></html>")

            elif self.path == '/submit_order':
                self.handle_order_submission(parsed_data)

        except Exception as e:
            self.send_html_response(f"<html><body><h1>Error Processing Order</h1><p>{str(e)}</p><a href='/menu'>Back to Menu</a></body></html>", status_code=500)
            print(f"Server Error: {e}")

if __name__ == "__main__":
    # Ensure orders.txt exists
    if not os.path.exists(ORDERS_FILE):
        open(ORDERS_FILE, "w").close()
    if not os.path.exists(LOGINS_FILE):
        open(LOGINS_FILE, "w").close()
    if not os.path.exists(USERS_FILE):
        open(USERS_FILE, "w").close()
    
    # Change the current working directory to the script's directory
    os.chdir(BASE_DIR)

    with socketserver.TCPServer(("", PORT), GymFoodOrderHandler) as httpd:
        print(f"Server started at http://localhost:{PORT}")
        httpd.serve_forever()
