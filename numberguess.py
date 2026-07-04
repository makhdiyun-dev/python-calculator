import random


def main():
    secret = random.randint(1, 100)
    attempts = 0
    print("Guess the number between 1 and 100.")

    while True:
        guess_text = input("Enter your guess: ")
        if not guess_text.isdigit():
            print("Please enter a valid number.")
            continue

        guess = int(guess_text)
        attempts += 1

        if guess < secret:
            print("Too low.")
        elif guess > secret:
            print("Too high.")
        else:
            print(f"Correct! You guessed it in {attempts} attempts.")
            break


if __name__ == "__main__":
    main()
