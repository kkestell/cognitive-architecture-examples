package main

import (
	"context"
	"fmt"
	"log"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

type SearchParams struct {
	Query string `json:"query" desc:"The search query"`
}

type CalculatorParams struct {
	Expression string `json:"expression" desc:"The math expression to evaluate"`
}

func search(p SearchParams) (string, error) {
	return fmt.Sprintf("Search result for '%s': Python is a programming language created by Guido van Rossum.", p.Query), nil
}

func calculator(p CalculatorParams) (string, error) {
	switch p.Expression {
	case "1991 * 3", "1991*3":
		return "5973", nil
	default:
		return fmt.Sprintf("unsupported expression: %s", p.Expression), nil
	}
}

var tools = []agent.ToolDef{
	agent.Tool("search", "Search for information.", search),
	agent.Tool("calculator", "Evaluate a mathematical expression.", calculator),
}

func main() {
	a := agent.New("You are a helpful assistant. Be concise in your responses.")
	ctx := context.Background()

	response, err := a.Run(ctx, "What year was Python first released, and what is that year multiplied by 3?", tools...)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(response)
}
