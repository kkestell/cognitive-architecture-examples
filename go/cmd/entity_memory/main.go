package main

import (
	"context"
	"fmt"
	"log"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

type UserFacts struct {
	Preferences map[string]string `json:"preferences" desc:"User preferences as key-value pairs"`
	KeyFacts    []string          `json:"key_facts" desc:"Key facts about the user"`
}

func main() {
	a := agent.New("You are a helpful assistant.")
	ctx := context.Background()

	chatLog := "I love Italian food and I'm allergic to nuts. I prefer dark mode in apps."
	extractPrompt := fmt.Sprintf("Extract user preferences from this chat log: %s", chatLog)

	userFacts, err := agent.RunJSON[UserFacts](ctx, a, extractPrompt)
	if err != nil {
		log.Fatal(err)
	}

	recommendPrompt := fmt.Sprintf("Context about user: %+v. Recommend a restaurant in one sentence.", userFacts)

	response, err := a.Run(ctx, recommendPrompt)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(response)
}
