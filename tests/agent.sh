#!/bin/bash
APP_NAME="capital_agent"
USER_ID="test_user"

# Generate a unique session ID for this test run
SESSION_ID=$(uuidgen)
echo "Using Session ID: $SESSION_ID"

# Step 1: Create session explicitly
echo "Creating a new session..."
curl -X POST "http://localhost:8080/apps/$APP_NAME/users/$USER_ID/sessions/$SESSION_ID" \
  -H "Content-Type: application/json" \
  -d "{}" | jq .

sleep 2  # Brief pause between requests

# Step 2: Send message and analyze the response
echo "Sending message and analyzing the response..."
RESPONSE=$(curl -s -X POST "http://localhost:8080/run" \
  -H "Content-Type: application/json" \
  -d "{
    \"app_name\": \"$APP_NAME\",
    \"user_id\": \"$USER_ID\",
    \"session_id\": \"$SESSION_ID\",
    \"new_message\": {
      \"parts\": [{\"text\": \"What is the capital of France?\"}],
      \"role\": \"user\"
    }
  }")

# Print the full response for reference
echo "Full response:"
echo "$RESPONSE" | jq .