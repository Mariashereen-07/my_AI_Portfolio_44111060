AI Coding – Bug Found and Fixed

Task

I used AI assistance to understand and write Python code for processing timesheet data.

Original Code (Bug)

hours = ["5", "6", "7"]
total = 0

for hour in hours:
    total += hour

print(total)

Problem

The code gives an error because it tries to add strings instead of numbers.

Fixed Code

hours = ["5", "6", "7"]
total = 0

for hour in hours:
    total += float(hour)

print(total)

Output

18.0

How the Bug Was Fixed

I checked the error and understood that the values were strings. I converted each value into a number using "float()".

Learning

I learned that AI can help identify coding errors, but I must run and verify the suggested correction.
