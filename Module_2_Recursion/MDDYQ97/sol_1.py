import sys

def check_palindrome(s, n):
    left = 0
    right = len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return "No"
        left += 1
        right -= 1
    return "Yes"

def main():
    input_data = sys.stdin.buffer.read().split()
    if not input_data:
        return
    s = input_data[0].decode('utf-8')
    print(check_palindrome(s, len(s)))

if __name__ == '__main__':
    main()
