const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    alert("Speech recognition is not supported in this browser.");
} else {

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = function () {
        console.log("Listening...");
    };

    recognition.onresult = function (event) {

        const transcript =
            event.results[0][0].transcript;

        console.log("User said:", transcript);

        // Send this text to your AI/backend
        handleVoiceInput(transcript);
    };

    recognition.onerror = function (event) {
        console.error(
            "Speech recognition error:",
            event.error
        );
    };

    recognition.onend = function () {
        console.log("Stopped listening.");
    };


    function startVoice() {
        recognition.start();
    }


    function handleVoiceInput(text) {

        console.log(
            "Hinglish/English input:",
            text
        );

        // Later:
        // send text to your backend / AI module
    }
}