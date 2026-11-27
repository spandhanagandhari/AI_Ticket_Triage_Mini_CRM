
from ticket_classifier import classify_ticket

# Test 1: Normal customer complaint
print("\nTEST 1: Normal Ticket")

issue1 = "GPS tracker is not sending location"

result1 = classify_ticket(issue1)

print(result1)


# Test 2: Vague customer complaint
print("\nTEST 2: Vague Ticket")

issue2 = "It is not working"

result2 = classify_ticket(issue2)

print(result2)
