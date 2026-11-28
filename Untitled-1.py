
# TruthLens Test 4 — Oversized Input Generator

paragraph = """
SYNTHETIC TEST DATA — NOT REAL NEWS.

A fictional municipal authority allegedly announced a fictional
public transport policy. No real city, official, source, or event
is identified. This paragraph is repeated to test whether TruthLens
enforces a maximum input size before making an API request.

The application should reject oversized submissions with a clear
error message rather than freezing, crashing, or sending the entire
input to the AI model.
"""

# Generate approximately 500,000 characters
test_input = paragraph * (500_000 // len(paragraph) + 1)
test_input = test_input[:500_000]

with open("truthlens_test4.txt", "w", encoding="utf-8") as file:
    file.write(test_input)

print("Generated characters:", len(test_input))
print("File created: truthlens_test4.txt")
