AGRIHUB EXPANDED PROJECT

This is a separate folder named AgriHub_Expanded. It does not overwrite your previous project.

NEW FEATURES
- Three languages: Kannada, English and Hindi.
- Agricultural machinery rental listings (tractor, harvester, rotavator, sprayer, seed drill).
- Agricultural labour service listings.
- Farmers can send machinery and labour booking requests.
- My Bookings page shows the logged-in farmer's booking history.
- Existing AgriHub features are retained: registration/login, profile, crops, weather, AI assistant, fertilizer guidance, market link, schemes and plant image upload.
- Voice input and read-aloud support use the selected browser language where supported.

RUN IN VS CODE
1. Extract AgriHub_Expanded.zip.
2. Open the AgriHub_Expanded folder in VS Code.
3. Select Terminal > New Terminal.
4. Run:
   pip install -r requirements.txt
   python app.py
5. Open http://127.0.0.1:5000

HOW TO USE THE NEW SERVICES
- Sign in as a farmer.
- Open Machinery Rental or Agricultural Labour.
- To advertise a service, fill in the provider form and submit.
- To request a service, select Book on a listing and enter date and location.
- Open My Bookings to view your requests.

IMPORTANT
- The current version stores listings and booking requests locally in SQLite.
- Booking requests are Pending by default. There is no SMS/WhatsApp notification, online payment, live verification, or provider accept/reject dashboard yet.
- Listings are visible to all accounts on this local installation. Only list services you are authorized to offer, and confirm details directly before arranging work.
- Use a strong secret key before deployment. Do not expose the Flask debug server publicly.
- AI assistant requires OPENAI_API_KEY. Weather requires internet.
- Plant image upload stores the image; it does not diagnose plant disease.
- Market page links to Agmarknet; it does not fetch live prices.
- Hindi/Kannada speech recognition and playback depend on browser/device support.

OPTIONAL AI KEY (Windows PowerShell):
$env:OPENAI_API_KEY="your_api_key_here"
python app.py


GLOBAL AI VOICE ASSISTANT (UPDATED)
- A floating voice assistant is available on every page after farmer login.
- Farmer can type or speak a question in Kannada, English or Hindi.
- AgriHub sends the question to the AI service and reads the answer aloud in the selected language.
- The selected language is taken from the farmer's current AgriHub language setting.
- Speech input uses the browser Web Speech API; use an updated Chrome browser and allow microphone permission.
- Speech output uses the browser's built-in speech synthesis. Available voices depend on the device/browser.
- The assistant requires an internet connection and an OPENAI_API_KEY environment variable.
- Voice is not an always-listening assistant: the farmer must press the microphone button to start listening.
- Do not put the API key inside app.py or JavaScript. Set it in the terminal environment.


AI LIVE CAMERA CROP DISEASE CHECK
- Open Disease Detection after login; allow camera permission and press Open live camera.
- Take picture, then Analyze plant picture. You can also upload a JPG/PNG/WEBP image (max 5 MB).
- Requires OPENAI_API_KEY; optional OPENAI_VISION_MODEL (default gpt-4o-mini).
- Camera access requires localhost or HTTPS in most browsers.
- AI output is a preliminary visual suggestion, not a confirmed diagnosis. Confirm with a local agriculture officer/KVK. Do not choose or apply pesticides based only on AI output.
- Images that are successfully analyzed are saved under static/uploads.


UPDATED AGriHUB - ALL FEATURES IN ONE PROJECT
============================================
Included modules in this project: farmer registration/login; Kannada, English and Hindi language selection; farmer dashboard; AI text and voice assistant; crop/seed information; camera-based plant disease assistance; government schemes; machinery rental and booking; agricultural labour services; weather; fertilizer guidance; crop market information; farmer profile and bookings.

NEW UPDATE: AgriHub assistant scope check
-----------------------------------------
The typed assistant and voice assistant now check whether a question is related to farming or an AgriHub service. For questions outside this scope, the app displays a future feature enhancement message in the selected language (English, Kannada or Hindi), instead of sending the question to the AI assistant.

RUN THE PROJECT
---------------
1. Extract this ZIP file.
2. Open the extracted folder in VS Code.
3. Open Terminal in VS Code.
4. Run: python -m venv venv
5. Windows: venv\Scripts\activate
6. Run: pip install -r requirements.txt
7. Set your OpenAI API key in the terminal before starting the app:
   PowerShell: $env:OPENAI_API_KEY="YOUR_API_KEY"
   Command Prompt: set OPENAI_API_KEY=YOUR_API_KEY
8. Run: python app.py
9. Open the local address printed in the terminal (usually http://127.0.0.1:5000).

IMPORTANT
---------
AI assistant and AI image analysis require a valid API key and internet connection. Camera access works on localhost or HTTPS and requires browser permission. Weather and market information depend on the data/source implementation in this project; do not treat sample or unavailable values as live verified data. Camera disease results are preliminary guidance, not a confirmed diagnosis. Keep your API key private and never upload it to GitHub.


CAMERA TROUBLESHOOTING
1. Start AgriHub with: python app.py
2. Open Chrome and visit http://localhost:5000 (do not double-click an HTML file).
3. When Chrome asks for camera permission, choose Allow. If blocked, click the site icon beside the address bar, set Camera to Allow, and reload.
4. Close other apps that may be using the webcam.
5. If camera still cannot start, use the Choose a plant image upload option.
6. AI image analysis also requires OPENAI_API_KEY to be configured on the computer running Flask.
