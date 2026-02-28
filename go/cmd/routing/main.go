package main

import (
	"context"
	"fmt"
	"log"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

type IntentClassification struct {
	Intent string `json:"intent" desc:"The classified intent: math, support, or general"`
}

func main() {
	ctx := context.Background()

	userInput := "My order hasn't arrived and it's been 2 weeks"
	classifyPrompt := fmt.Sprintf("Classify user intent as one of: math, support, general. User input: %s", userInput)

	result, err := agent.RunJSON[IntentClassification](ctx, agent.New("You are a helpful assistant."), classifyPrompt)
	if err != nil {
		log.Fatal(err)
	}

	var responder *agent.Agent
	switch result.Intent {
	case "math":
		responder = agent.New("You are a math tutor. Be concise.")
	case "support":
		responder = agent.New("You are a customer service agent. Be concise.")
	default:
		responder = agent.New("Be concise.")
	}

	response, err := responder.Run(ctx, userInput)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(response)
}
