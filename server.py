import json
import math
import os
import sys
from datetime import datetime
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 5000

# Force directory to the script's location to avoid "File Not Found" errors
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Backend Database Equivalent
live_government_updates = [
    {
        "en": "[Backend LIVE] Applications for PM Kusum solar pump subsidies are currently prioritized for drought-prone regions.",
        "ta": "[பிணைய API] பிஎம் குசும் சூரிய ஒளி பம்ப் மானியங்களுக்கான விண்ணப்பங்கள் வறட்சி பாதித்த பகுதிகளுக்கு முன்னுரிமை அளிக்கப்படுகின்றன."
    },
    {
        "en": "[Backend LIVE] Last date to link Aadhaar for PM-KISAN upcoming installment is approaching. Verify your status online.",
        "ta": "[பிணைய API] பிஎம்-கிசான் வரவிருக்கும் தவணைக்கு ஆதாரை இணைப்பதற்கான கடைசி நாள் நெருங்குகிறது. ஆன்லைனில் சரிபார்க்கவும்."
    },
    {
        "en": "[Backend LIVE] NABARD announces 100% refinance assistance for modern Micro-Irrigation systems.",
        "ta": "[பிணைய API] நவீன நுண்-நீர்ப்பாசன அமைப்புகளுக்கு 100% மறுநிதியளிப்பு உதவியை நபார்டு (NABARD) அறிவித்துள்ளது."
    },
    {
        "en": "[Backend LIVE] New subsidy for organic fertilizers announced under Paramparagat Krishi Vikas Yojana.",
        "ta": "[பிணைய API] பராம்பரகத் கிருஷி விகாஸ் யோஜனா கீழ் இயற்கை உரங்களுக்கு புதிய மானியம் அறிவிக்கப்பட்டுள்ளது."
    }
]

class RequestHandler(SimpleHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == '/api/ask':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
            except:
                data = {}
            query = data.get('query', '')
            lang = data.get('lang', 'en')
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Groq Llama 3 Configuration
            import urllib.request
            api_key = os.environ.get("GROQ_API_KEY")
            
            if not api_key:
                err_msg = ("<b>System Error:</b> Groq API Key missing on backend server." if lang == 'en' 
                      else "<b>கணினி பிழை:</b> ஏபிஐ கீ (API Key) இல்லை.")
                response = {"status": "error", "answer": err_msg}
                self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
                return
                
            try:
                url = "https://api.groq.com/openai/v1/chat/completions"
                lang_str = "English" if lang == 'en' else "Tamil"
                system_prompt = f"You are an expert AI Farmer Assistant for Indian farmers. Answer perfectly in {lang_str}. Format entirely in standard HTML (<b> for bolding, <br> for new lines, <ul><li> for lists). DO NOT use Markdown."
                
                payload = {
                    "model": "llama3-8b-8192",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": query}
                    ],
                    "temperature": 0.6,
                    "max_tokens": 1024
                }
                
                req = urllib.request.Request(
                    url, 
                    data=json.dumps(payload).encode('utf-8'), 
                    headers={
                        'Content-Type': 'application/json', 
                        'Authorization': f"Bearer {api_key}",
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
                    },
                    method='POST'
                )
                
                with urllib.request.urlopen(req) as res:
                    groq_res = json.loads(res.read().decode('utf-8'))
                    answer_text = groq_res['choices'][0]['message']['content']
                    
                response = {"status": "success", "answer": answer_text}
                self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                err_msg = str(e)
                if "401" in err_msg or "403" in err_msg:
                    err_msg = "Invalid Groq API Key or Authorization failed."
                response = {"status": "error", "answer": f"<b>AI Engine Notice:</b> {err_msg}"}
                self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == '/api/schemes/daily':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "status": "success",
                "source": "Python Backend API",
                "data": live_government_updates
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
        elif parsed_path.path == '/api/market/daily':
            query_components = parse_qs(parsed_path.query)
            city = query_components.get('city', ['Local'])[0]
            
            today_str = datetime.now().strftime('%Y-%m-%d')
            seed_str = f"{city}{today_str}"
            
            h = 0
            for char in seed_str:
                h = (ord(char) + ((h << 5) - h)) & 0xFFFFFFFF
            
            def random(offset):
                x = math.sin(h + offset) * 10000
                return abs(x - math.floor(x))
            
            prices = {
                "vegTomato": math.floor(20 + (random(1) * 30)),
                "vegOnion": math.floor(30 + (random(2) * 40)),
                "vegPotato": math.floor(25 + (random(3) * 20)),
                "vegBrinjal": math.floor(40 + (random(6) * 30)),
                "vegCarrot": math.floor(50 + (random(7) * 40)),
                "vegCabbage": math.floor(15 + (random(8) * 20)),
                "vegLadiesFinger": math.floor(35 + (random(9) * 25)),
                "milletPearl": math.floor(40 + (random(4) * 20)),
                "milletFinger": math.floor(35 + (random(5) * 25)),
                "milletFoxtail": math.floor(60 + (random(10) * 30)),
                "milletLittle": math.floor(55 + (random(11) * 30)),
                "milletBarnyard": math.floor(70 + (random(12) * 40)),
                "milletKodo": math.floor(65 + (random(13) * 35))
            }
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "status": "success",
                "city": city,
                "date": today_str,
                "prices": prices
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
        else:
            # Serve frontend files (index.html, styles.css, app.js, etc.)
            super().do_GET()

if __name__ == '__main__':
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"Backend API Server running at http://localhost:{PORT}")
    httpd.serve_forever()
