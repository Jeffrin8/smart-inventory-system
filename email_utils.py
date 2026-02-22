import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# For a college demo, we print the alert to console instead of actually sending, 
# or we use a testing SMTP server or environment variables.
# Here we provide the real code structure but default to simulation mode.

SIMULATION_MODE = True
SENDER_EMAIL = "your_email@example.com"
SENDER_PASSWORD = "your_email_password" # Use App Password for Gmail
ADMIN_EMAIL = "admin@example.com"

def send_low_stock_alert(product_name, current_quantity, min_stock):
    subject = f"🚨 ALERT: Low Stock for {product_name}"
    body = f"""
    Hello Admin,
    
    This is an automated alert from your Smart Inventory Monitoring System.
    
    Product: {product_name}
    Current Quantity: {current_quantity}
    Minimum Threshold: {min_stock}
    
    Please restock this item soon!
    
    Regards,
    Smart Inventory System
    """
    
    if SIMULATION_MODE:
        print("\n" + "="*50)
        print("EMAIL SIMULATION TRIGGERED")
        print(f"To: {ADMIN_EMAIL}")
        print(f"Subject: {subject}")
        print(body)
        print("="*50 + "\n")
        return True
        
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ADMIN_EMAIL
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, ADMIN_EMAIL, text)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
