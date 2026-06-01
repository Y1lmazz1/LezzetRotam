
const CONFIG = {
  GEMINI_API_KEY: localStorage.getItem("lezzet_gemini_key") || "AIzaSyCUrgdGDScLLcnlw5glnxFQNn219RHi__M",
  BACKEND_API: "http://localhost:8000",
};


function loadKeyFromUrl() {
  const params = new URLSearchParams(window.location.search);
  const urlKey = params.get("key");
  if (urlKey) {
    CONFIG.GEMINI_API_KEY = urlKey;
    localStorage.setItem("lezzet_gemini_key", urlKey);
    history.replaceState(null, "", window.location.pathname + window.location.hash);
  }
}

loadKeyFromUrl();