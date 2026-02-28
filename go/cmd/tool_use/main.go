package main

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"time"

	"github.com/kkestell/cognitive-architecture-examples/internal/agent"
)

type WeatherParams struct {
	City string `json:"city" desc:"The city name"`
}

type DateParams struct{}

type CalculatorParams struct {
	Expression string `json:"expression" desc:"The math expression to evaluate"`
}

func getWeather(p WeatherParams) (string, error) {
	result, _ := json.Marshal(map[string]any{
		"city":      p.City,
		"temp_c":    22,
		"condition": "sunny",
	})
	return string(result), nil
}

func getDate(_ DateParams) (string, error) {
	return time.Now().UTC().Format(time.DateOnly), nil
}

func calculator(p CalculatorParams) (string, error) {
	switch p.Expression {
	case "17 * 6", "17*6":
		return "102", nil
	default:
		return fmt.Sprintf("unsupported expression: %s", p.Expression), nil
	}
}

var tools = []agent.ToolDef{
	agent.Tool("get_weather", "Get current weather for a city.", getWeather),
	agent.Tool("get_date", "Get today's date.", getDate),
	agent.Tool("calculator", "Evaluate a math expression.", calculator),
}

func main() {
	a := agent.New("You are a helpful assistant. Use tools when needed. Be concise in your responses.")
	ctx := context.Background()

	response, err := a.Run(ctx, "What's the weather in Paris, what's today's date, and what's 17 * 6? Be concise.", tools...)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(response)
}
