package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"sort"
	"strings"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
)

var slashCommands = []string{
	"/models", "/model", "/health", "/status", "/new", "/clear", "/history",
	"/sessions", "/save", "/tools", "/antlers", "/plugins", "/permissions",
	"/ping", "/recon", "/config", "/provider", "/download", "/update",
	"/terms", "/help", "/quit",
}

type model struct {
	width, height int
	input         string
	messages      []string
	status        string
}

func (m model) Init() tea.Cmd { return nil }

func (m model) Update(msg tea.Msg) (tea.Model, tea.Cmd) {
	switch msg := msg.(type) {
	case tea.WindowSizeMsg:
		m.width, m.height = msg.Width, msg.Height
	case tea.KeyMsg:
		switch msg.Type {
		case tea.KeyCtrlC, tea.KeyEsc:
			return m, tea.Quit
		case tea.KeyEnter:
			line := strings.TrimSpace(m.input)
			m.input = ""
			if line == "" {
				break
			}
			if line == "/quit" || line == "q" {
				return m, tea.Quit
			}
			if strings.HasPrefix(line, "/") {
				m.handleSlash(line)
			} else {
				m.messages = append(m.messages, "you: "+line)
				m.messages = append(m.messages, "buck: "+chat(line))
			}
		case tea.KeyBackspace, tea.KeyDelete:
			if m.input != "" {
				m.input = m.input[:len(m.input)-1]
			}
		case tea.KeyRunes:
			m.input += string(msg.Runes)
		}
	}
	return m, nil
}

func (m *model) handleSlash(line string) {
	parts := strings.Fields(line)
	command := parts[0]
	switch command {
	case "/help":
		m.messages = append(m.messages, "commands: "+strings.Join(slashCommands, " "))
	case "/clear":
		m.messages = nil
	case "/status", "/health":
		m.messages = append(m.messages, health())
	case "/models", "/model":
		m.messages = append(m.messages, "active model: "+modelName())
	case "/tools":
		m.messages = append(m.messages, "tools: ping, recon")
	case "/antlers", "/plugins":
		m.messages = append(m.messages, "antlers: none enabled")
	case "/terms":
		m.messages = append(m.messages, "Terms: https://github.com/SYOP200/buck/blob/main/TERMS.md")
	case "/ping":
		if len(parts) < 2 {
			m.messages = append(m.messages, "usage: /ping HOST")
		} else {
			out, err := exec.Command("ping", "-c", "1", "-W", "5", parts[1]).CombinedOutput()
			m.messages = append(m.messages, strings.TrimSpace(string(out)))
			if err != nil {
				m.messages = append(m.messages, err.Error())
			}
		}
	case "/update":
		m.messages = append(m.messages, "Run: curl -fsSL https://buck.syop200.com/install.sh | sh")
	default:
		m.messages = append(m.messages, "unknown command: "+command)
	}
}

func (m model) View() string {
	title := lipgloss.NewStyle().Bold(true).Foreground(lipgloss.Color("255")).Render("buck")
	body := []string{}
	body = append(body, "Model: "+modelName())
	body = append(body, "Backend: "+backendURL())
	body = append(body, "")
	start := 0
	if len(m.messages) > 5 {
		start = len(m.messages) - 5
	}
	body = append(body, m.messages[start:]...)
	body = append(body, "")
	body = append(body, "> "+m.input)
	if strings.HasPrefix(m.input, "/") {
		body = append(body, "", "Commands:")
		for _, command := range matchingCommands(m.input) {
			body = append(body, "  "+command)
		}
	}
	panel := lipgloss.NewStyle().Border(lipgloss.RoundedBorder()).Padding(0, 1).Render(strings.Join(body, "\n"))
	return title + "\n" + panel
}

func matchingCommands(input string) []string {
	matches := []string{}
	for _, command := range slashCommands {
		if strings.HasPrefix(command, input) {
			matches = append(matches, command)
		}
	}
	sort.Strings(matches)
	if len(matches) > 10 {
		return matches[:10]
	}
	return matches
}

func backendURL() string {
	if value := os.Getenv("BUCK_BACKEND_URL"); value != "" {
		return value
	}
	return "http://localhost:8080"
}

func modelName() string {
	if value := os.Getenv("BUCK_MODEL"); value != "" {
		return value
	}
	return "local-default"
}

func health() string {
	response, err := http.Get(strings.TrimRight(backendURL(), "/") + "/health")
	if err != nil {
		return "backend unavailable: " + err.Error()
	}
	defer response.Body.Close()
	body, _ := io.ReadAll(response.Body)
	return fmt.Sprintf("backend %d: %s", response.StatusCode, strings.TrimSpace(string(body)))
}

func chat(message string) string {
	payload, _ := json.Marshal(map[string]string{"message": message, "model": modelName()})
	response, err := http.Post(strings.TrimRight(backendURL(), "/")+"/chat", "application/json", bytes.NewReader(payload))
	if err != nil {
		return "backend unavailable: " + err.Error()
	}
	defer response.Body.Close()
	body, _ := io.ReadAll(response.Body)
	if response.StatusCode >= 400 {
		return fmt.Sprintf("request failed (%d): %s", response.StatusCode, strings.TrimSpace(string(body)))
	}
	var result map[string]any
	if json.Unmarshal(body, &result) == nil {
		if value, ok := result["response"]; ok {
			return fmt.Sprint(value)
		}
	}
	return strings.TrimSpace(string(body))
}

func runTUI() {
	p := tea.NewProgram(model{status: "buck dashboard"}, tea.WithAltScreen())
	if _, err := p.Run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func main() {
	tui := flag.Bool("tui", false, "start the buck dashboard")
	healthURL := flag.String("health", "", "check a buck backend")
	message := flag.String("chat", "", "send a message")
	host := flag.String("ping", "", "ping an authorized target")
	update := flag.Bool("update", false, "show the buck update command")
	flag.Parse()

	if *healthURL != "" {
		fmt.Println(health())
		return
	}
	if *message != "" {
		fmt.Println(chat(*message))
		return
	}
	if *host != "" {
		out, err := exec.Command("ping", "-c", "1", "-W", "5", *host).CombinedOutput()
		fmt.Print(string(out))
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
		}
		return
	}
	if *update {
		fmt.Println("curl -fsSL https://buck.syop200.com/install.sh | sh")
		return
	}
	if *tui || flag.NFlag() == 0 {
		runTUI()
		return
	}
	flag.Usage()
}
