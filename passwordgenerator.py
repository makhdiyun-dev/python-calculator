import random

print("Welcome to the Password Generator!")
length =int(input("Enter the length of the password: "))
characters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-+"
password = "".join(random.choice(characters) for _ in range(length))
print(f"Generated password: {password}")
print("Password generation complete.")
if __name__ == "__main__":
    pass
elif __name__ == "__main__":
    pass
else:
    print("This script is being imported as a module.")

