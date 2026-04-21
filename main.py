import requests
import threading
import telebot
import time

# --- (1) بياناتك المجهزة ---
API_TOKEN = '8598437459:AAHVE1O0uawvRgXHjTM1hlKScTyXKPeXd4g'
CHAT_ID = '8630670743'
bot = telebot.TeleBot(API_TOKEN)

# --- (2) قائمة حسابات ويبك (أضف التوكنات هنا) ---
# يمكنك إضافة أي عدد من الحسابات بنفس الطريقة
ACCOUNTS = [
    {
        "name": "الحساب الأول", 
        "token": "ضع_التوكن_الأول_هنا", 
        "count": 2 # عدد التذاكر المطلوبة لهذا الحساب
    },
    {
        "name": "الحساب الثاني", 
        "token": "ضع_التوكن_الثاني_هنا", 
        "count": 1
    },
]

def reserve_ticket(account, event_id):
    # رابط الـ API المباشر لويبك
    url = f"https://webook.com/api/v1/events/{event_id}/reserve"
    
    headers = {
        "Authorization": f"Bearer {account['token']}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    payload = {
        "quantity": account['count'],
        "section_id": None  # يترك ليمسك أول مربع متاح تلقائياً للسرعة
    }

    print(f"[*] محاولة صيد التذاكر من حساب: {account['name']}...")

    while True:
        try:
            # إرسال طلب الحجز
            response = requests.post(url, json=payload, headers=headers)
            
            if response.status_code in [200, 201]:
                res_data = response.json()
                
                # الرسالة التي ستصلك على تليجرام
                msg = (f"✅ تم الحجز بنجاح يا شـايـب!\n\n"
                       f"👤 الحساب: {account['name']}\n"
                       f"📍 المربع: {res_data.get('section_name', 'متاح الآن')}\n"
                       f"🎫 عدد التذاكر: {account['count']}\n\n"
                       f"💳 ادخل على حسابك وادفع الآن بسرعة!")
                
                bot.send_message(CHAT_ID, msg)
                print(f"[+] مبروك! نجح الحجز لحساب {account['name']}")
                break # توقف بعد النجاح
                
            elif response.status_code == 429: # حالة ضغط كبير (زحمة)
                time.sleep(0.3) # انتظر جزء من الثانية وحاول مرة أخرى
            else:
                # الحجز لم يفتح بعد أو التذاكر لم تتوفر
                print(f"[-] حساب {account['name']} في حالة انتظار... (الموقع لم يفتح)")
                time.sleep(0.5) 

        except Exception as e:
            print(f"[!] خطأ في حساب {account['name']}: {e}")
            time.sleep(2)

def start():
    print("================================")
    print("🚀 بوت قنص ويبك يعمل الآن...")
    print("================================")
    
    # اطلب رقم الفعالية عند تشغيل البوت في الاستضافة
    event_id = input("أدخل رقم الفعالية (Event ID): ")
    
    threads = []
    for acc in ACCOUNTS:
        # تشغيل جميع الحسابات في نفس اللحظة (Multithreading)
        t = threading.Thread(target=reserve_ticket, args=(acc, event_id))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

if __name__ == "__main__":
    start()
