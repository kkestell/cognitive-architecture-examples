package main

import (
	"context"
	"fmt"
	"log"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

type Verdict struct {
	Accurate bool     `json:"accurate"`
	Issues   []string `json:"issues"`
}

func main() {
	writer := agent.New("You are a concise fact writer.")
	critic := agent.New("You are a fact-checker. Identify any inaccuracies concisely.")
	ctx := context.Background()

	topic := "Common misconceptions about how gravity works"

	// Generate initial draft.
	draft, err := writer.Run(ctx, fmt.Sprintf("Write 3 key facts about: %s", topic))
	if err != nil {
		log.Fatal(err)
	}

	// Critic-verifier loop: fact-check and rewrite up to 3 times.
	for range 3 {
		verdict, err := agent.RunJSON[Verdict](ctx, critic, fmt.Sprintf("Fact-check this:\n%s", draft))
		if err != nil {
			log.Fatal(err)
		}

		if verdict.Accurate {
			break
		}

		draft, err = writer.Run(ctx, fmt.Sprintf("Rewrite fixing these issues: %v\n\nOriginal:\n%s", verdict.Issues, draft))
		if err != nil {
			log.Fatal(err)
		}
	}

	fmt.Println(draft)
}
