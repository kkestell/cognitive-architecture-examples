package client

import (
	"reflect"
	"strings"
)

// SchemaFor builds a ResponseFormat by reflecting on the struct type T.
// The name parameter is used as the schema name in the response format.
func SchemaFor[T any](name string) *ResponseFormat {
	var zero T
	return &ResponseFormat{
		Type: "json_schema",
		JSONSchema: map[string]any{
			"name":   name,
			"schema": structSchema(reflect.TypeOf(zero)),
			"strict": true,
		},
	}
}

func structSchema(t reflect.Type) map[string]any {
	for t.Kind() == reflect.Ptr {
		t = t.Elem()
	}
	props := map[string]any{}
	var required []string
	for i := range t.NumField() {
		f := t.Field(i)
		if !f.IsExported() {
			continue
		}
		tag := f.Tag.Get("json")
		if tag == "-" {
			continue
		}
		jsonName, _, _ := strings.Cut(tag, ",")
		if jsonName == "" {
			jsonName = f.Name
		}
		schema := typeSchema(f.Type)
		if desc := f.Tag.Get("desc"); desc != "" {
			schema["description"] = desc
		}
		props[jsonName] = schema
		required = append(required, jsonName)
	}
	return map[string]any{
		"type":                 "object",
		"properties":           props,
		"required":             required,
		"additionalProperties": false,
	}
}

// ToolFor builds a Tool by reflecting on the struct type T for parameters.
// Use a `json` tag for the parameter name and a `desc` tag for its description.
func ToolFor[T any](name, description string) Tool {
	var zero T
	return Tool{
		Type: "function",
		Function: ToolFunction{
			Name:        name,
			Description: description,
			Parameters:  structSchema(reflect.TypeOf(zero)),
		},
	}
}

func typeSchema(t reflect.Type) map[string]any {
	for t.Kind() == reflect.Ptr {
		t = t.Elem()
	}
	switch t.Kind() {
	case reflect.String:
		return map[string]any{"type": "string"}
	case reflect.Bool:
		return map[string]any{"type": "boolean"}
	case reflect.Int, reflect.Int8, reflect.Int16, reflect.Int32, reflect.Int64,
		reflect.Uint, reflect.Uint8, reflect.Uint16, reflect.Uint32, reflect.Uint64,
		reflect.Float32, reflect.Float64:
		return map[string]any{"type": "number"}
	case reflect.Slice, reflect.Array:
		return map[string]any{
			"type":  "array",
			"items": typeSchema(t.Elem()),
		}
	case reflect.Struct:
		return structSchema(t)
	default:
		return map[string]any{"type": "string"}
	}
}
