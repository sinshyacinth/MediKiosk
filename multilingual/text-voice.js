function speakAIResponse(text, language = "hinglish") {

    if (!text) return;

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    if (language === "english") {
        speech.lang = "en-IN";
    }
    else if (language === "hindi") {
        speech.lang = "hi-IN";
    }
    else if (language === "hinglish") {
        // No official Hinglish locale.
        // Use Indian English for mixed Hindi-English text.
        speech.lang = "en-IN";
    }

    speech.rate = 0.9;
    speech.pitch = 1;

    speech.onstart = function () {
        console.log("AI started speaking");
    };

    speech.onend = function () {
        console.log("AI finished speaking");
    };

    speech.onerror = function (event) {
        console.error("Speech error:", event.error);
    };

    window.speechSynthesis.speak(speech);
}