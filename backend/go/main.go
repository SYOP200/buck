package main

import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"
	"os"
)

type chatRequest struct {
	Message string `json:"message"`
	Model   string `json:"model"`
}

func main() {
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{"ok": true, "service": "buck-go", "modelConfigured": os.Getenv("MODEL_API_URL") != ""})
	})
	http.HandleFunc("/chat", chat)
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	_ = http.ListenAndServe(":"+port, nil)
}

func chat(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}
	upstreamURL := os.Getenv("MODEL_API_URL")
	if upstreamURL == "" {
		http.Error(w, "MODEL_API_URL is not configured", http.StatusServiceUnavailable)
		return
	}
	var req chatRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid JSON", http.StatusBadRequest)
		return
	}
	payload, _ := json.Marshal(map[string]any{"model": req.Model, "prompt": req.Message, "stream": false})
	resp, err := http.Post(upstreamURL, "application/json", bytes.NewReader(payload))
	if err != nil {
		http.Error(w, "model backend unavailable", http.StatusBadGateway)
		return
	}
	defer resp.Body.Close()
	w.WriteHeader(resp.StatusCode)
	_, _ = io.Copy(w, resp.Body)
}
