package client

import (
	"log"
	"os"
)

// NewFromEnv creates a Client configured from environment variables.
// It reads OPENROUTER_API_KEY (required) and OPENROUTER_MODEL (defaults to
// "mistralai/ministral-3b-2512").
func NewFromEnv() *Client {
	apiKey := os.Getenv("OPENROUTER_API_KEY")
	if apiKey == "" {
		log.Fatal("OPENROUTER_API_KEY must have a value")
	}
	model := os.Getenv("OPENROUTER_MODEL")
	if model == "" {
		model = "mistralai/ministral-3b-2512"
	}
	return New(apiKey, "https://openrouter.ai/api/v1", model)
}
