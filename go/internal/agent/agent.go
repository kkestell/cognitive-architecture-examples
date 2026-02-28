package agent

import (
	"context"
	"encoding/json"
	"fmt"

	"github.com/kkestell/cognitive-architecture-examples/internal/client"
)

// Agent wraps a client with a system prompt for simple agentic interactions.
type Agent struct {
	client *client.Client
	system string
}

// New creates an Agent with the given system prompt. The underlying client is
// configured from environment variables (see client.NewFromEnv).
func New(system string) *Agent {
	return &Agent{
		client: client.NewFromEnv(),
		system: system,
	}
}

// ToolDef bundles a tool's API schema with its Go implementation.
type ToolDef struct {
	spec   client.Tool
	invoke func(string) (string, error)
}

// Tool creates a ToolDef by reflecting on T for the parameter schema and
// capturing fn for dispatch. Go infers T from the function signature.
func Tool[T any](name, description string, fn func(T) (string, error)) ToolDef {
	return ToolDef{
		spec: client.ToolFor[T](name, description),
		invoke: func(argsJSON string) (string, error) {
			var params T
			if err := json.Unmarshal([]byte(argsJSON), &params); err != nil {
				return "", err
			}
			return fn(params)
		},
	}
}

// Run sends a user message and loops over tool calls until the model produces
// a text response. Returns the final text content.
func (a *Agent) Run(ctx context.Context, message string, tools ...ToolDef) (string, error) {
	messages, specs, dispatch := a.setup(message, tools)

	for {
		msg, err := a.client.Complete(ctx, messages, specs)
		if err != nil {
			return "", err
		}
		messages = append(messages, msg)

		if len(msg.ToolCalls) == 0 {
			return msg.Content, nil
		}

		results, err := executeCalls(msg.ToolCalls, dispatch)
		if err != nil {
			return "", err
		}
		messages = append(messages, results...)
	}
}

// RunJSON sends a user message, loops over tool calls, and parses the final
// response as structured JSON into T.
func RunJSON[T any](ctx context.Context, a *Agent, message string, tools ...ToolDef) (T, error) {
	var zero T
	messages, specs, dispatch := a.setup(message, tools)
	rf := client.SchemaFor[T]("response")

	for {
		// Use tool-calling completion while there are pending tool calls,
		// switch to structured output for the final response.
		msg, err := a.client.Complete(ctx, messages, specs)
		if err != nil {
			return zero, err
		}
		messages = append(messages, msg)

		if len(msg.ToolCalls) == 0 {
			// Final response — parse as structured JSON.
			result, err := client.CompleteJSON[T](ctx, a.client, messages, rf)
			if err != nil {
				return zero, err
			}
			return result, nil
		}

		results, err := executeCalls(msg.ToolCalls, dispatch)
		if err != nil {
			return zero, err
		}
		messages = append(messages, results...)
	}
}

// setup builds the initial message list, tool specs, and dispatch map.
func (a *Agent) setup(message string, tools []ToolDef) ([]client.Message, []client.Tool, map[string]func(string) (string, error)) {
	messages := []client.Message{
		{Role: "system", Content: a.system},
		{Role: "user", Content: message},
	}

	specs := make([]client.Tool, len(tools))
	dispatch := make(map[string]func(string) (string, error), len(tools))
	for i, t := range tools {
		specs[i] = t.spec
		dispatch[t.spec.Function.Name] = t.invoke
	}

	return messages, specs, dispatch
}

// executeCalls runs each tool call and returns the result messages.
func executeCalls(calls []client.ToolCall, dispatch map[string]func(string) (string, error)) ([]client.Message, error) {
	var results []client.Message
	for _, tc := range calls {
		fn, ok := dispatch[tc.Function.Name]
		if !ok {
			return nil, fmt.Errorf("unknown tool: %s", tc.Function.Name)
		}
		result, err := fn(tc.Function.Arguments)
		if err != nil {
			result = fmt.Sprintf("error: %v", err)
		}
		results = append(results, client.Message{
			Role:       "tool",
			Content:    result,
			ToolCallID: tc.ID,
		})
	}
	return results, nil
}
