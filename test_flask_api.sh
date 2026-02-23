#!/bin/bash
# Test script for Flask API with user tracking
# Run this after starting flask_app_example.py

echo "=================================="
echo "Testing Flask GenAI API"
echo "=================================="
echo ""

# Test 1: Health check
echo "1. Health Check"
echo "-------------------"
curl -s http://localhost:5000/health | python -m json.tool
echo ""
echo ""

# Test 2: Chat as end user
echo "2. Chat Request (End User)"
echo "----------------------------"
curl -s -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_12345" \
  -H "X-User-Role: end_user" \
  -H "X-User-Scope: read:content generate:text" \
  -d '{"message": "What is OpenTelemetry?"}' | python -m json.tool
echo ""
echo ""

# Test 3: Chat as administrator
echo "3. Chat Request (Administrator)"
echo "--------------------------------"
curl -s -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-User-Id: admin_98765" \
  -H "X-User-Role: administrator" \
  -H "X-User-Scope: admin:*" \
  -d '{"message": "Explain distributed tracing"}' | python -m json.tool
echo ""
echo ""

# Test 4: Chat as service account
echo "4. Chat Request (Service Account)"
echo "-----------------------------------"
curl -s -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-User-Id: service_ai_bot" \
  -H "X-User-Role: service" \
  -H "X-User-Scope: api:generate" \
  -d '{"message": "List three AI benefits"}' | python -m json.tool
echo ""
echo ""

# Test 5: Get conversations (authorized)
echo "5. Get User Conversations (Authorized)"
echo "----------------------------------------"
curl -s http://localhost:5000/api/users/user_12345/conversations \
  -H "X-User-Id: user_12345" \
  -H "X-User-Role: end_user" | python -m json.tool
echo ""
echo ""

# Test 6: Get conversations (unauthorized - different user)
echo "6. Get User Conversations (Unauthorized)"
echo "------------------------------------------"
curl -s http://localhost:5000/api/users/user_99999/conversations \
  -H "X-User-Id: user_12345" \
  -H "X-User-Role: end_user" | python -m json.tool
echo ""
echo ""

# Test 7: Get conversations (authorized - admin accessing other user)
echo "7. Get User Conversations (Admin Access)"
echo "------------------------------------------"
curl -s http://localhost:5000/api/users/user_12345/conversations \
  -H "X-User-Id: admin_98765" \
  -H "X-User-Role: administrator" | python -m json.tool
echo ""
echo ""

echo "=================================="
echo "All tests completed!"
echo "Check the Flask server console for detailed span traces"
echo "=================================="
