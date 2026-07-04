import string
print("Password Checker")
password = input("Enter a password to check: ")
score = 0
feedback =[]
if len(password) >= 8:
    score += 1
else:
    feedback.append("Password should be at least 8 characters long.")

if any(c.isupper() for c in password):
    score += 1
else:
    feedback.append("Password should contain at least one uppercase letter.")

if any(c.islower() for c in password):
    score += 1
else:
    feedback.append("Password should contain at least one lowercase letter.")

if any(c.isdigit() for c in password):
    score += 1
else:
    feedback.append("Password should contain at least one digit.")

if any(c in string.punctuation for c in password):
    score += 1
else:
    feedback.append("Password should contain at least one special character.")

print(f"Password Score: {score}/5")
if feedback:
    print("Feedback:")
    for f in feedback:
        print(f" - {f}")
if score == 5:
    print("Strength: Strong")
elif score >= 3:
    print("Strength: Medium")
else:
    print("Strength: Weak")

if feedback:
    print("\nSuggestions:")
    for item in feedback:
        print("-", item)

print("Password check complete.")