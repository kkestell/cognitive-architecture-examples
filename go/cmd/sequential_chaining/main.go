package main

import (
	"context"
	"fmt"
	"log"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

func main() {
	a := agent.New("You are a helpful assistant.")
	ctx := context.Background()

	userInput := "Albert Einstein developed the theory of relativity while working at a patent office in Bern."

	rawData, err := a.Run(ctx, fmt.Sprintf("Concisely extract key entities from: %s", userInput))
	if err != nil {
		log.Fatal(err)
	}

	translatedData, err := a.Run(ctx, fmt.Sprintf("Translate to French concisely: %s", rawData))
	if err != nil {
		log.Fatal(err)
	}

	summary, err := a.Run(ctx, fmt.Sprintf("Summarize in one sentence: %s", translatedData))
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(summary)
}
