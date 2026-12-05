function selectedSpeechLanguage() {
  const lang = document.documentElement.lang || "kn";
  return lang === "hi" ? "hi-IN" : (lang === "en" ? "en-IN" : "kn-IN");
}

function speakText(text) {
  if (!("speechSynthesis" in window)) {
    alert("Speech playback is not supported in this browser. Try an updated version of Chrome.");
    return;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = selectedSpeechLanguage();
  utterance.rate = 0.92;
  window.speechSynthesis.speak(utterance);
}

function speakElement(id) {
  const element = document.getElementById(id);
  if (element) speakText(element.innerText);
}

function voiceFill(id) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert("Voice input is not supported in this browser. Please use updated Google Chrome.");
    return;
  }
  const input = document.getElementById(id);
  if (!input) return;
  const recognition = new SpeechRecognition();
  recognition.lang = selectedSpeechLanguage();
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  recognition.onresult = event => {
    input.value = event.results[0][0].transcript;
    input.dispatchEvent(new Event("input", { bubbles: true }));
  };
  recognition.onerror = () => alert("Could not recognize your speech. Please try again.");
  recognition.start();
}

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("voiceToggle");
  const panel = document.getElementById("voicePanel");
  if (!toggle || !panel) return;

  const close = document.getElementById("voiceClose");
  const mic = document.getElementById("globalVoiceMic");
  const ask = document.getElementById("globalVoiceAsk");
  const question = document.getElementById("globalVoiceQuestion");
  const status = document.getElementById("globalVoiceStatus");
  const answer = document.getElementById("globalVoiceAnswer");
  const read = document.getElementById("globalVoiceRead");
  let recognition = null;
  let listening = false;

  toggle.addEventListener("click", () => {
    panel.hidden = !panel.hidden;
    if (!panel.hidden) question.focus();
  });
  close.addEventListener("click", () => {
    panel.hidden = true;
    if (recognition && listening) recognition.stop();
  });

  mic.addEventListener("click", () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      status.textContent = "Voice input is not supported in this browser. Please use updated Google Chrome.";
      return;
    }
    if (listening && recognition) {
      recognition.stop();
      return;
    }
    recognition = new SpeechRecognition();
    recognition.lang = selectedSpeechLanguage();
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => {
      listening = true;
      mic.textContent = "⏹ " + (document.documentElement.lang === "hi" ? "सुनना बंद करें" : (document.documentElement.lang === "en" ? "Stop listening" : "ಕೇಳುವುದನ್ನು ನಿಲ್ಲಿಸಿ"));
      status.textContent = document.documentElement.lang === "hi" ? "सुन रहा है..." : (document.documentElement.lang === "en" ? "Listening..." : "ಕೇಳುತ್ತಿದೆ...");
    };
    recognition.onresult = event => {
      question.value = event.results[0][0].transcript;
      status.textContent = "";
    };
    recognition.onerror = () => {
      status.textContent = "Speech was not recognized. Please try again.";
    };
    recognition.onend = () => {
      listening = false;
      mic.textContent = "🎤 " + (document.documentElement.lang === "hi" ? "बोलना शुरू करें" : (document.documentElement.lang === "en" ? "Start speaking" : "ಮಾತನಾಡಲು ಪ್ರಾರಂಭಿಸಿ"));
    };
    recognition.start();
  });

  async function askAgriHub() {
    const text = question.value.trim();
    if (!text) {
      status.textContent = document.documentElement.lang === "hi" ? "पहले सवाल बोलें या लिखें।" : (document.documentElement.lang === "en" ? "Please speak or type a question first." : "ಮೊದಲು ಪ್ರಶ್ನೆಯನ್ನು ಮಾತನಾಡಿ ಅಥವಾ ಬರೆಯಿರಿ.");
      return;
    }
    ask.disabled = true;
    status.textContent = document.documentElement.lang === "hi" ? "जवाब तैयार हो रहा है..." : (document.documentElement.lang === "en" ? "Preparing your answer..." : "ಉತ್ತರ ಸಿದ್ಧವಾಗುತ್ತಿದೆ...");
    answer.hidden = true;
    read.hidden = true;
    try {
      const response = await fetch("/voice-assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text })
      });
      const data = await response.json();
      answer.textContent = data.answer || "No answer received.";
      answer.hidden = false;
      read.hidden = false;
      status.textContent = data.ok ? " " : (data.answer || "Assistant unavailable.");
      if (data.ok) speakText(data.answer);
    } catch (error) {
      status.textContent = "Could not connect. Check your internet connection and try again.";
    } finally {
      ask.disabled = false;
    }
  }

  ask.addEventListener("click", askAgriHub);
  question.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      askAgriHub();
    }
  });
  read.addEventListener("click", () => speakText(answer.innerText));
});
