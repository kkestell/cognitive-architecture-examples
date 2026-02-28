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

	userInput := "A farmer has 17 sheep. All but 9 run away. How many does he have left?"
	prompt := fmt.Sprintf("Question: %s\nThink step-by-step, then give the final answer in one sentence.", userInput)

	response, err := a.Run(ctx, prompt)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(response)
}
