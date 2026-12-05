import os, sqlite3, requests, base64
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("AGRIHUB_SECRET", "change-this-secret")
ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, "agrihub.db")
UPLOADS = os.path.join(ROOT, "static", "uploads")
os.makedirs(UPLOADS, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

WORDS = {
"en": {
"app":"AgriHub","choose":"Choose your language","register":"Farmer Registration","login":"Farmer Login",
"name":"Farmer name","phone":"Phone number","village":"Village / town","password":"Password (minimum 6 characters)",
"create":"Create account","already":"Already registered?","new":"New farmer?","login_link":"Login","register_link":"Register here",
"welcome":"Welcome","sub":"Your smart agriculture assistant","crop":"Crop Information","weather":"Weather",
"assistant":"AI Farming Assistant","disease":"Plant Disease Image Upload","fertilizer":"Fertilizer Guidance",
"market":"Market Prices","schemes":"Government Schemes","profile":"Farmer Profile","voice":"Voice Assistant",
"logout":"Logout","home":"Home","ask":"Ask your farming question","speak":"Speak","askbtn":"Ask AgriHub",
"city":"Enter your city or town","getweather":"Get current weather","search":"Search crop","season":"Season",
"soil":"Soil","tips":"Growing tips","selectcrop":"Choose crop","show":"Show guidance","upload":"Choose a plant image",
"uploadbtn":"Upload image","saved":"Image uploaded and saved.","diagnosis":"This version stores the image but does not diagnose disease. A trained AI model is needed.",
"marketnote":"Live market prices are not connected. Check current prices at your local APMC or Agmarknet.",
"schemenote":"Scheme rules and eligibility can change. Verify details on the official portal.",
"soilnote":"Use a soil test and local agriculture advice before applying fertilizer.",
"answer":"AgriHub answer","read":"Read answer","listen":"🔊 Listen to instructions","language":"Preferred language",
"save":"Save changes","profiletitle":"Update your details","phonefixed":"Phone number cannot be changed here",
"invalid":"Phone number or password is incorrect.","registered":"Registration successful. Please log in.",
"exists":"This phone number is already registered.","badfields":"Enter your name, phone number and a password of at least 6 characters.",
"weathererror":"Could not get weather. Check the place name and internet connection.",
"aimissing":"AI is not configured. Add OPENAI_API_KEY to enable AI answers.",
"marketlink":"Open Agmarknet official portal","official":"Open official website",
"temp":"Temperature","humidity":"Humidity","rain":"Precipitation","wind":"Wind speed",
"voicehelp":"Tap the microphone and speak your question.","noresult":"No matching crop found.","voice_title":"AgriHub Voice Assistant","voice_placeholder":"Type or speak your farming question","voice_start":"Start speaking","voice_send":"Ask","voice_stop":"Stop listening","voice_empty":"Please speak or type a question first.","voice_long":"Please keep your question under 2,000 characters.","voice_error":"Sorry, the assistant is unavailable right now. Please try again.","camera_title":"AI Crop Disease Detection","camera_start":"Open live camera","camera_capture":"Take picture","camera_stop":"Stop camera","diagnose":"Analyze plant picture","diagnosing":"Analyzing picture...","diagnosis_result":"AI observation","camera_help":"Take a clear picture of the affected leaf or plant. AI gives a preliminary suggestion, not a confirmed diagnosis.","camera_error":"Could not access the camera. Allow camera permission or upload a picture.","image_error":"Choose a JPG, PNG or WEBP image smaller than 5 MB.","ai_image_missing":"Set OPENAI_API_KEY to analyze plant pictures.","no_diagnosis":"The AI could not identify a likely issue. Try a clearer close-up in natural light."
},
"kn": {
"app":"ಆಗ್ರಿಹಬ್","choose":"ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ","register":"ರೈತರ ನೋಂದಣಿ","login":"ರೈತರ ಲಾಗಿನ್",
"name":"ರೈತರ ಹೆಸರು","phone":"ದೂರವಾಣಿ ಸಂಖ್ಯೆ","village":"ಗ್ರಾಮ / ಪಟ್ಟಣ","password":"ಗುಪ್ತಪದ (ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳು)",
"create":"ಖಾತೆ ತೆರೆಯಿರಿ","already":"ಈಗಾಗಲೇ ನೋಂದಾಯಿಸಿದ್ದೀರಾ?","new":"ಹೊಸ ರೈತರೇ?","login_link":"ಲಾಗಿನ್","register_link":"ಇಲ್ಲಿ ನೋಂದಾಯಿಸಿ",
"welcome":"ನಮಸ್ಕಾರ","sub":"ನಿಮ್ಮ ಸ್ಮಾರ್ಟ್ ಕೃಷಿ ಸಹಾಯಕ","crop":"ಬೆಳೆ ಮಾಹಿತಿ","weather":"ಹವಾಮಾನ",
"assistant":"AI ಕೃಷಿ ಸಹಾಯಕ","disease":"ಸಸ್ಯದ ರೋಗದ ಚಿತ್ರ ಅಪ್‌ಲೋಡ್","fertilizer":"ಗೊಬ್ಬರ ಸಲಹೆ",
"market":"ಮಾರುಕಟ್ಟೆ ಬೆಲೆ","schemes":"ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು","profile":"ರೈತರ ವಿವರಗಳು","voice":"ಧ್ವನಿ ಸಹಾಯಕ",
"logout":"ಲಾಗ್ ಔಟ್","home":"ಮುಖಪುಟ","ask":"ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ","speak":"ಮಾತನಾಡಿ","askbtn":"ಆಗ್ರಿಹಬ್‌ಗೆ ಕೇಳಿ",
"city":"ನಿಮ್ಮ ಊರಿನ ಹೆಸರನ್ನು ನಮೂದಿಸಿ","getweather":"ಹವಾಮಾನ ತಿಳಿಯಿರಿ","search":"ಬೆಳೆ ಹುಡುಕಿ","season":"ಋತು",
"soil":"ಮಣ್ಣು","tips":"ಬೆಳೆ ಸಲಹೆಗಳು","selectcrop":"ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ","show":"ಸಲಹೆ ತೋರಿಸಿ","upload":"ಸಸ್ಯದ ಚಿತ್ರ ಆಯ್ಕೆಮಾಡಿ",
"uploadbtn":"ಚಿತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ","saved":"ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಉಳಿಸಲಾಗಿದೆ.","diagnosis":"ಈ ಆವೃತ್ತಿಯಲ್ಲಿ ಚಿತ್ರವನ್ನು ಮಾತ್ರ ಉಳಿಸಲಾಗುತ್ತದೆ; ರೋಗ ಪತ್ತೆ ಮಾಡುವುದಿಲ್ಲ. ಅದಕ್ಕೆ ತರಬೇತಿ ಪಡೆದ AI ಮಾದರಿ ಅಗತ್ಯ.",
"marketnote":"ನೇರ ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳ ಸಂಪರ್ಕ ಇನ್ನೂ ಇಲ್ಲ. ಸ್ಥಳೀಯ APMC ಅಥವಾ Agmarknet ನಲ್ಲಿ ಇಂದಿನ ಬೆಲೆ ಪರಿಶೀಲಿಸಿ.",
"schemenote":"ಯೋಜನೆಗಳ ನಿಯಮಗಳು ಮತ್ತು ಅರ್ಹತೆ ಬದಲಾಗಬಹುದು. ಅಧಿಕೃತ ತಾಣದಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.",
"soilnote":"ಗೊಬ್ಬರ ಹಾಕುವ ಮೊದಲು ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮತ್ತು ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಗಳ ಸಲಹೆ ಪಡೆಯಿರಿ.",
"answer":"ಆಗ್ರಿಹಬ್ ಉತ್ತರ","read":"ಉತ್ತರವನ್ನು ಕೇಳಿ","listen":"🔊 ಸೂಚನೆ ಕೇಳಿ","language":"ಆದ್ಯತೆಯ ಭಾಷೆ",
"save":"ಬದಲಾವಣೆ ಉಳಿಸಿ","profiletitle":"ನಿಮ್ಮ ವಿವರಗಳನ್ನು ಬದಲಾಯಿಸಿ","phonefixed":"ಇಲ್ಲಿ ದೂರವಾಣಿ ಸಂಖ್ಯೆಯನ್ನು ಬದಲಾಯಿಸಲಾಗುವುದಿಲ್ಲ",
"invalid":"ದೂರವಾಣಿ ಸಂಖ್ಯೆ ಅಥವಾ ಗುಪ್ತಪದ ಸರಿಯಾಗಿಲ್ಲ.","registered":"ನೋಂದಣಿ ಯಶಸ್ವಿಯಾಗಿದೆ. ಈಗ ಲಾಗಿನ್ ಮಾಡಿ.",
"exists":"ಈ ದೂರವಾಣಿ ಸಂಖ್ಯೆ ಈಗಾಗಲೇ ನೋಂದಾಯಿಸಲಾಗಿದೆ.","badfields":"ಹೆಸರು, ದೂರವಾಣಿ ಸಂಖ್ಯೆ ಮತ್ತು ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳ ಗುಪ್ತಪದ ನಮೂದಿಸಿ.",
"weathererror":"ಹವಾಮಾನ ಮಾಹಿತಿ ಸಿಗಲಿಲ್ಲ. ಊರಿನ ಹೆಸರು ಮತ್ತು ಇಂಟರ್ನೆಟ್ ಪರಿಶೀಲಿಸಿ.",
"aimissing":"AI ಇನ್ನೂ ಸಕ್ರಿಯವಾಗಿಲ್ಲ. AI ಉತ್ತರಗಳಿಗಾಗಿ OPENAI_API_KEY ಹೊಂದಿಸಿ.",
"marketlink":"Agmarknet ಅಧಿಕೃತ ತಾಣ ತೆರೆಯಿರಿ","official":"ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್ ತೆರೆಯಿರಿ",
"temp":"ತಾಪಮಾನ","humidity":"ತೇವಾಂಶ","rain":"ಮಳೆ","wind":"ಗಾಳಿಯ ವೇಗ",
"voicehelp":"ಮೈಕ್ರೋಫೋನ್ ಒತ್ತಿ ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಮಾತನಾಡಿ.","noresult":"ಹೊಂದುವ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ.","voice_title":"ಆಗ್ರಿಹಬ್ ಧ್ವನಿ ಸಹಾಯಕ","voice_placeholder":"ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಬರೆಯಿರಿ ಅಥವಾ ಮಾತನಾಡಿ","voice_start":"ಮಾತನಾಡಲು ಪ್ರಾರಂಭಿಸಿ","voice_send":"ಕೇಳಿ","voice_stop":"ಕೇಳುವುದನ್ನು ನಿಲ್ಲಿಸಿ","voice_empty":"ದಯವಿಟ್ಟು ಮೊದಲು ಪ್ರಶ್ನೆಯನ್ನು ಮಾತನಾಡಿ ಅಥವಾ ಬರೆಯಿರಿ.","voice_long":"ದಯವಿಟ್ಟು 2,000 ಅಕ್ಷರಗಳಿಗಿಂತ ಚಿಕ್ಕ ಪ್ರಶ್ನೆ ನೀಡಿ.","voice_error":"ಕ್ಷಮಿಸಿ, ಸಹಾಯಕ ಈಗ ಲಭ್ಯವಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.","camera_title":"AI ಬೆಳೆ ರೋಗ ಪತ್ತೆ","camera_start":"ಲೈವ್ ಕ್ಯಾಮೆರಾ ತೆರೆಯಿರಿ","camera_capture":"ಚಿತ್ರ ತೆಗೆಯಿರಿ","camera_stop":"ಕ್ಯಾಮೆರಾ ನಿಲ್ಲಿಸಿ","diagnose":"ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಪರಿಶೀಲಿಸಿ","diagnosing":"ಚಿತ್ರ ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...","diagnosis_result":"AI ಗಮನಿಕೆ","camera_help":"ಬಾಧಿತ ಎಲೆ ಅಥವಾ ಸಸ್ಯದ ಸ್ಪಷ್ಟ ಚಿತ್ರ ತೆಗೆಯಿರಿ. AI ಸಲಹೆ ಪ್ರಾಥಮಿಕ ಮಾಹಿತಿ ಮಾತ್ರ; ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ.","camera_error":"ಕ್ಯಾಮೆರಾ ತೆರೆಯಲಾಗಲಿಲ್ಲ. ಅನುಮತಿ ನೀಡಿ ಅಥವಾ ಚಿತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.","image_error":"5 MB ಗಿಂತ ಕಡಿಮೆ ಗಾತ್ರದ JPG, PNG ಅಥವಾ WEBP ಚಿತ್ರ ಆಯ್ಕೆಮಾಡಿ.","ai_image_missing":"ಚಿತ್ರ ಪರಿಶೀಲಿಸಲು OPENAI_API_KEY ಹೊಂದಿಸಿ.","no_diagnosis":"ಈ ಚಿತ್ರದಿಂದ ಸಮಸ್ಯೆಯನ್ನು ಗುರುತಿಸಲಾಗಲಿಲ್ಲ. ಸ್ಪಷ್ಟ ಚಿತ್ರ ತೆಗೆಯಿರಿ."
},

"hi": {
"app":"एग्रीहब","choose":"अपनी भाषा चुनें","register":"किसान पंजीकरण","login":"किसान लॉगिन",
"name":"किसान का नाम","phone":"मोबाइल नंबर","village":"गाँव / शहर","password":"पासवर्ड (कम से कम 6 अक्षर)",
"create":"खाता बनाएँ","already":"पहले से पंजीकृत हैं?","new":"नए किसान हैं?","login_link":"लॉगिन","register_link":"यहाँ पंजीकरण करें",
"welcome":"नमस्ते","sub":"आपका स्मार्ट कृषि सहायक","crop":"फसल की जानकारी","weather":"मौसम",
"assistant":"AI कृषि सहायक","disease":"पौधे की तस्वीर अपलोड करें","fertilizer":"खाद की सलाह",
"market":"बाज़ार भाव","schemes":"सरकारी योजनाएँ","profile":"किसान की जानकारी","voice":"आवाज़ सहायक",
"logout":"लॉगआउट","home":"होम","ask":"अपना कृषि सवाल पूछें","speak":"बोलें","askbtn":"AgriHub से पूछें",
"city":"अपने गाँव या शहर का नाम लिखें","getweather":"मौसम देखें","search":"फसल खोजें","season":"मौसम","soil":"मिट्टी","tips":"खेती के सुझाव",
"selectcrop":"फसल चुनें","show":"सलाह दिखाएँ","upload":"पौधे की तस्वीर चुनें","uploadbtn":"तस्वीर अपलोड करें",
"saved":"तस्वीर अपलोड और सेव हो गई।","diagnosis":"यह संस्करण केवल तस्वीर सेव करता है, बीमारी की पहचान नहीं करता। इसके लिए प्रशिक्षित AI मॉडल चाहिए।",
"marketnote":"लाइव बाज़ार भाव उपलब्ध नहीं हैं। आज के भाव के लिए स्थानीय APMC या Agmarknet देखें।",
"schemenote":"योजनाओं के नियम और पात्रता बदल सकते हैं। आधिकारिक वेबसाइट पर जाँच करें।",
"soilnote":"खाद डालने से पहले मिट्टी की जाँच और स्थानीय कृषि विशेषज्ञ की सलाह लें।",
"answer":"AgriHub का जवाब","read":"जवाब सुनें","listen":"🔊 निर्देश सुनें","language":"पसंदीदा भाषा",
"save":"बदलाव सेव करें","profiletitle":"अपनी जानकारी बदलें","phonefixed":"यहाँ मोबाइल नंबर नहीं बदला जा सकता",
"invalid":"मोबाइल नंबर या पासवर्ड गलत है।","registered":"पंजीकरण सफल हुआ। कृपया लॉगिन करें।",
"exists":"यह मोबाइल नंबर पहले से पंजीकृत है।","badfields":"नाम, मोबाइल नंबर और कम से कम 6 अक्षरों का पासवर्ड भरें।",
"weathererror":"मौसम की जानकारी नहीं मिली। जगह का नाम और इंटरनेट जाँचें।",
"aimissing":"AI चालू नहीं है। AI जवाबों के लिए OPENAI_API_KEY सेट करें।",
"marketlink":"Agmarknet की आधिकारिक वेबसाइट खोलें","official":"आधिकारिक वेबसाइट खोलें",
"temp":"तापमान","humidity":"नमी","rain":"वर्षा","wind":"हवा की गति",
"voicehelp":"माइक्रोफोन दबाकर अपना सवाल बोलें।","noresult":"कोई मिलती-जुलती फसल नहीं मिली।","voice_title":"एग्रीहब आवाज़ सहायक","voice_placeholder":"अपना खेती का सवाल लिखें या बोलें","voice_start":"बोलना शुरू करें","voice_send":"पूछें","voice_stop":"सुनना बंद करें","voice_empty":"कृपया पहले अपना सवाल बोलें या लिखें।","voice_long":"कृपया 2,000 अक्षरों से छोटा सवाल लिखें।","voice_error":"क्षमा करें, सहायक अभी उपलब्ध नहीं है। कृपया फिर कोशिश करें।","camera_title":"AI फसल रोग पहचान","camera_start":"लाइव कैमरा खोलें","camera_capture":"तस्वीर लें","camera_stop":"कैमरा बंद करें","diagnose":"पौधे की तस्वीर जाँचें","diagnosing":"तस्वीर की जाँच हो रही है...","diagnosis_result":"AI का निरीक्षण","camera_help":"प्रभावित पत्ती या पौधे की साफ तस्वीर लें। AI का सुझाव शुरुआती जानकारी है, पक्की पुष्टि नहीं।","camera_error":"कैमरा नहीं खुला। अनुमति दें या तस्वीर अपलोड करें।","image_error":"5 MB से छोटी JPG, PNG या WEBP तस्वीर चुनें।","ai_image_missing":"तस्वीर जाँचने के लिए OPENAI_API_KEY सेट करें।","no_diagnosis":"इस तस्वीर से समस्या पहचान नहीं पाए। साफ तस्वीर लें।",
"machinery":"कृषि मशीन किराया","labour":"कृषि मजदूर सेवा","bookings":"मेरी बुकिंग",
"provider":"मालिक / सेवा प्रदाता","equipment":"मशीन का नाम","machine_type":"मशीन का प्रकार","rate":"किराया (प्रति घंटा/दिन)","available":"उपलब्धता / तारीख",
"details":"विवरण","book":"बुक करें","date":"काम की तारीख","hours":"घंटे / दिन","workers":"मजदूरों की संख्या","wage":"मजदूरी (प्रति व्यक्ति/दिन)",
"work":"काम का प्रकार","location":"गाँव / स्थान","submit":"बुकिंग भेजें","pending":"लंबित","accepted":"स्वीकार","rejected":"अस्वीकार",
"booking_success":"आपकी बुकिंग भेज दी गई है।","no_items":"अभी कोई सेवा उपलब्ध नहीं है।","booking_history":"बुकिंग इतिहास",
"machine_desc":"ट्रैक्टर, हार्वेस्टर, रोटावेटर और स्प्रेयर जैसी मशीनें खोजें।",
"labour_desc":"खेती के काम के लिए मजदूर खोजें और बुकिंग अनुरोध भेजें।"
},}


WORDS["en"].update({
"machinery":"Machinery Rental","labour":"Agricultural Labour Service","bookings":"My Bookings",
"provider":"Add a service listing","equipment":"Equipment name","machine_type":"Machine type","rate":"Rental rate (per hour/day)",
"available":"Available services","details":"Details","book":"Book this service","date":"Work date","hours":"Duration / quantity",
"workers":"Number of workers","wage":"Wage (per worker/day)","work":"Type of work","location":"Village / location",
"submit":"Submit","pending":"Pending","accepted":"Accepted","rejected":"Rejected","booking_success":"Your booking request has been submitted.",
"no_items":"No services are listed yet.","booking_history":"Booking history","machine_desc":"Find tractors, harvesters, rotavators and sprayers for rent.",
"labour_desc":"Find workers for farm activities and send a booking request.","saved_service":"Your service listing has been saved."
})
WORDS["kn"].update({
"machinery":"ಕೃಷಿ ಯಂತ್ರ ಬಾಡಿಗೆ","labour":"ಕೃಷಿ ಕಾರ್ಮಿಕರ ಸೇವೆ","bookings":"ನನ್ನ ಬುಕ್ಕಿಂಗ್‌ಗಳು",
"provider":"ಸೇವೆಯನ್ನು ಪ್ರಕಟಿಸಿ","equipment":"ಯಂತ್ರದ ಹೆಸರು","machine_type":"ಯಂತ್ರದ ವಿಧ","rate":"ಬಾಡಿಗೆ ದರ (ಗಂಟೆ/ದಿನಕ್ಕೆ)",
"available":"ಲಭ್ಯವಿರುವ ಸೇವೆಗಳು","details":"ವಿವರಗಳು","book":"ಈ ಸೇವೆಯನ್ನು ಬುಕ್ ಮಾಡಿ","date":"ಕೆಲಸದ ದಿನಾಂಕ","hours":"ಅವಧಿ / ಪ್ರಮಾಣ",
"workers":"ಕಾರ್ಮಿಕರ ಸಂಖ್ಯೆ","wage":"ವೇತನ (ಪ್ರತಿ ಕಾರ್ಮಿಕರಿಗೆ/ದಿನಕ್ಕೆ)","work":"ಕೆಲಸದ ವಿಧ","location":"ಗ್ರಾಮ / ಸ್ಥಳ",
"submit":"ಸಲ್ಲಿಸಿ","pending":"ಬಾಕಿಯಿದೆ","accepted":"ಸ್ವೀಕರಿಸಲಾಗಿದೆ","rejected":"ತಿರಸ್ಕರಿಸಲಾಗಿದೆ","booking_success":"ನಿಮ್ಮ ಬುಕ್ಕಿಂಗ್ ವಿನಂತಿ ಕಳುಹಿಸಲಾಗಿದೆ.",
"no_items":"ಇನ್ನೂ ಯಾವುದೇ ಸೇವೆ ಲಭ್ಯವಿಲ್ಲ.","booking_history":"ಬುಕ್ಕಿಂಗ್ ಇತಿಹಾಸ","machine_desc":"ಟ್ರ್ಯಾಕ್ಟರ್, ಹಾರ್ವೆಸ್ಟರ್, ರೋಟಾವೇಟರ್ ಮತ್ತು ಸ್ಪ್ರೇಯರ್ ಬಾಡಿಗೆಗೆ ಹುಡುಕಿ.",
"labour_desc":"ಕೃಷಿ ಕೆಲಸಗಳಿಗೆ ಕಾರ್ಮಿಕರನ್ನು ಹುಡುಕಿ ಮತ್ತು ಬುಕ್ಕಿಂಗ್ ವಿನಂತಿ ಕಳುಹಿಸಿ.","saved_service":"ನಿಮ್ಮ ಸೇವೆಯ ವಿವರಗಳನ್ನು ಉಳಿಸಲಾಗಿದೆ."
})
WORDS["hi"].update({
"machine_type":"मशीन का प्रकार","available":"उपलब्ध सेवाएँ","saved_service":"आपकी सेवा की जानकारी सेव हो गई।"
})

def msg(k, lang=None):
    return WORDS.get(lang or session.get("language","kn"), WORDS["kn"]).get(k,k)

@app.context_processor
def inject():
    return {"t": msg, "lang": session.get("language","kn")}

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS farmers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,phone TEXT UNIQUE NOT NULL,
        village TEXT,language TEXT DEFAULT 'kn',password TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS uploads(
        id INTEGER PRIMARY KEY AUTOINCREMENT,farmer_id INTEGER,filename TEXT,created_at TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS machinery(
        id INTEGER PRIMARY KEY AUTOINCREMENT,owner_id INTEGER,name TEXT NOT NULL,kind TEXT NOT NULL,
        rate TEXT NOT NULL,village TEXT NOT NULL,phone TEXT NOT NULL,details TEXT,available TEXT DEFAULT 'Available')""")
        c.execute("""CREATE TABLE IF NOT EXISTS labour_services(
        id INTEGER PRIMARY KEY AUTOINCREMENT,provider_id INTEGER,work TEXT NOT NULL,workers INTEGER NOT NULL,
        wage TEXT NOT NULL,village TEXT NOT NULL,phone TEXT NOT NULL,details TEXT,available TEXT DEFAULT 'Available')""")
        c.execute("""CREATE TABLE IF NOT EXISTS service_bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,farmer_id INTEGER,service_type TEXT NOT NULL,service_id INTEGER,
        service_name TEXT NOT NULL,work_date TEXT NOT NULL,quantity TEXT,location TEXT NOT NULL,
        notes TEXT,status TEXT DEFAULT 'Pending',created_at TEXT NOT NULL)""")

def protected(fn):
    @wraps(fn)
    def inner(*a,**kw):
        if not session.get("farmer_id"): return redirect(url_for("login"))
        return fn(*a,**kw)
    return inner

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("farmer_id") else url_for("language"))

@app.route("/language")
def language():
    return render_template("language.html")

@app.route("/set-language/<choice>")
def set_language(choice):
    if choice in ("kn","en","hi"):
        session["language"]=choice
        if session.get("farmer_id"):
            with connect() as c: c.execute("UPDATE farmers SET language=? WHERE id=?",(choice,session["farmer_id"]))
    return redirect(request.referrer or url_for("language"))

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name","").strip(); phone=request.form.get("phone","").strip()
        village=request.form.get("village","").strip(); lang=request.form.get("language","kn")
        password=request.form.get("password","")
        if not name or not phone or len(password)<6:
            flash(msg("badfields",lang),"danger")
        else:
            try:
                with connect() as c:
                    c.execute("INSERT INTO farmers(name,phone,village,language,password) VALUES(?,?,?,?,?)",
                    (name,phone,village,lang,generate_password_hash(password)))
                session["language"]=lang; flash(msg("registered",lang),"success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError: flash(msg("exists",lang),"danger")
    return render_template("register.html")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        phone=request.form.get("phone","").strip(); password=request.form.get("password","")
        with connect() as c: farmer=c.execute("SELECT * FROM farmers WHERE phone=?",(phone,)).fetchone()
        if farmer and check_password_hash(farmer["password"],password):
            session.update(farmer_id=farmer["id"],farmer_name=farmer["name"],language=farmer["language"] or "kn")
            return redirect(url_for("dashboard"))
        flash(msg("invalid"),"danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("language"))

@app.route("/dashboard")
@protected
def dashboard(): return render_template("dashboard.html")

@app.route("/profile",methods=["GET","POST"])
@protected
def profile():
    with connect() as c:
        farmer=c.execute("SELECT * FROM farmers WHERE id=?",(session["farmer_id"],)).fetchone()
        if request.method=="POST":
            name=request.form.get("name","").strip(); village=request.form.get("village","").strip()
            language=request.form.get("language","kn")
            if name:
                c.execute("UPDATE farmers SET name=?,village=?,language=? WHERE id=?",
                          (name,village,language,session["farmer_id"]))
                session["farmer_name"]=name; session["language"]=language
                flash(msg("save",language),"success"); return redirect(url_for("profile"))
    return render_template("profile.html",farmer=farmer)

CROPS=[
("ಭತ್ತ / Rice","ಮುಂಗಾರು ಅಥವಾ ಹಿಂಗಾರು","ಜೇಡಿ ಅಥವಾ ಲೋಮಿ ಮಣ್ಣು","ಉತ್ತಮ ಬೀಜ ಬಳಸಿ; ನೀರು ನಿಲ್ಲುವಿಕೆ ಮತ್ತು ಕಳೆ ನಿಯಂತ್ರಿಸಿ."),
("ರಾಗಿ / Ragi","ಮುಖ್ಯವಾಗಿ ಮುಂಗಾರು","ಕೆಂಪು ಅಥವಾ ನೀರು ಬಸಿದು ಹೋಗುವ ಮಣ್ಣು","ಸ್ಥಳೀಯ ತಳಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ; ಸಮಯಕ್ಕೆ ಕಳೆ ತೆಗೆಯಿರಿ."),
("ಮೆಕ್ಕೆಜೋಳ / Maize","ಪ್ರದೇಶಕ್ಕೆ ಅನುಗುಣವಾಗಿ","ನೀರು ಬಸಿದು ಹೋಗುವ ಲೋಮಿ ಮಣ್ಣು","ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ."),
("ಟೊಮೇಟೊ / Tomato","ಹಲವು ಋತುಗಳಲ್ಲಿ","ನೀರು ಬಸಿದು ಹೋಗುವ ಮಣ್ಣು","ಆರೋಗ್ಯಕರ ಸಸಿಗಳನ್ನು ಬಳಸಿ; ಎಲೆ ರೋಗ ಗಮನಿಸಿ."),
("ಕಡಲೆಕಾಯಿ / Groundnut","ಮುಂಗಾರು ಅಥವಾ ಹಿಂಗಾರು","ಮರಳು ಮಿಶ್ರಿತ ಲೋಮಿ ಮಣ್ಣು","ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ; ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.")
]
FERT=[
("Rice","ಭತ್ತ","ಮಣ್ಣಿನ ಪರೀಕ್ಷೆಯ ಆಧಾರದ ಮೇಲೆ ಗೊಬ್ಬರ ಬಳಸಿ. ಸ್ಥಳೀಯ ಶಿಫಾರಸನ್ನು ಪಾಲಿಸಿ."),
("Ragi","ರಾಗಿ","ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ಬಳಸಿ. ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ."),
("Maize","ಮೆಕ್ಕೆಜೋಳ","ಮಣ್ಣಿನ ಪರೀಕ್ಷೆಯ ಆಧಾರದ ಮೇಲೆ NPK ಬಳಸಿ."),
("Tomato","ಟೊಮೇಟೊ","ಬೆಳೆಯ ಹಂತಕ್ಕೆ ತಕ್ಕ ಪೋಷಕಾಂಶ ನೀಡಿ. ಅತಿಯಾದ ಗೊಬ್ಬರ ತಪ್ಪಿಸಿ."),
("Groundnut","ಕಡಲೆಕಾಯಿ","ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಮತ್ತು ಕೃಷಿ ಅಧಿಕಾರಿಗಳ ಸಲಹೆ ಪಾಲಿಸಿ.")
]

@app.route("/crops")
@protected
def crops():
    q=request.args.get("q","").lower()
    rows=[x for x in CROPS if q in " ".join(x).lower()] if q else CROPS
    return render_template("crops.html",crops=rows)

@app.route("/fertilizer",methods=["GET","POST"])
@protected
def fertilizer():
    selected=request.form.get("crop","") if request.method=="POST" else ""
    item=next((x for x in FERT if x[0]==selected),None)
    return render_template("fertilizer.html",fert=FERT,item=item)

@app.route("/weather",methods=["GET","POST"])
@protected
def weather():
    result=None; error=None; city=request.form.get("city","").strip() if request.method=="POST" else ""
    if city:
        try:
            geo=requests.get("https://geocoding-api.open-meteo.com/v1/search",
                params={"name":city,"count":1,"language":"en","format":"json"},timeout=10).json()
            places=geo.get("results",[])
            if places:
                p=places[0]
                data=requests.get("https://api.open-meteo.com/v1/forecast",
                    params={"latitude":p["latitude"],"longitude":p["longitude"],
                    "current":"temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                    "timezone":"auto"},timeout=10).json()
                result={"place":p["name"],"current":data.get("current",{})}
            else: error=msg("weathererror")
        except requests.RequestException: error=msg("weathererror")
    return render_template("weather.html",result=result,error=error,city=city)

@app.route("/disease", methods=["GET", "POST"])
@protected
def disease():
    uploaded = None
    diagnosis = None
    if request.method == "POST":
        f = request.files.get("plant_image")
        allowed = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
        ext = f.filename.rsplit(".", 1)[-1].lower() if f and f.filename and "." in f.filename else ""
        if not f or not f.filename or ext not in allowed:
            flash(msg("image_error"), "warning")
        else:
            image_bytes = f.read()
            if not image_bytes or len(image_bytes) > 5 * 1024 * 1024:
                flash(msg("image_error"), "warning")
            elif not os.environ.get("OPENAI_API_KEY"):
                diagnosis = msg("ai_image_missing")
            else:
                try:
                    encoded = base64.b64encode(image_bytes).decode("ascii")
                    lang = session.get("language", "kn")
                    language_name = {"kn":"Kannada", "hi":"Hindi", "en":"simple English"}.get(lang,"simple English")
                    prompt = ("You are a cautious crop-health assistant. Examine this plant photo and reply in " + language_name +
                    ". Use simple short sentences. Describe visible symptoms, possible causes only if supported, what extra photo/info would help, and safe next steps. State clearly that this is not a confirmed diagnosis. Do not prescribe pesticide brands, chemical mixtures or dosage. Recommend confirmation from a local agriculture officer/KVK and following product labels.")
                    r = requests.post("https://api.openai.com/v1/chat/completions",
                        headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"],"Content-Type":"application/json"},
                        json={"model":os.environ.get("OPENAI_VISION_MODEL","gpt-4o-mini"),"messages":[{"role":"user","content":[{"type":"text","text":prompt},{"type":"image_url","image_url":{"url":"data:"+allowed[ext]+";base64,"+encoded}}]}],"max_tokens":500,"temperature":0.2},timeout=60)
                    r.raise_for_status(); diagnosis=r.json()["choices"][0]["message"]["content"].strip()
                    filename=f'{session["farmer_id"]}_{int(datetime.now().timestamp())}.{ext}'
                    with open(os.path.join(UPLOADS,filename),"wb") as out: out.write(image_bytes)
                    with connect() as c: c.execute("INSERT INTO uploads(farmer_id,filename,created_at) VALUES(?,?,?)",(session["farmer_id"],filename,datetime.now().isoformat()))
                    uploaded=filename
                except requests.RequestException:
                    app.logger.exception("Plant image analysis API failed"); diagnosis=msg("voice_error")
                except Exception:
                    app.logger.exception("Plant image analysis failed"); diagnosis=msg("no_diagnosis")
    return render_template("disease.html",uploaded=uploaded,diagnosis=diagnosis)


@app.route("/market")
@protected
def market(): return render_template("market.html")

@app.route("/schemes")
@protected
def schemes(): return render_template("schemes.html")

# AgriHub assistant scope: only answer questions about farming and AgriHub services.
AGRIHUB_SCOPE_KEYWORDS = [
    # English
    "agrihub", "agriculture", "agricultural", "farming", "farmer", "farm",
    "crop", "crops", "seed", "seeds", "sowing", "plant", "plants", "leaf", "leaves",
    "disease", "pest", "insect", "soil", "fertilizer", "fertiliser", "manure", "compost",
    "irrigation", "water", "harvest", "harvesting", "rice", "paddy", "wheat", "maize",
    "corn", "tomato", "cotton", "sugarcane", "weather", "rain", "temperature",
    "market price", "mandi", "crop price", "government scheme", "farmer scheme",
    "subsidy", "tractor", "machinery", "machine rental", "equipment rental",
    "harvester", "rotavator", "sprayer", "farm labour", "farm labor", "farm worker",
    "labour booking", "labor booking", "dairy", "cattle", "livestock", "animal feed",
    "krishi", "kvk", "kisan", "booking",
    # Kannada
    "ಕೃಷಿ", "ರೈತ", "ರೈತರು", "ಬೆಳೆ", "ಬೀಜ", "ಸಸಿ", "ಗಿಡ", "ಎಲೆ", "ರೋಗ", "ಕೀಟ",
    "ಮಣ್ಣು", "ಗೊಬ್ಬರ", "ನೀರು", "ನೀರಾವರಿ", "ಕೊಯ್ಲು", "ಭತ್ತ", "ಅಕ್ಕಿ", "ಗೋಧಿ",
    "ಜೋಳ", "ಟೊಮೆಟೊ", "ಹವಾಮಾನ", "ಮಳೆ", "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", "ಸರ್ಕಾರಿ ಯೋಜನೆ",
    "ರೈತ ಯೋಜನೆ", "ಸಬ್ಸಿಡಿ", "ಟ್ರ್ಯಾಕ್ಟರ್", "ಯಂತ್ರೋಪಕರಣ", "ಬಾಡಿಗೆ", "ಕೃಷಿ ಕಾರ್ಮಿಕ",
    "ಕಾರ್ಮಿಕ", "ಹಸು", "ಜಾನುವಾರು", "ಧನ್ಯವಾದ",
    # Hindi
    "कृषि", "खेती", "किसान", "फसल", "बीज", "पौधा", "पौधे", "पत्ता", "पत्ते",
    "रोग", "बीमारी", "कीट", "मिट्टी", "खाद", "उर्वरक", "सिंचाई", "पानी", "कटाई",
    "धान", "चावल", "गेहूं", "मक्का", "टमाटर", "मौसम", "बारिश", "मंडी",
    "बाजार भाव", "फसल का भाव", "सरकारी योजना", "किसान योजना", "सब्सिडी",
    "ट्रैक्टर", "कृषि मशीन", "किराया", "मजदूर", "मजदूरी", "कृषि श्रमिक",
    "पशुपालन", "डेयरी", "पशु चारा"
]
AGRIHUB_OUT_OF_SCOPE = {
    "en": "This feature is not currently available in AgriHub. We can consider adding it in future feature enhancements. Please ask a question about farming or an AgriHub service.",
    "kn": "ಈ ವೈಶಿಷ್ಟ್ಯವು ಪ್ರಸ್ತುತ AgriHub ನಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ. ಭವಿಷ್ಯದ ವೈಶಿಷ್ಟ್ಯ ಸುಧಾರಣೆಯಲ್ಲಿ ಇದನ್ನು ಸೇರಿಸುವುದನ್ನು ಪರಿಗಣಿಸಬಹುದು. ದಯವಿಟ್ಟು ಕೃಷಿ ಅಥವಾ AgriHub ಸೇವೆಗಳ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಿ.",
    "hi": "यह सुविधा अभी AgriHub में उपलब्ध नहीं है। इसे भविष्य के फीचर अपडेट में शामिल करने पर विचार किया जा सकता है। कृपया खेती या AgriHub सेवाओं के बारे में सवाल पूछें।"
}
def is_agrihub_question(question):
    text = (question or "").casefold()
    return any(keyword.casefold() in text for keyword in AGRIHUB_SCOPE_KEYWORDS)
def agrihub_scope_message(language=None):
    language = language or session.get("language", "en")
    return AGRIHUB_OUT_OF_SCOPE.get(language, AGRIHUB_OUT_OF_SCOPE["en"])


@app.route("/assistant",methods=["GET","POST"])
@protected
def assistant():
    answer=None; question=""
    if request.method=="POST":
        question=request.form.get("question","").strip()
        if question:
            if not is_agrihub_question(question):
                answer = agrihub_scope_message()
                return render_template("assistant.html",answer=answer,question=question)
            try:
                answer=get_ai_answer(question, session.get("language","kn"))
                if not answer:
                    answer=msg("aimissing")
            except Exception:
                app.logger.exception("AgriHub assistant failed")
                answer=msg("voice_error")
    return render_template("assistant.html",answer=answer,question=question)


def get_ai_answer(question, language):
    """Return a farming answer in the selected language using the configured AI provider."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    language_name = {"kn": "Kannada", "hi": "Hindi", "en": "simple English"}.get(language, "simple English")
    system = (
        "You are AgriHub, a careful and practical agriculture assistant for farmers in India. "
        "Only answer questions about agriculture, farming, crops, farm animals, and services/features available in AgriHub. "
        "If a request is outside these topics, politely say that the feature is not currently available and may be considered for future feature enhancements. "
        f"Always answer in {language_name}. Use short, simple sentences and explain difficult words. "
        "Give safe general farming guidance. Do not invent live market prices, weather, government "
        "scheme eligibility, or chemical dosages. For pesticide/fertilizer decisions, recommend "
        "reading the product label and consulting a local agriculture officer. For urgent crop "
        "disease or pest problems, recommend a local Krishi Vigyan Kendra/agriculture officer. "
        "When useful, give numbered steps. Keep the answer easy to understand when read aloud."
    )
    r = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        json={
            "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": question}
            ],
            "temperature": 0.3
        },
        timeout=35
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


@app.route("/voice-assistant", methods=["POST"])
@protected
def voice_assistant_api():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"ok": False, "answer": msg("voice_empty")}), 400
    if len(question) > 2000:
        return jsonify({"ok": False, "answer": msg("voice_long")}), 400
    language = session.get("language", "kn")
    if not is_agrihub_question(question):
        return jsonify({"ok": True, "out_of_scope": True, "answer": agrihub_scope_message(language)})
    try:
        answer = get_ai_answer(question, language)
        if not answer:
            answer = msg("aimissing", language)
            return jsonify({"ok": False, "answer": answer, "needs_api_key": True}), 503
        return jsonify({"ok": True, "answer": answer})
    except requests.RequestException:
        return jsonify({"ok": False, "answer": msg("voice_error", language)}), 502
    except Exception:
        app.logger.exception("AgriHub voice assistant failed")
        return jsonify({"ok": False, "answer": msg("voice_error", language)}), 500


@app.route("/machinery", methods=["GET","POST"])
@protected
def machinery():
    if request.method=="POST":
        name=request.form.get("name","").strip()
        kind=request.form.get("kind","").strip()
        rate=request.form.get("rate","").strip()
        village=request.form.get("village","").strip()
        phone=request.form.get("phone","").strip()
        details=request.form.get("details","").strip()
        if name and kind and rate and village and phone:
            with connect() as c:
                c.execute("INSERT INTO machinery(owner_id,name,kind,rate,village,phone,details) VALUES(?,?,?,?,?,?,?)",
                          (session["farmer_id"],name,kind,rate,village,phone,details))
            flash(msg("saved_service"),"success")
            return redirect(url_for("machinery"))
    with connect() as c:
        items=c.execute("SELECT * FROM machinery ORDER BY id DESC").fetchall()
    return render_template("machinery.html",items=items)

@app.route("/labour", methods=["GET","POST"])
@protected
def labour():
    if request.method=="POST":
        work=request.form.get("work","").strip()
        workers=request.form.get("workers","").strip()
        wage=request.form.get("wage","").strip()
        village=request.form.get("village","").strip()
        phone=request.form.get("phone","").strip()
        details=request.form.get("details","").strip()
        if work and workers.isdigit() and int(workers)>0 and wage and village and phone:
            with connect() as c:
                c.execute("INSERT INTO labour_services(provider_id,work,workers,wage,village,phone,details) VALUES(?,?,?,?,?,?,?)",
                          (session["farmer_id"],work,int(workers),wage,village,phone,details))
            flash(msg("saved_service"),"success")
            return redirect(url_for("labour"))
    with connect() as c:
        items=c.execute("SELECT * FROM labour_services ORDER BY id DESC").fetchall()
    return render_template("labour.html",items=items)

def create_booking(service_type, service_id, service_name):
    work_date=request.form.get("work_date","").strip()
    quantity=request.form.get("quantity","").strip()
    location=request.form.get("location","").strip()
    notes=request.form.get("notes","").strip()
    if not work_date or not location:
        flash(msg("badfields"),"danger")
        return False
    with connect() as c:
        c.execute("""INSERT INTO service_bookings
        (farmer_id,service_type,service_id,service_name,work_date,quantity,location,notes,created_at)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        (session["farmer_id"],service_type,service_id,service_name,work_date,quantity,location,notes,datetime.now().isoformat()))
    flash(msg("booking_success"),"success")
    return True

@app.route("/book/<service_type>/<int:service_id>", methods=["GET","POST"])
@protected
def book_service(service_type,service_id):
    if service_type not in ("machinery","labour"):
        return redirect(url_for("dashboard"))
    table="machinery" if service_type=="machinery" else "labour_services"
    with connect() as c:
        item=c.execute(f"SELECT * FROM {table} WHERE id=?",(service_id,)).fetchone()
    if not item: return redirect(url_for(service_type))
    service_name=item["name"] if service_type=="machinery" else item["work"]
    if request.method=="POST" and create_booking(service_type,service_id,service_name):
        return redirect(url_for("my_bookings"))
    return render_template("book_service.html",item=item,service_type=service_type,service_name=service_name)

@app.route("/my-bookings")
@protected
def my_bookings():
    with connect() as c:
        rows=c.execute("SELECT * FROM service_bookings WHERE farmer_id=? ORDER BY id DESC",(session["farmer_id"],)).fetchall()
    return render_template("my_bookings.html",rows=rows)

@app.errorhandler(413)
def too_big(e):
    flash("Image must be under 5 MB / ಚಿತ್ರ 5 MB ಗಿಂತ ಕಡಿಮೆ ಇರಬೇಕು.","danger")
    return redirect(url_for("disease"))

if __name__=="__main__":
    init_db()
    app.run(debug=True)
