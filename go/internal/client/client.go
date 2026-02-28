package client

import (
	"bufio"
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
)

// Client is an OpenRouter HTTP client.
type Client struct {
	apiKey  string
	baseURL string
	model   string
}

// New creates a new Client.
func New(apiKey, baseURL, model string) *Client {
	return &Client{apiKey: apiKey, baseURL: baseURL, model: model}
}

func (c *Client) post(ctx context.Context, req Request) (*http.Response, error) {
	body, err := json.Marshal(req)
	if err != nil {
		return nil, err
	}
	url := strings.TrimRight(c.baseURL, "/") + "/chat/completions"
	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	httpReq.Header.Set("Authorization", "Bearer "+c.apiKey)
	httpReq.Header.Set("Content-Type", "application/json")
	resp, err := http.DefaultClient.Do(httpReq)
	if err != nil {
		return nil, err
	}
	if resp.StatusCode != http.StatusOK {
		b, _ := io.ReadAll(resp.Body)
		resp.Body.Close()
		return nil, fmt.Errorf("HTTP %d: %s", resp.StatusCode, b)
	}
	return resp, nil
}

// Complete makes a non-streaming chat completion request.
func (c *Client) Complete(ctx context.Context, msgs []Message, tools []Tool) (Message, error) {
	req := Request{
		Model:    c.model,
		Messages: msgs,
		Tools:    tools,
	}
	resp, err := c.post(ctx, req)
	if err != nil {
		return Message{}, err
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		return Message{}, err
	}
	var r Response
	if err := json.Unmarshal(b, &r); err != nil {
		return Message{}, fmt.Errorf("decode response: %w\nbody: %s", err, b)
	}
	if len(r.Choices) == 0 {
		return Message{}, fmt.Errorf("no choices in response\nbody: %s", b)
	}
	return r.Choices[0].Message, nil
}

// CompleteJSON makes a non-streaming request with structured JSON output,
// deserializing the response directly into T.
func CompleteJSON[T any](ctx context.Context, c *Client, msgs []Message, rf *ResponseFormat) (T, error) {
	var zero T
	req := Request{
		Model:          c.model,
		Messages:       msgs,
		ResponseFormat: rf,
	}
	resp, err := c.post(ctx, req)
	if err != nil {
		return zero, err
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		return zero, err
	}
	var r Response
	if err := json.Unmarshal(b, &r); err != nil {
		return zero, fmt.Errorf("decode response: %w\nbody: %s", err, b)
	}
	if len(r.Choices) == 0 {
		return zero, fmt.Errorf("no choices in response\nbody: %s", b)
	}
	var result T
	if err := json.Unmarshal([]byte(r.Choices[0].Message.Content), &result); err != nil {
		return zero, fmt.Errorf("decode structured output: %w\nraw: %s", err, r.Choices[0].Message.Content)
	}
	return result, nil
}

// Stream makes a streaming chat completion request. It calls onChunk for each
// text delta as it arrives, and returns the fully accumulated final Message
// (which may contain ToolCalls or Content).
func (c *Client) Stream(ctx context.Context, msgs []Message, tools []Tool, onChunk func(string)) (Message, error) {
	req := Request{
		Model:    c.model,
		Messages: msgs,
		Tools:    tools,
		Stream:   true,
	}
	resp, err := c.post(ctx, req)
	if err != nil {
		return Message{}, err
	}
	defer resp.Body.Close()

	var contentBuf strings.Builder
	// toolCallAccum maps stream index → accumulated ToolCall
	type accumEntry struct {
		tc    ToolCall
		order int
	}
	toolCallAccum := make(map[int]*accumEntry)
	nextOrder := 0

	scanner := bufio.NewScanner(resp.Body)
	for scanner.Scan() {
		line := scanner.Text()
		if !strings.HasPrefix(line, "data: ") {
			continue
		}
		data := strings.TrimPrefix(line, "data: ")
		if data == "[DONE]" {
			break
		}
		var chunk StreamChunk
		if err := json.Unmarshal([]byte(data), &chunk); err != nil {
			continue
		}
		if len(chunk.Choices) == 0 {
			continue
		}
		delta := chunk.Choices[0].Delta

		if delta.Content != "" {
			contentBuf.WriteString(delta.Content)
			if onChunk != nil {
				onChunk(delta.Content)
			}
		}

		for _, tc := range delta.ToolCalls {
			idx := tc.Index
			entry, exists := toolCallAccum[idx]
			if !exists {
				entry = &accumEntry{
					tc:    ToolCall{ID: tc.ID, Type: tc.Type, Function: ToolCallFunction{Name: tc.Function.Name, Arguments: tc.Function.Arguments}},
					order: nextOrder,
				}
				nextOrder++
				toolCallAccum[idx] = entry
			} else {
				if tc.ID != "" && entry.tc.ID == "" {
					entry.tc.ID = tc.ID
				}
				if tc.Type != "" && entry.tc.Type == "" {
					entry.tc.Type = tc.Type
				}
				if tc.Function.Name != "" && entry.tc.Function.Name == "" {
					entry.tc.Function.Name = tc.Function.Name
				}
				entry.tc.Function.Arguments += tc.Function.Arguments
			}
		}
	}
	if err := scanner.Err(); err != nil {
		return Message{}, err
	}

	msg := Message{
		Role:    "assistant",
		Content: contentBuf.String(),
	}

	// Reassemble tool calls in stream order
	ordered := make([]ToolCall, nextOrder)
	for _, entry := range toolCallAccum {
		ordered[entry.order] = entry.tc
	}
	msg.ToolCalls = ordered[:nextOrder]
	if len(msg.ToolCalls) == 0 {
		msg.ToolCalls = nil
	}

	if msg.Content == "" && len(msg.ToolCalls) == 0 {
		return Message{}, fmt.Errorf("model returned empty response (no content, no tool calls)")
	}

	return msg, nil
}
