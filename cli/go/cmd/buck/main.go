package main

import (
	"flag"
	"fmt"
	"os"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
)

type model struct {
	status string
}

func (m model) Init() tea.Cmd                           { return nil }
func (m model) Update(msg tea.Msg) (tea.Model, tea.Cmd) {
	switch msg := msg.(type) {
	case tea.KeyMsg:
		if msg.String() == "ctrl+c" || msg.String() == "q" {
			return m, tea.Quit
		}
	case tea.WindowSizeMsg:
		m.status = fmt.Sprintf("buck dashboard • %dx%d", msg.Width, msg.Height)
	}
	return m, nil
}
func (m model) View() string {
	title := lipgloss.NewStyle().Bold(true).Foreground(lipgloss.Color("63")).Render("buck")
	status := lipgloss.NewStyle().Border(lipgloss.RoundedBorder()).Padding(1, 2).
		Render(m.status + "\n\nModels: disconnected\nPlugins: disabled\nTools: opt-in\n\nq/ctrl+c: quit")
	return title + "\n" + status
}

func main() {
	tui := flag.Bool("tui", false, "start the terminal dashboard")
	flag.Parse()
	if *tui {
		p := tea.NewProgram(model{status: "buck dashboard"}, tea.WithAltScreen())
		if _, err := p.Run(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	fmt.Println("buck agent CLI foundation")
	fmt.Println("Use -tui for the dashboard or --help for options.")
}
