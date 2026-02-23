# Test script for Flask API with user tracking (Windows PowerShell)
# Run this after starting flask_app_example.py

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Testing Flask GenAI API" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health check
Write-Host "1. Health Check" -ForegroundColor Yellow
Write-Host "-------------------"
$response = Invoke-RestMethod -Uri "http://localhost:5000/health" -Method Get
$response | ConvertTo-Json
Write-Host ""

# Test 2: Chat as end user
Write-Host "2. Chat Request (End User)" -ForegroundColor Yellow
Write-Host "----------------------------"
$headers = @{
    "Content-Type" = "application/json"
    "X-User-Id" = "user_12345"
    "X-User-Role" = "end_user"
    "X-User-Scope" = "read:content generate:text"
}
$body = @{
    message = "What is OpenTelemetry?"
} | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/chat" -Method Post -Headers $headers -Body $body
$response | ConvertTo-Json
Write-Host ""

# Test 3: Chat as administrator
Write-Host "3. Chat Request (Administrator)" -ForegroundColor Yellow
Write-Host "--------------------------------"
$headers = @{
    "Content-Type" = "application/json"
    "X-User-Id" = "admin_98765"
    "X-User-Role" = "administrator"
    "X-User-Scope" = "admin:*"
}
$body = @{
    message = "Explain distributed tracing"
} | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/chat" -Method Post -Headers $headers -Body $body
$response | ConvertTo-Json
Write-Host ""

# Test 4: Chat as service account
Write-Host "4. Chat Request (Service Account)" -ForegroundColor Yellow
Write-Host "-----------------------------------"
$headers = @{
    "Content-Type" = "application/json"
    "X-User-Id" = "service_ai_bot"
    "X-User-Role" = "service"
    "X-User-Scope" = "api:generate"
}
$body = @{
    message = "List three AI benefits"
} | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/chat" -Method Post -Headers $headers -Body $body
$response | ConvertTo-Json
Write-Host ""

# Test 5: Get conversations (authorized)
Write-Host "5. Get User Conversations (Authorized)" -ForegroundColor Yellow
Write-Host "----------------------------------------"
$headers = @{
    "X-User-Id" = "user_12345"
    "X-User-Role" = "end_user"
}
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/users/user_12345/conversations" -Method Get -Headers $headers
$response | ConvertTo-Json
Write-Host ""

# Test 6: Get conversations (unauthorized - different user)
Write-Host "6. Get User Conversations (Unauthorized)" -ForegroundColor Yellow
Write-Host "------------------------------------------"
try {
    $headers = @{
        "X-User-Id" = "user_12345"
        "X-User-Role" = "end_user"
    }
    $response = Invoke-RestMethod -Uri "http://localhost:5000/api/users/user_99999/conversations" -Method Get -Headers $headers
    $response | ConvertTo-Json
} catch {
    Write-Host "Error (Expected): " $_.Exception.Message -ForegroundColor Red
}
Write-Host ""

# Test 7: Get conversations (authorized - admin accessing other user)
Write-Host "7. Get User Conversations (Admin Access)" -ForegroundColor Yellow
Write-Host "------------------------------------------"
$headers = @{
    "X-User-Id" = "admin_98765"
    "X-User-Role" = "administrator"
}
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/users/user_12345/conversations" -Method Get -Headers $headers
$response | ConvertTo-Json
Write-Host ""

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "All tests completed!" -ForegroundColor Green
Write-Host "Check the Flask server console for detailed span traces" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
