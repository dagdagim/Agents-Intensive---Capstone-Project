(function () {
  const textarea = document.getElementById("message");
  const recordButton = document.querySelector("[data-voice-record]");
  const playButton = document.querySelector("[data-voice-play]");
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;
  const supportsRecognition = Boolean(SpeechRecognition && recordButton && textarea);
  const state = {
    recording: false,
    lastAgentUtterance: "",
  };

  function toggleRecordingClass(active) {
    if (!recordButton) return;
    recordButton.classList.toggle("is-recording", active);
    recordButton.setAttribute("aria-pressed", active ? "true" : "false");
  }

  function appendTranscript(event) {
    if (!textarea) return;
    const transcript = Array.from(event.results)
      .map((result) => result[0]?.transcript ?? "")
      .join(" ")
      .trim();
    if (transcript) {
      textarea.value = transcript;
      textarea.dispatchEvent(new Event("input", { bubbles: true }));
    }
  }

  function initRecognition() {
    if (!supportsRecognition) {
      if (recordButton) {
        recordButton.disabled = true;
        recordButton.title = "Voice capture is unavailable in this browser";
      }
      return null;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = navigator.language || "en-US";
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.addEventListener("result", appendTranscript);
    recognition.addEventListener("start", () => {
      state.recording = true;
      toggleRecordingClass(true);
    });
    recognition.addEventListener("end", () => {
      state.recording = false;
      toggleRecordingClass(false);
    });
    recognition.addEventListener("error", (event) => {
      console.warn("Voice recognition error", event.error);
      state.recording = false;
      toggleRecordingClass(false);
    });

    if (recordButton) {
      recordButton.addEventListener("click", () => {
        if (state.recording) {
          recognition.stop();
        } else {
          try {
            recognition.start();
          } catch (err) {
            console.warn("Voice recognition start failed", err);
          }
        }
      });
    }

    return recognition;
  }

  const recognition = initRecognition();

  function speak(text) {
    if (!text || !window.speechSynthesis) {
      return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = navigator.language || "en-US";
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  }

  if (playButton) {
    playButton.addEventListener("click", () => {
      const text = state.lastAgentUtterance || textarea?.value || "";
      speak(text.trim());
    });
  }

  document.body.addEventListener("htmx:afterSwap", (event) => {
    if (event.target.id !== "thread") {
      return;
    }
    const latest = event.target.querySelector(
      ".message.agent:last-of-type .bubble"
    );
    if (latest) {
      state.lastAgentUtterance = latest.textContent?.trim() ?? "";
    }
  });
})();
